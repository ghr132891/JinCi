"""Check both wind plates, early keyboard input and in-world readiness feedback."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from beiyin_check import replay, timing
from check_playtest import inspect_fengsui, require
from guilian_check import read
from xiyin_check import frames, track


def assembly(name, log):
    active = name not in ('before', 'Base01', 'Base04')
    require(('-JinCiOldFengjin' in log) != active and ('JC_FENGJIN site=' in log) == active and
            'JC_SAVE ' not in log and 'JC_LOAD ' not in log, 'wrong edition or save access')
    inspect_fengsui(name, log)
    return active


def signals(log, expected):
    states = re.findall(r'JC_FENGJIN_LIGHT site=(\d) ready=(\d)', log)
    require(states == expected, f'wrong interaction light {states}')


def north(base, name, timed=False):
    data, log = replay(base, name, timed)
    active = assembly(name, log)
    rows = re.findall(r'JC_FENGJIN_RUN i=(\d+) held=(\d) pending=(-?\d+) up=(\d)', log)
    require([int(r[0]) for r in rows] == list(range(145)), 'missing input telemetry')
    waiting = {'hold': [79, 80, 81], 'release': [79]}.get(name, [])
    ready = [] if name == 'hold' else list(range(82, 99))
    if name == 'recover':
        ready = list(range(82, 106)) + list(range(120, 141))
    for n, held, site, up in rows:
        i = int(n)
        require(int(site) == (1 if i in waiting else -1) and int(up) == int(i in ready),
                f'{name} input or interaction availability at {i}')
        if name in ('release', 'hold') and 79 <= i <= 82:
            require(int(held) == int(name == 'hold' or i == 79), 'E state')
    transitions = [i for i in range(len(rows)) if (i in ready) != (i-1 in ready)] if active else []
    signals(log, [('1', str(int(i in ready))) for i in transitions])
    light_frames = re.findall(r'\[\s*(\d+)\]LogTemp: Display: JC_FENGJIN_LIGHT site=1', log)
    require([int(f) for f in light_frames] == [int(data[i, 0]) for i in transitions],
            'light out of sync with interaction')
    return data[:, 1:]


def keys(base):
    normal = north(base, 'keys')
    held = north(base, 'hold')
    # Launching from a different point can change the final sub-centimetre offset.
    require(np.max(np.linalg.norm(normal[185:, 1:4]-held[185:, 1:4], axis=1)) < 1. and
            np.array_equal(normal[185:, 4:], held[185:, 4:]), 'early takeoff changed landing')
    require(np.allclose(normal, north(base, 'release'), atol=.1, rtol=0), 'release caused movement')
    north(base, 'recover')
    data, log, _, _ = track(base, 'west', side=True)
    assembly('west', log)
    require('-JinCiFengjinWest' in log and log.count('JC_FENGSUI_USE upper=0 seconds=2.25 signs=2') == 1 and
            'JC_FENGJIN_LIGHT site=0 ready=1' not in log.split('JC_FENGSUI_USE', 1)[0] and
            np.array_equal(np.flatnonzero(data[:300, 8]), np.arange(132, 200)) and
            data[225, 6] and data[225, 4] > 980 and data[225, 3] < -3400, 'west hold or landing')


def closeup(base, name):
    log = read(base, name, True)
    active = assembly(name, log)
    rows = re.findall(r'JC_FENGSUI_VIEW frame=(\d+) shot=(\d) lift=(\d) up=(\d) '
                      r'x=([-.\d]+) y=([-.\d]+) z=([-.\d]+)', log)
    require('JC_FENGSUI_END frames=270' in log and
            [tuple(map(int, r[:4])) for r in rows] ==
            [(i, i//90, int(i < 90), int(i >= 180)) for i in range(270)], 'three angles')
    signals(log, [('0', '1'), ('0', '0'), ('1', '1')] if active else [])
    return np.asarray(rows, float)


def compare(base, close):
    if close:
        visit, folder, stem, count = closeup, 'Fengsui/after', 'Fengsui', 270
    else:
        visit, folder, stem, count = north, 'Guilian', 'Guilian', 450
    paths, poses = [], []
    for name in ('before', 'after'):
        poses.append(visit(base, name))
        paths.append(frames(base/name/'Saved'/folder, stem, count))
    require(np.allclose(*poses, atol=.1, rtol=0), 'camera route mismatch')
    for i in ((55, 135, 220) if close else (53, 80, 94, 185, 264, 420)):
        a, b = [np.asarray(Image.open(p[i]).convert('RGB'), dtype=np.int16) for p in paths]
        require(a.shape == b.shape == (800, 1280, 3), 'resolution')
        diff = abs(b-a).max(axis=2) > 8
        middle = diff[100:710, 300:930].sum()
        print(i, 'all / center', diff.sum(), middle)
        if close or i < 100:
            require(middle > 1500, 'missing wind plate changes')
        else:
            require(diff.sum() < 1000, 'unrelated change after landing')
        if not close and i == 94:
            require(((b-a)[490:745, 300:750, 1] > 30).sum() > 1800, 'ready inlay')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('mode', choices=('keys', 'views', 'close', 'timing'))
    args = parser.parse_args()
    if args.mode == 'keys':
        keys(args.base)
    elif args.mode == 'timing':
        for sample in ('Base01', 'New02', 'New03', 'Base04'):
            north(args.base, sample, True)
        timing(args.base)
    else:
        compare(args.base, args.mode == 'close')
    print('PASS', args.mode)

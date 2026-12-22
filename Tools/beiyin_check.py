"""North approach, last step past the vent, lift and gallery entrance."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import require
from guilian_check import read
from xiyin_check import frames, site
from yuyin_check import read_capture


def replay(base, name, timed=False):
    log = read(base, name, True)
    active = '-JinCiFengjinStudy' in log or name not in ('before', 'beforeRecover', 'Base01', 'Base04')
    missed = name in ('beforeRecover', 'recover')
    delay = 42 if missed else 0
    held = name == 'hold' and '-JinCiFengjinHold' in log
    takeoff = 82 if held else 99 + delay
    site(log, True)
    require('-JinCiBeiyinStudy' in log and ('-JinCiBeiyinRecover' in log) == missed and
            ('-JinCiOldBeiyin' in log) != active and log.count('JC_BEIYIN beds=') == int(active),
            'wrong bank or route')
    require(log.count('JC_FENGSUI_USE upper=1 seconds=2.65 signs=2') == 1 and
            log.count('JC_RAFTERS ready=1') == 1 and 'JC_SAVE ' not in log and 'JC_LOAD ' not in log,
            'unexpected journal, flight or gallery entry')
    events = re.findall(r'\[\s*(\d+)\]LogTemp: Display: JC_LINGLAN_RUN i=(\d+) x=([-.\d]+) y=([-.\d]+) '
                        r'z=([-.\d]+) floor=(\d) gust=(\d) gallery=(\d) goal=\[(.*?)\] prompt=\[(.*?)\]', log)
    count = 450 + delay
    require(len(events) >= 381 if timed else len(events) == count and
            f'JC_LINGLAN_END frames={count} gallery=1' in log, 'short route')
    data = np.asarray([r[:-2] for r in events], float)
    _, i, x, y, z, floor, gust, loft = data.T
    require(np.isfinite(data).all() and np.array_equal(i, np.arange(len(i))) and
            np.all(floor[:takeoff]) and np.all(floor[takeoff+80:376+delay]) and
            np.array_equal(i[gust > 0], np.arange(takeoff, takeoff+80)) and
            np.array_equal(loft, i >= 376+delay), 'walk, flight or landing')
    cues = re.findall(r'JC_BEIYIN_RUN i=(\d+) cue=\[(.*?)\]', log)
    require([int(n) for n, _ in cues] == list(range(145)) and '按 S' in cues[0][1] and
            all((not s if active else '按 S' in s) for _, s in cues[9:16]), 'conflicting return cue')
    require(all('北风眼' in r[-2] and '按 W' in r[-2] for r in events[16:82]) and
            (gust[94] if held else '乘风登上三层' in events[94][-1]), 'vent approach')
    if missed:
        require(abs(y[110]-2463.45) < .2 and not events[110][-1] and
                all(('按 S 回盘' in r[-2]) == active for r in events[110:120]) and
                all('乘风登上三层' in r[-1] and '回盘' not in r[-2] for r in events[120:141]),
                'missed vent or recovery')
    require(np.allclose(data[184+delay, 2:5], (2210, 2351, 1492), atol=2) and
            '拓印' in events[210+delay][-1] and abs(x[264+delay]-3363) < 2 and
            '入梁廊' in events[264+delay][-1], 'upper deck interactions')
    if not timed:
        require('撤回平台' in events[420+delay][-1], 'gallery return')
    print(name, 'fork', cues[12][1], 'after pad', events[110][-2], 'entry', 376+delay)
    return data, log


def pair(base, names):
    tracks = [replay(base, n)[0][:, 1:] for n in names]
    require(np.allclose(*tracks, rtol=0, atol=.1), 'different movement')


def views(base):
    pair(base, ('before', 'after'))
    seq = [frames(base/n/'Saved/Guilian', 'Guilian', 450) for n in ('before', 'after')]
    for i in (12, 53, 80, 94, 128, 185, 264, 420):
        old, new = [np.asarray(Image.open(s[i]).convert('RGB'), dtype=np.int16) for s in seq]
        require(old.shape == new.shape == (800, 1280, 3), 'resolution')
        diff = abs(old-new).max(axis=2) > 8
        left, right = (diff[145:540, area].sum() for area in (slice(0, 510), slice(770, 1280)))
        title = diff[24:60, 896:1255].sum()
        print(i, 'left right title', left, right, title)
        if i == 12:
            require(title > 250, 'fork title unchanged')
        if i in (53, 80):
            require(min(left, right) > 500, 'missing coping')
        if i in (185, 264, 420):
            require(diff.sum() < 1000, 'unrelated deck change')


def timing(base):
    reference = None
    for name in ('Base01', 'New02', 'New03', 'Base04'):
        data, log = replay(base, name, timed=True)
        require('Tracing Screenshot' not in log and '-csvGpuStats' in log, 'timing mode')
        cols, rows = read_capture(log, user_dir=base/name, expected_frames=420)
        keys = ('FrameTime', 'GPUTime', 'View/PosX', 'View/PosY', 'View/PosZ')
        values = np.asarray([[float(rows[int(i)][cols.index(k)]) for k in keys] for i in data[:380, 0]])
        require(np.isfinite(values).all() and values[:, :2].min() > 0, 'timing counters')
        pose = np.hstack((data[:380, 1:], values[:, 2:]))
        require(reference is None or np.allclose(reference, pose, atol=.25, rtol=0), 'camera drift')
        reference = pose
        for phase, a, b in (('approach', 10, 99), ('flight', 99, 179), ('landing', 179, 265)):
            print(name, phase, 'frame and GPU median/p95', np.percentile(values[a:b, :2],
                  [50, 95], axis=0).T.round(2).tolist(), 'frame peak', round(values[a:b, 0].max(), 2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('mode', choices=('keys', 'views', 'timing'))
    args = parser.parse_args()
    if args.mode == 'keys':
        replay(args.base, 'keys')
        pair(args.base, ('beforeRecover', 'recover'))
    elif args.mode == 'views':
        views(args.base)
    else:
        timing(args.base)
    print('PASS', args.mode)

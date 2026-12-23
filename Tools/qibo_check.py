"""Compare the west coping on both approaches, through drawdown and lift."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import require
from xiyin_check import frames, track
from yuyin_check import read_capture


def replay(base, name, timed=False):
    data, log, rows, active = track(base, name, timed, side=True)
    # Puxian compares vegetation and guidance with Qibo water active on both takes.
    active = active or '-JinCiPuxianStudy' in log
    _, i, x, y, z, _, floor, _, gust = data.T
    require('-JinCiQiboStudy' in log and ('-JinCiOldQibo' in log) != active and
            re.findall(r'JC_QIBO pair=(\d)', log) == (['1'] if active else []) and
            'JC_TINGZHAO pair=1' in log and 'JC_YINPU_WATER material=MID_M_YingboWake_' in log,
            'wrong pond edition')
    require('JC_POND tide=-830.00 submerged=0 lilies=0' in log and
            np.all(floor[:149]) and np.all(floor[217:389]) and
            np.array_equal(i[gust > 0], np.r_[149:217] if timed else np.r_[149:217, 560:628]) and
            '乘风上廊' in rows[145][-1] and z[225] > 980 and y[225] < -3450, 'first walk or landing')
    rings = re.findall(r'JC_TINGZHAO_RING player=([-.\d]+),([-.\d]+) centre=([-.\d]+),([-.\d]+)', log)
    require(len(rings) == (1 if timed else 2) and re.findall(r'JC_YINPU_POOL rings=(\d+)', log) ==
            ['1', '0'] * len(rings), 'missing, overlapping or stuck ripple')
    for k, event in enumerate(rings):
        px, py, cx, cy = map(float, event)
        # Simulated mouse deltas can shift the path by a fraction of a centimetre.
        target = -1850 if not k else 1850
        tolerance = .1 if '-JinCiPuxianMouse' in log else 0.
        require(cx == -2888 and abs(py-target) <= tolerance, 'wrong bank')
        if active or k:
            require(-3150 <= px < -3100 and cy == py, 'early or displaced ripple')
        else:
            require(px < -3300 and abs(cy-py*2888/abs(px)) < .02, 'wrong control')
    require(abs(x[46]+3126.55) < .1 and all(('左侧' if active else '前方')+'深水' in r[-1]
            and '3 秒' in r[-1] for r in rows[44:65]), 'wrong south warning')
    if active:
        require(all('按 D' in r[-2] for r in rows[44:65]) and
                all(r[-2].endswith('按 W') and '深水' not in r[-1] for r in rows[86:120]),
                'guide must lead away from the water then towards the wind eye')
    if not timed:
        require(all('左侧深水' in r[-1] and '按 D' in r[-2] for r in rows[390:404]) and
                '乘风上廊' in rows[558][-1] and floor[-1] and y[-1] < -3450 and z[-1] > 980 and
                log.count('JC_FENGSUI_USE upper=0 seconds=2.25 signs=2') == 2, 'return from north')
    print(name, 'south', rings[0], rows[46][-2:], 'land', data[225, 2:5])
    return data, log


def compare(base, images):
    names = ('before', 'after')
    poses = [replay(base, n)[0][:, 1:] for n in names]
    require(np.allclose(*poses, atol=.1, rtol=0), 'movement changed')
    if not images:
        return
    shots = [frames(base/n/'Saved/Xiyin', 'Xiyin', 630) for n in names]
    for index in (15, 50, 100, 301, 319, 352, 385, 401):
        a, b = [np.asarray(Image.open(seq[index]).convert('RGB'), dtype=np.int16) for seq in shots]
        require(a.shape == b.shape == (800, 1280, 3), 'resolution')
        changed = abs(b-a).max(axis=2) > 8
        water = changed[285:680, :390].sum()
        print(index, 'total / west', changed.sum(), water)
        if index in (15, 50, 100, 401):
            require(water > 1500, 'water missing in gameplay')
        elif index in (301, 319):
            require(changed.sum() > 10000, 'no change at high water')
        else:
            require(changed.sum() < 500, 'water effect left on exposed stone')


def timing(base, reader=replay):
    reference = None
    for name in ('Base01', 'New02', 'New03', 'Base04'):
        data, log = reader(base, name, True)
        require('Tracing Screenshot' not in log and '-csvGpuStats' in log, 'not a timing run')
        cols, rows = read_capture(log, user_dir=base/name, expected_frames=450)
        keys = ('FrameTime', 'GPUTime', 'View/PosX', 'View/PosY', 'View/PosZ')
        values = np.array([[float(rows[int(n)][cols.index(k)]) for k in keys] for n in data[:389, 0]])
        pose = np.hstack((data[:389, 1:], values[:, 2:]))
        require(np.isfinite(values).all() and values[:, :2].min() > 0 and
                (reference is None or np.allclose(reference, pose, atol=.25, rtol=0)), 'timing or pose')
        reference = pose
        for part, a, b in (('walk', 12, 149), ('lift', 149, 217), ('water', 300, 330), ('drain', 330, 385)):
            print(name, part, 'frame and GPU median/p95',
                  np.percentile(values[a:b, :2], [50, 95], axis=0).T.round(2).tolist())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('mode', choices=('keys', 'views', 'timing'))
    args = parser.parse_args()
    if args.mode == 'timing':
        timing(args.base)
    else:
        compare(args.base, args.mode == 'views')
    print('PASS', args.mode)

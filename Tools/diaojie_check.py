"""Replay the north winch, validate the hinge and retain both stair routes."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import require
from jiechu_check import check, inspect


def trace(log, active):
    require('JC_DIAOJIE_END frames=450' in log and 'JC_SAVE ' not in log, 'incomplete or saved')
    rows = re.findall(r'JC_DIAOJIE_RUN i=(\d+) phase=(\d) level=([-.\d]+) visible=(\d) fixed=(\d) top=(\d) '
                      r'x=([-.\d]+) z=([-.\d]+)', log)
    require(len(rows) == 450, 'missing winch frame')
    a = np.array(rows, dtype=float)
    require(np.all(np.isfinite(a)) and np.array_equal(a[:, 0], np.arange(450)), 'invalid frames')
    i, phase, level, shown, fixed, top, x, z = a.T
    for start in range(0, 450, 150):
        segment = slice(start, start+150)
        require(np.allclose(a[segment, 1:], a[:150, 1:], atol=.02, rtol=0), 'winch shots differ')
    require(phase[0] == 1 and phase[149] == 3 and np.all(np.diff(phase[:150]) >= 0)
            and 104 <= np.sum(phase[:150] == 2) <= 106, 'incorrect phase timing')
    require(np.all(level[phase == 1] == 125.) and np.all(level[phase == 3] == -830.)
            and np.all(np.diff(level[:150]) <= 0), 'incorrect water level')
    opened = phase == 3
    require(np.array_equal(top, opened), 'moving ramp walkable or landing still locked')
    require(np.array_equal(shown, fixed) and np.array_equal(shown, opened | active), 'fixed stair missing')
    if active:
        require(np.max(abs(np.hypot(x-1585, z-1400)-np.hypot(460, 336))) < .015, 'pivot drift')
        require(np.all(z[phase == 1] > 1880.) and np.all(z[opened] == 1064.)
                and np.all(x[opened] == 1125.), 'hinge endpoints')
        dz = np.diff(z[:150])
        require(np.all(dz <= 0.) and np.count_nonzero(dz < -.01) > 90
                and np.max(np.hypot(np.diff(x[:150]), dz)) < 16., 'discontinuous swing')
    print('frames before opening, exposed bed with no fixed stair, final tip',
          np.sum(~opened[:150]), np.sum((level[:150] < -700.) & (shown[:150] == 0)), x[-1], z[-1])
    return a[:, :3]


def winch_cost(base):
    from guiting_check import route, timings

    def sample(folder, name, timed):
        inspect(folder, name)
        return route(folder, name, timed, ebb=True)

    timings(base, sample)


def winch(base, name):
    log = inspect(base, name)
    active = name != 'before'
    require('-JinCiDiaojieStudy' in log and log.count('JC_DRAINED') == 3, 'wrong winch replay')
    require(log.count('JC_DIAOJIE boards=1140 metal=3968 boxes=3') == int(active), 'incomplete hinge')
    return trace(log, active)


def compare(base):
    require(np.array_equal(winch(base, 'before'), winch(base, 'after')), 'different tide timing')
    for name in ('before', 'after'):
        folder = base / name / 'Saved' / 'Guilian'
        require(sorted(folder.glob('Guilian_*.png')) ==
                [folder / f'Guilian_{i:04d}.png' for i in range(450)], 'missing screenshot')
        for i in (0, 54, 130, 154, 200, 269, 319, 387, 411, 447):
            with Image.open(folder / f'Guilian_{i:04d}.png') as im:
                require(im.size == (1280, 800) and np.asarray(im.convert('L'))[180:650].std() > 8,
                        f'empty view {i}')


def leap(base, capture):
    log = inspect(base, 'leap')
    require('JC_DIAOJIE_LEAP_END frames=450' in log and 'JC_SAVE ' not in log
            and 'JC_DRAINED' not in log and 'JC_SLUICE opened' not in log, 'leap changed progression')
    require(log.count('JC_FENGSUI_USE upper=0 seconds=1.85 signs=2') == log.count('JC_FENGSUI_USE ') == 3,
            'lost or repeated midair input')
    rows = re.findall(r'JC_DIAOJIE_LEAP i=(\d+) x=([-.\d]+) y=([-.\d]+) z=([-.\d]+) floor=(\d) '
                      r'gust=(\d) phase=(\d) guard=(\d) goal=\[(.*?)\] prompt=\[(.*?)\]', log)
    require(len(rows) == 450 and '上行至转角' in rows[0][-2], 'missing ascent')
    for n in (0, 150, 300):
        shot = rows[n:n+150]
        i, x, y, z, floor, gust, phase, guard = np.array([r[:8] for r in shot], dtype=float).T
        require(np.array_equal(i, np.arange(n, n+150)) and np.all(phase == 1) and np.all(guard == 2),
                'changed guards or winch')
        require('借风跃回木桥' in shot[42][-1] and shot[61][-1] == '' and '北钟楼' in shot[114][-2],
                'wrong action at landing, in air or on bridge')
        require(np.all(gust[47:101] == 1) and np.sum(gust) == 56 and np.max(z) > 1440
                and np.all(np.diff(x[46:102]) < 0) and np.all(floor[47:102] == 0), 'blocked leap')
        require(np.all(floor[102:] == 1) and np.all(abs(x[102:] - 300.) < 5.)
                and np.all(abs(z[102:] - 992.) < 1.) and abs(y[114] - 2330.) < 2.
                and y[-1] > 2550., 'missed bridge or could not move after landing')
        print('launch', x[42], y[42], 'bridge', x[114], y[114], z[114], 'north', y[-1])
    if capture:
        folder = base / 'leap' / 'Saved' / 'Guilian'
        require(sorted(folder.glob('Guilian_*.png')) ==
                [folder / f'Guilian_{i:04d}.png' for i in range(150)], 'missing bridge leap capture')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('mode', choices=['keys', 'leap', 'winch', 'views', 'timing', 'upper', 'archive'])
    args = parser.parse_args()
    if args.mode == 'views':
        compare(args.base)
    elif args.mode == 'winch':
        winch_cost(args.base)
    elif args.mode == 'leap':
        leap(args.base, True)
    else:
        check(args.base, args.mode)
        if args.mode == 'keys':
            winch(args.base, 'winch')
            leap(args.base, False)

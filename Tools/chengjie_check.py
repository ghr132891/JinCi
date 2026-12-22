"""Inspect offering hall stair supports, approach input and wind landing."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image

from check_playtest import require
from xiyin_check import frames, timing, track, walk


def inspect(name, log, rows, data, timed, passage=False):
    probe = '-JinCiChengjieBlocked' in log
    recover = '-JinCiChengjieRescue' in log
    active = not probe and name not in ('before', 'Base01', 'Base04')
    require('-JinCiChengjieStudy' in log and 'JC_TINGZHAO pair=1' in log, 'wrong route')
    require(('-JinCiOldChengjie' in log) != active and
            ('JC_CHENGJIE ' in log) == active, 'wrong stair edition')
    if timed:
        return
    _, i, x, y, z, yaw, floor, wet, gust = data.T
    require(abs(x[390]+3483.) < 1 and abs(y[390]-1200.) < 1 and abs(yaw[390]+90.) < .1,
            'wrong offset approach')
    expected = '绕过献殿阶脚  ·  按 D 横移' if active else '沿岸去风眼  ·  按 W'
    require(rows[390][-2] == expected, 'wrong initial approach instruction')
    if probe:
        require(abs(x[455]+3483.) < 1. and np.all(np.abs(y[460:]-460.23) < 1.)
                and all(r[-2].endswith('按 W') for r in rows[460:500]) and not gust[390:].any(),
                'expected an interrupted straight approach on the old route')
        print('old W only, peak', np.max(z[455:530]), 'last position', *data[-1, 2:5])
        return
    if recover:
        require(np.all(np.abs(y[440:450]-460.23) < 1.) and all(r[-2] == expected for r in rows[440:450]),
                'blocked player has no escape direction')
    start = 468 if recover else 412
    require(np.all(floor[390:560] == 1) and np.all(np.abs(z[390:560]-242.15) < .5)
            and np.all(np.abs(x[start:560]+3370.) < 2.) and np.all(np.diff(y[416:521]) <= .1)
            and all(r[-2].endswith('按 W') and '深水' not in r[-1] for r in rows[start:start+45]),
            'rise, missed turn, drift or false warning')
    require(abs(y[557]+(933. if recover else 853.)) < 2. and '乘风上廊' in rows[557][-1]
            and np.array_equal(i[gust > 0], np.r_[149:217, 560:628] if passage else np.r_[226:294, 560:628]) and floor[-1]
            and z[-1] > 980. and y[-1] < -3450. and '铜羽' in rows[-1][-2],
            'second flight or landing')
    print(name, 'approach', *data[390, 2:5], 'past steps', *data[488, 2:5], 'landing', *data[-1, 2:5])


def descent(base, name):
    data, log, rows, _ = track(base, name, side=inspect)
    require('-JinCiChengjiePassage' in log and
            ('-JinCiChengjieBlocked' in log) == (name == 'before') and
            ('-JinCiChengjieRescue' in log) == (name != 'before'), 'wrong stair passage test')
    _, i, x, y, z, yaw, floor, wet, gust = data.T
    require(abs(x[0]+4210.) < 1. and abs(z[0]-502.) < 1. and floor[0] and
            np.all(np.diff(x[36:82]) >= -.1) and np.all(np.diff(z[36:89]) <= .5)
            and -3410. < x[90] < -3300. and abs(z[90]-242.) < 1. and floor[90],
            'stairs blocked or offset drop')
    require('乘风上廊' in rows[147][-1] and np.array_equal(i[:300][gust[:300]>0], np.arange(149,217))
            and floor[275] and z[275] > 980. and y[275] < -3450., 'landing after exit')
    inspect(name, log, rows, data, False, True)
    print(name, 'descent', *data[90, 2:5], 'first flight', *data[275, 2:5])
    return data


def compare(base, passage=False):
    takes = []
    paths = []
    for name in ('before', 'after'):
        data = descent(base, name) if passage else walk(base, name, side=inspect)[0]
        takes.append(data[:440 if passage else 630, 1:])
        paths.append(frames(base / name / 'Saved/Xiyin', 'Xiyin', 630))
    require(np.allclose(*takes, rtol=0, atol=.1), 'different paths')
    steps = (0, 47, 67, 84, 145, 303, 345, 385, 437, 485, 610) if passage else (
        49, 106, 138, 154, 180, 225, 303, 345, 385, 390, 457, 491, 610)
    for n in steps:
        images = []
        for seq in paths:
            with Image.open(seq[n]) as im:
                require(im.size == (1280, 800) and np.asarray(im.convert('L')).std() > 8, 'invalid image')
                images.append(np.asarray(im.convert('RGB'), dtype=np.int16)[160:680])
        changed = np.max(abs(images[0]-images[1]), axis=2) > 8
        count = int(changed.sum())
        print(n, 'changed pixels', count)
        if n in (138, 154, 303, 345, 385, 457):
            require(count > 3000, 'missing stair support')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('mode', choices=['keys', 'blocked', 'rescue', 'views', 'timing', 'traverse', 'passage'])
    args = parser.parse_args()
    if args.mode == 'timing':
        timing(args.base, side=inspect)
    elif args.mode in ('views','passage'):
        compare(args.base, args.mode == 'passage')
    elif args.mode == 'traverse':
        descent(args.base, 'keys')
    else:
        _, log = walk(args.base, 'keys', side=inspect)
        require(('-JinCiChengjieRescue' in log) == (args.mode == 'rescue'), 'wrong recovery test')
        require(('-JinCiChengjieBlocked' in log) == (args.mode == 'blocked'), 'wrong key test')

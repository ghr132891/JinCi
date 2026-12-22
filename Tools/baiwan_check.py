"""Verify both cypress banks, the orbit at the lamp line and the third channel."""
import argparse
from pathlib import Path

import numpy as np

from check_playtest import inspect_baiwan, require
from chiwen_check import replay, view
from jinglang_check import read_walk, timing
from xiyin_check import frames


def orbit(base, name):
    data, log = replay(base, name, circle=True)
    enabled = name not in ('before', 'southbase', 'Base01', 'Base04')
    extra = inspect_baiwan(name, log)
    require(('-JinCiOldBaiwan' in log) != enabled and extra == (44148 if enabled else 0)
            and log.count(f'JC_GARDEN_ZONE zone=walk batches=40 triangles={2114616+extra} ready=1') == 1,
            'unexpected version, walk batches or plant count')
    rows = read_walk(log)
    sign = -1 if name.startswith('south') else 1
    yaw = np.rad2deg(np.unwrap(np.deg2rad(data[305:417, 5])))
    require(abs((yaw[0]-yaw[-1])*sign-360) < .1 and np.all(sign*np.diff(yaw) <= .02),
            'camera did not complete one orbit')
    lost = [i for i in range(305, 417) if '回中轴' not in rows[i][-2]]
    require(not lost if enabled else 383 in lost, 'lost or untested return hint')
    if enabled:
        require(('按 D ' if sign < 0 else '按 A ') in rows[383][-2], 'wrong reversed key')
    print(name, 'lost frames', len(lost), 'at east', rows[383][-2])
    return data, log


def compare(base, names, images):
    path = [orbit(base, n)[0][:, 1:] for n in names]
    require(np.allclose(*path, atol=.1, rtol=0), 'walking path changed')
    if not images:
        return
    seq = [frames(base/n/'Saved/Chiwen', 'Walk', 640) for n in names]
    for i in (95, 165, 210, 300, 330, 350, 365, 383, 405, 460, 500, 540, 590):
        a, b = (view(s[i]) for s in seq)
        delta = abs(a-b).max(axis=2)
        print(names[1], i, 'scene / opposite bank / paving pixels above 24',
              *(int((region > 24).sum()) for region in (delta[110:680], delta[110:230], delta[490:640])))
        if i == 350:
            require((delta[110:230] > 24).sum() > 1800 and (delta[490:640] > 24).mean() < .01,
                    'no planting response or obstructed return path')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('mode', choices=('keys', 'views', 'timing'))
    args = parser.parse_args()
    if args.mode == 'timing':
        timing(args.base, orbit, 700, (('approach', 35, 170), ('bank', 305, 362),
                                      ('turn', 362, 417), ('walk', 35, 605)))
    else:
        compare(args.base, ('before', 'after'), args.mode == 'views')
        compare(args.base, ('southbase', 'south'), args.mode == 'views')
    print('PASS', args.mode)

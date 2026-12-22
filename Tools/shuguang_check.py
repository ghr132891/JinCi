"""Check avenue cascade settings, pool-side camera turns and east-facing returns."""
import argparse
from pathlib import Path

import numpy as np

from check_playtest import inspect_baiwan, inspect_shuguang, require
from chiwen_check import view, walk_data
from jinglang_check import timing
from xiyin_check import frames


def verify(base, name, reverse=False, junction=False):
    active = name not in ('before', 'southbase', 'eastbase', 'Base01', 'Base04')
    west, south = not junction and not name.startswith('east'), 'south' in name
    through = reverse and not west
    data, log, rows = walk_data(base, name, circle=True, active=True, west=west, south=south, through=through)
    inspect_shuguang(name, log, active)
    require('-JinCiShuguangStudy' in log and ('-JinCiShuguangReturn' in log) == reverse and
            inspect_baiwan(name, log) == 44148 and
            log.count('JC_GARDEN_ZONE zone=walk batches=40 triangles=2158764 ready=1') == 1,
            'wrong study, light or plant generation')
    yaw = np.rad2deg(np.unwrap(np.deg2rad(data[305:417, 5])))
    sign = -1 if south else 1
    require(abs((yaw[0]-yaw[-1])*sign-(180 if reverse else 360)) < .1 and
            np.all(sign*np.diff(yaw) <= .02) and np.all(abs(data[416:, 5]-yaw[-1]) < .1),
            'camera did not complete or hold the turn')
    goals = [r[-2] for r in rows]
    target = '第三渠' if west else '水镜台'
    lateral = '按 A ' if south != reverse else '按 D '
    require(all('回中轴' in goals[i] and target in rows[i][-1] for i in range(283, 445)) and
            all(lateral in goals[i] for i in (416, 435)) and
            all('按 S ' in g for g in goals[342:363]), 'lost bank or incorrect strafe')
    key = 'S' if reverse else 'W'
    if active or not reverse:
        require(all(target in g and f'按 {key} ' in g for g in goals[445:540]), 'lost route after strafe')
    else:
        fallback = '青衣纸偶' if west else '直行至献殿'
        require(all(fallback in g for g in goals[445:540]), 'old interruption missing')
    if through and active:
        require(all('水镜台' in goals[i] and '按 S ' in goals[i] for i in range(540, 860)) and
                any('倒字' in g for g in goals[860:890]) and
                all('第三渠' in goals[i] and '按 S ' in goals[i] for i in range(890, 1080)),
                'lost objective beyond pool exit, rubbing or third channel')
    if west or through:
        require(f'{key} 回第三渠' in goals[-1], 'failed channel handoff')
    else:
        require('水镜台' in goals[-1] and f'按 {key} ' in goals[-1], 'missed theatre')
    print(name, goals[435], goals[460], goals[-1])
    return data, log


def compare(base, pair, images):
    paths = [verify(base, n, not images or n.startswith('south'))[0][:, 1:] for n in pair]
    require(np.allclose(*paths, atol=.1, rtol=0), 'movement changed')
    if not images:
        return
    shots = [frames(base/n/'Saved/Chiwen', 'Walk', 640) for n in pair]
    for i in (85, 130, 176, 210, 275, 330, 350, 375, 383, 387, 405, 435, 460, 520, 590):
        a, b = (view(s[i])[112:680] for s in shots)
        err = abs(a-b).max(axis=2)
        print(pair[-1], i, 'mean / changed >8 / >48',
              round(err.mean(), 3), int((err > 8).sum()), int((err > 48).sum()))
        require(err.mean() < 6 and (err > 48).mean() < .025, f'excessive scene change at {i}')
        if i == 130:
            require((err > 8).sum() > 1000, 'no visible moving shadow change')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('mode', choices=('keys', 'views', 'timing', 'junction'))
    args = parser.parse_args()
    if args.mode == 'junction':
        timing(args.base, lambda p, n: verify(p, n, junction=True), 700,
               (('fork', 40, 164), ('eastpool', 164, 270), ('walk', 35, 605)))
    elif args.mode == 'timing':
        timing(args.base, verify, 700, (('approach', 35, 170), ('bank', 305, 362),
                                        ('turn', 362, 417), ('east', 378, 391), ('walk', 35, 605)))
    else:
        compare(args.base, ('before', 'after'), args.mode == 'views')
        compare(args.base, ('southbase', 'south'), args.mode == 'views')
        if args.mode == 'keys':
            through = [verify(args.base, n, True)[0][:, 1:] for n in ('eastbase', 'east')]
            require(np.allclose(*through, atol=.1, rtol=0), 'east crossing changed')
            verify(args.base, 'eastsouth', True)
    print('PASS', args.mode)

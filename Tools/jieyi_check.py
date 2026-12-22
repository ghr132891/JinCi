"""Run the same pillar and side-door walks with the stair pool material."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import require, inspect_zemai
from chihen_check import gate, passage, turn
from jiechu_check import check


def canal(base):
    gate(base, 360)
    walk = (base / 'keys.qa').read_text(errors='replace')
    passage(walk, True, True)
    turn(walk, True)
    log = (base / 'canal.qa').read_text(errors='replace')
    for text in (log, walk):
        require('JC_JIEYI bed=M_JieyiBed' in text, 'old bed')
        inspect_zemai('canal', text, arch=True, tracks=True)
    poses = re.findall(r'JC_JIEYI_REST i=(\d+) yaw=([-.\d]+) goal=\[(.*?)\]', log)
    require([int(i) for i, _, _ in poses] == list(range(90)), 'missing stair view')
    require(all('水宫侧洞' in goal and goal.endswith('按 W') for _, _, goal in poses),
            'stationary player sent back up the stair')
    require(float(poses[0][1]) == 78 and float(poses[-1][1]) == 102, 'gate angle sweep')
    require('JC_TINGGEN_CANAL step=314 goal=[水宫侧洞  ·  可进入镇水前殿]' in log, 'wrong objective at E')
    print('PASS 90 stationary side-door views, E at gate and return to white stair')


def difference(base):
    def image(side, n):
        p = base / side / 'Saved' / 'Guilian' / f'Guilian_{n:04d}.png'
        with Image.open(p) as frame:
            return np.asarray(frame.convert('RGB'), dtype=np.int16)
    for n in (42, 108, 280, 344):
        d = np.abs(image('before', n) - image('after', n)).max(axis=2)
        lower = np.count_nonzero(d[510:720] > 8)
        scene = np.count_nonzero(d[175:720] > 8)
        if n < 140:
            require(1200 < lower < 62000, f'no local water change at row {n}')
        else:
            require(scene < 250, f'film changed the white stair or bridge at {n}')
        print(n, 'lower', lower, 'scene', scene)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('mode', choices=['keys', 'views', 'timing', 'upper', 'archive', 'canal'])
    args = parser.parse_args()
    if args.mode == 'canal':
        canal(args.base)
    else:
        first = {'keys': 'keys', 'views': 'after', 'timing': 'New02', 'upper': 'New02', 'archive': 'Write'}
        log = (args.base / (first[args.mode] + '.log')).read_text(errors='replace')
        require('-JinCiJieyiReview' in log and 'JC_JIEYI bed=M_JieyiBed' in log, 'wrong capture')
        check(args.base, args.mode)
        if args.mode == 'views':
            difference(args.base)

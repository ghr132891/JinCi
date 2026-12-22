"""Verify near-sector replacement, mouse correction, keyboard trip and waterline."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import require
from qibo_check import replay, timing
from xiyin_check import frames


def bank(log, current):
    names = [f'Chuiman{i}' for i in range(8)]
    if current:
        names[4] = 'Puxian4'
    require('-JinCiPuxianStudy' in log and ('-JinCiOldPuxian' in log) != current and
            re.findall(r'JC_FENAN mesh=SM_(\w+) wet=1 cast=1 collision=0', log) == names and
            'JC_CHUIMAN tile=4 leaf=M_ChuimanLeaf' in log and
            'JC_FENAN_RANGE visible=1 far=0 shown=8' in log, 'wrong near bank, slots or collision')


def review(base, name):
    poses, log = replay(base, name)
    current = name != 'before'
    bank(log, current)
    cues = re.findall(r'JC_XIYIN_RUN .*?goal=\[(.*?)\] prompt=', log)
    expected = '视角向右转 15°' if current else '对准青带'
    require(expected in cues[0] and '按 W' in cues[24], 'initial aim')
    if name == 'mouse':
        require('-JinCiPuxianMouse' in log and '视角向左转 15°' in cues[12] and
                all(abs(poses[n, 5]-90.) < .1 and '按 W' in cues[n] for n in (10, 23)),
                'mouse correction failed')
    return poses[:, 1:]


def compare(base, images):
    old, new = [review(base, n) for n in ('before', 'after')]
    require(np.allclose(old, new, atol=.1, rtol=0), 'different route')
    if not images:
        mouse = review(base, 'mouse')
        require(np.allclose(new[25:], mouse[25:], atol=.1, rtol=0), 'unexpected mouse travel')
        return
    seq = [frames(base/n/'Saved/Xiyin', 'Xiyin', 630) for n in ('before', 'after')]
    for n in (4, 50, 100, 301, 319, 352, 385, 401):
        a, b = [np.asarray(Image.open(s[n]).convert('RGB'), dtype=np.int16) for s in seq]
        require(a.shape == b.shape == (800, 1280, 3), 'resolution')
        diff = abs(a-b).max(axis=2) > 8
        print(n, 'changed / vegetation / title', diff.sum(), diff[240:735, :545].sum(), diff[40:90, 905:].sum())
        if n == 4:
            require(diff[40:90, 905:].sum() > 250, 'invisible direction')
        if n == 50:
            require(diff[240:735, :545].sum() > 1000, 'missing plants during play')
        if n in (301, 319):
            require(diff.sum() > 10000, 'missing close view')
        if n in (352, 385, 401):
            require(diff.sum() < 500, 'changed exposed bed or opposite route')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('mode', choices=('keys', 'views', 'timing'))
    args = parser.parse_args()
    if args.mode == 'timing':
        for sample in ('Base01', 'New02', 'New03', 'Base04'):
            bank((args.base/f'{sample}.log').read_text(errors='replace'), sample.startswith('New'))
        timing(args.base)
    else:
        compare(args.base, args.mode == 'views')
    print('PASS', args.mode)

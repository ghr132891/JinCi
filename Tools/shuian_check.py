"""West-bank rushes, edge guidance and drawdown from the two wind approaches."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import require
from qibo_check import replay, timing

FRAMES = (4, 15, 32, 44, 50, 62, 74, 86, 100, 125, 145, 166, 217, 301, 312, 319, 326, 333, 337, 341, 348, 352, 365, 385, 390, 401, 414, 441, 490, 548, 558, 629)


def route(base, name, active):
    data, log = replay(base, name)
    require(log.count('JC_SHUIAN ') == int(active) and '-JinCiPuxianStudy' in log,
            'wrong rush layer')
    return data[:, 1:], log


def contact(log, active):
    require(log.count('JC_PUZHAO pair=1') == int(active) and 'JC_PUZHAO pair=0' not in log,
            'rush reflection fallback or wrong pair')
    rows = re.findall(r'JC_XIYIN_RUN .*?goal=\[(.*?)\] prompt=\[(.*?)\]', log)
    require(all(('按 D 退回石道' if active else '按 W') in g and '左侧深水' in p
                for g, p in rows[31:36]), 'approach warning out of sync')
    require(all('退回石道' not in rows[i][0] for i in (15, 50, 86, 100, 145, 217)),
            'braking cue stayed on screen')


def keys(base, rush=False):
    first, control = route(base, 'before', rush)
    new, log = route(base, 'after', True)
    mouse, turned = route(base, 'mouse', True)
    edge, lip = route(base, 'rim', True)
    if rush:
        contact(control, False)
        for sample in (log, turned, lip):
            contact(sample, True)
    require(np.allclose(first, new, atol=.1, rtol=0) and
            np.allclose(new[25:], mouse[25:], atol=.1, rtol=0), 'control or mouse drift')
    require('-JinCiPuxianMouse' in turned and '视角向左转 15°' in turned and
            '视角向右转 15°' in turned, 'both mouse directions')
    rows = re.findall(r'JC_XIYIN_RUN .*?goal=\[(.*?)\] prompt=\[(.*?)\]', lip)
    require('-JinCiShuianRim' in lip and np.all((-3020 < edge[390:396, 1]) & (edge[390:396, 1] <= -3000))
            and all('按 D' in a and '左侧深水' in b for a, b in rows[390:396]), 'unprotected lip')
    require(abs(edge[421, 1]+3380) < .1 and all(a.endswith('按 S') and not b for a, b in rows[421:460]),
            'north return blocked')
    print('closest dry stop cm', round(-3000-edge[391, 1], 2), 'landing', edge[-1, 1:4])


def views(base, current='after', rush=False, prior=None):
    source, previous = prior or (base, 'before')
    old, control = route(source, previous, rush)
    new, log = route(base, current, True)
    if rush:
        contact(control, False)
        contact(log, True)
        maps = set(re.findall(r'JC_CHENGBO_MAP name=(\w+) max=\d+ bytes=\d+', log))
        require(maps == {'T_Court','T_Spring_N','T_PuzhaoShore','T_YiheContact'}, 'wrong texture requests')
    require(np.allclose(old, new, atol=.1, rtol=0), 'different positions')
    expected = [f'Xiyin_{n:04d}' for n in FRAMES]
    require(re.findall(r'Tracing Screenshot "(Xiyin_\d+)" taken with size: 1280 x 800', log) == expected,
            'incomplete new frames')
    for index, stem in zip(FRAMES, expected):
        a, b = [np.asarray(Image.open(folder/run/'Saved/Xiyin'/(stem+'.png')).convert('RGB'), dtype=np.int16)
                for folder, run in ((source, previous), (base, current))]
        require(a.shape == b.shape == (800, 1280, 3) and b.std() > 8, 'resolution or black frame')
        changed = abs(a-b).max(axis=2) > 10
        if rush:
            if index in (44, 50, 62):
                require((abs(a-b).max(axis=2)[285:734, :462] > 3).sum() > 1600,
                        'missing contact in the player view')
            if index == 32:
                require(changed[24:94, 910:].sum() > 1000, 'unchanged warning')
            if index in (333, 337):
                require((abs(a-b).max(axis=2) > 3).sum() > 3000, 'missing rush reflection')
            if index in (365, 385, 401):
                require(changed.sum() < 150, 'residual highlight or changed north bank')
            print(index, 'changed pixels', changed.sum())
            continue
        if index in (15, 50, 100):
            require(changed[270:735, :490].sum() > 1100, 'no new ground cover on walk')
        if index in (301, 319, 337):
            require(changed.sum() > 15000, 'missing rushes on coping')
        if index >= 348:
            require(changed.sum() < 500, 'unexpected change below cap or on opposite approach')
        print(index, 'changed pixels', changed.sum())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('mode', choices=('keys', 'views', 'timing'))
    parser.add_argument('--puzhao', action='store_true')
    args = parser.parse_args()
    if args.mode == 'timing':
        for name in ('Base01', 'New02', 'New03', 'Base04'):
            log = (args.base/(name+'.log')).read_text(errors='replace')
            expected = 'JC_PUZHAO pair=1' if args.puzhao else 'JC_SHUIAN '
            require(log.count(expected) == int(name.startswith('New')), 'wrong timing pair')
            if args.puzhao:
                require('JC_SHUIAN ' in log, 'missing rush geometry')
        timing(args.base)
    elif args.mode == 'keys':
        keys(args.base, args.puzhao)
    else:
        views(args.base, rush=args.puzhao)
    print('PASS', args.mode)

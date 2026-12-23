"""Check the folded return stair, keyboard turns and the cost of the upper view."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import require
from guilian_check import read, timing
from yuyin_check import read_capture


def inspect(base, name):
    log = read(base, name, True)
    active = name not in ('before', 'Base01', 'Base04')
    require(('-JinCiOldZhejie' in log) != active and
            'JC_LONGCHU base=8728 keys=144 seal=948 old=3 collision=0' in log, 'wrong deck')
    mesh = re.findall(r'JC_ZHEJIE wood=(\d+) fittings=(\d+) boxes=(\d+) invalid=(\d+)', log)
    require(len(mesh) == log.count('JC_ZHEJIE ') == int(active), 'missing or duplicate stair')
    if active:
        timber, trim, boxes, bad = map(int, mesh[0])
        target = (6276, 15840, 25, 0) if name == 'stair' else (6276, 13896, 19, 0)
        if name == 'stair' and '-JinCiDiaojieReview' in log:
            target = (8604 if 'JC_CHUTAI posts=6 pads=60 blades=270' in log else 6276, 17120, 25, 0)
        require((timber, trim, boxes, bad) == target, str(mesh))
    return log


def route(base, name):
    log = inspect(base, name)
    require('JC_CHUISHOU_END frames=570 gallery=0' in log and 'JC_SAVE ' not in log and
            log.count('JC_SLUICE opened') == 1, 'did not exit with a single valve interaction')
    rows = re.findall(r'JC_LONGCHU_RUN i=(\d+) x=([-.\d]+) y=([-.\d]+) z=([-.\d]+) floor=(\d) gallery=(\d) '
                      r'armed=(\d) sluice=(\d) turn=([-.\d]+) lit=(\d) goal=\[(.*?)\] prompt=\[(.*?)\]', log)
    require(len(rows) == 570, 'missing trace')
    data = np.asarray([r[:-2] for r in rows], float)
    i, x, y, z, floor, gallery, armed, sluice, turn, lit = data.T
    require(np.isfinite(data).all() and np.array_equal(i, np.arange(570)) and
            np.array_equal(gallery, i < 6) and np.array_equal(armed, i >= 46) and
            np.array_equal(sluice, i >= 194) and np.all(turn[68:] == 1) and np.all(lit[20:]),
            'pillar, gate or light changed')
    air = np.flatnonzero((i >= 20) & (floor == 0))
    print(name, 'air frames', len(air), 'min Z', z[20:].min(), 'final XYZ', *data[-1, 1:4])
    if name != 'before':
        require(log.count('JC_LIGHT region=deck ') == 1 and
                log.find('JC_LIGHT region=court', log.index('JC_LIGHT region=deck')) > 0,
                'did not restore outdoor lighting')
        require(not len(air) and np.max(abs(np.diff(z[20:]))) < 46, 'fall or step discontinuity')
        for n, target in [(211, (3094, 2330, 1492)), (332, (1000, 2330, 1156)),
                          (447, (1000, 570, -20)), (489, (1450, 570, -20)), (569, (1450, 0, 92))]:
            require(np.max(abs(data[n, 1:4] - target)) < 55, f'missed landing {n}')
        for n, cue in [(280, '西端折阶'), (340, '顺木阶下行'), (450, '转上白石阶'),
                       (497, '上白阶'), (518, '走到桥中线')]:
            require(cue in rows[n][-2] and '按 W' in rows[n][-2], f'cue {n}')
    else:
        require(len(air) > 15, 'baseline no longer reproduces the drop')
    return data


def views(base):
    before, after = (route(base, name) for name in ('before', 'after'))
    require(np.allclose(before[:285, :8], after[:285, :8], atol=.1), 'different approach')
    for name in ('before', 'after'):
        here = base / name / 'Saved' / 'Guilian'
        files = sorted(here.glob('Guilian_*.png'))
        require([p.name for p in files] == [f'Guilian_{n:04}.png' for n in range(570)], 'frame sequence')
        for n in [0, 45, 194, 275, 283, 305, 345, 390, 441, 466, 514, 569]:
            with Image.open(files[n]) as img:
                require(img.size == (1280, 800) and np.asarray(img.convert('L'))[180:670].std() > 10,
                        f'empty capture {n}')


def profile(base):
    timing(base, keep_lotus=True, point='upper')
    print('Frame zero / frames 1–59 P95 / frames 60–219 over 16.67 ms / PSO hitches reported')
    for name in ('Base01', 'New02', 'New03', 'Base04'):
        log = inspect(base, name)
        target = 'deck sun=9.05 yaw=34.0 csm=9400' if name.startswith('New') else 'court sun=9.05 yaw=34.0 csm=13800'
        require('JC_LIGHT region=' + target in log, 'incorrect shadow profile')
        cols, rows = read_capture(log, user_dir=base / name)
        dt = np.asarray([float(r[cols.index('FrameTime')]) for r in rows])
        require(np.isfinite(dt).all() and np.all(dt > 0), 'invalid frame time')
        hitches = re.findall(r'LogPSOHitching: Encountered (\d+) PSO creation hitches', log)
        print(name, round(dt[0], 2), round(np.sort(dt[1:60])[56], 2),
              np.count_nonzero(dt[60:] > 16.67), hitches[-1] if hitches else 'unreported')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('mode', choices=['keys', 'views', 'timing'])
    args = parser.parse_args()
    if args.mode == 'keys':
        route(args.base, 'keys')
    else:
        (views if args.mode == 'views' else profile)(args.base)

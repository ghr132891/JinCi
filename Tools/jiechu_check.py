"""Validate the lower stair supports, the two clear lanes and the stair above."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import require
from guilian_check import archive, read, timing
from yuyin_check import read_capture
from zhejie_check import route as upper


def inspect(base, name):
    log = read(base, name, True)
    stair_film = '-JinCiJieyiReview' in log
    changed = name not in ('before', 'Base01', 'Base04')
    draw = '-JinCiDiaojieReview' in log or '-JinCiDiaojieStudy' in log
    new = changed or stair_film or draw
    require(('-JinCiOldJiechu' in log) != new and '-JinCiOldZhejie' not in log, 'wrong stair')
    moss = 'JC_CHUTAI posts=6 pads=60 blades=270' in log
    stone = '14052 sedge=10008' if moss else '10812 sedge=4608'
    require(log.count(f'JC_JIECHU stone={stone} ready=1') == log.count('JC_JIECHU ') == int(new),
            'stone or sedge fallback')
    target = 'fittings=15840 boxes=25' if new else 'fittings=13896 boxes=19'
    if draw:
        require(('-JinCiOldDiaojie' in log) != changed and '-JinCiOldJieyi' not in log, 'wrong hinge')
        require(log.count('JC_DIAOJIE ') == int(changed), 'missing hinge or fallback')
        if changed:
            target = 'fittings=17120 boxes=25'
    wood = 8604 if moss else 6276
    require(f'JC_ZHEJIE wood={wood} {target} invalid=0' in log, 'stair collision or invalid normals')
    if stair_film:
        require(('-JinCiOldJieyi' in log) != changed, 'wrong stair film')
    material = 'M_JieyiBed' if draw or (stair_film and changed) else 'M_ChihenBed'
    require(f'JC_ZEMAI bed={material} top=-700.0 walkable=1 bound=1' in log, 'pond material')
    if material == 'M_JieyiBed':
        require(log.count('JC_JIEYI bed=M_JieyiBed') == 1 and 'JC_CHIHEN bed=' not in log, 'film fallback')
    return log


def trace(base, name):
    log = inspect(base, name)
    require('JC_JIECHU_END frames=420 high=0 dry=1' in log and 'JC_SAVE ' not in log, 'incomplete or saved')
    rows = re.findall(r'JC_JIECHU_RUN i=(\d+) x=([-.\d]+) y=([-.\d]+) z=([-.\d]+) floor=(\d) marks=(\d) goal=\[(.*?)\]', log)
    require(len(rows) == 420, 'trace count')
    data = np.asarray([r[:-1] for r in rows], float)
    i, x, y, z, floor, marks = data.T
    require(np.array_equal(i, np.arange(420)) and np.isfinite(data).all() and np.all(floor == 1), 'lost footing')
    require(np.max(abs(z[:160] + 607.85)) < 1 and marks[90] and not marks[-1], 'silt or wet contact')
    require(abs(x[-1]-1450) < 60 and abs(y[-1]) < 85 and abs(z[-1]-92) < 1, 'missed bridge centre')
    require('上白阶' in rows[242][-1] and '走到桥中线' in rows[330][-1], 'stone step cues')
    if name == 'block':
        require(np.allclose(y[23:44], 505, atol=1) and np.allclose(x[:44], 902, atol=1), 'walked into base')
        require('绕开柱础  ·  按 A' in rows[40][-1] and '穿过阶下双柱  ·  按 W' in rows[65][-1],
                'no sidestep after impact')
        require(np.allclose(x[62:162], 1000, atol=4) and y[164] > 1880, 'could not recover from stop')
    elif name == 'side':
        require(np.allclose(x[:160], 730, atol=1) and '沿木阶外侧  ·  按 W' in rows[40][-1], 'outer lane')
    else:
        require(np.allclose(x[:160], 1000, atol=1) and np.min(np.diff(y[:150])) >= 0, 'central lane')
        require('穿过柱间' in rows[0][-1] and '白阶入口' in rows[150][-1], 'approach or exit cue')
        require(('穿过阶下双柱' in rows[40][-1]) == ('-JinCiOldJiechu' not in log), 'missing guide')
    print(name, 'first row', x[40], y[40], 'foot', x[164], y[164], 'bridge', *data[-1, 1:4])
    return data


def startup(base, name, log):
    # Frame zero includes editor startup. Retain frames 1..59 separately
    # from the steady capture. A single slow render is easily lost in P95.
    cols, rows = read_capture(log, user_dir=base / name)
    counters = ['FrameTime', 'RenderThreadTime', 'GPUTime',
                'Exclusive/RenderThread/RDG_Execute', 'Exclusive/GameThread/EventWait']
    require(all(k in cols for k in counters), 'expected UE 5.9 render thread counters')
    slots = [cols.index(k) for k in counters]
    samples = np.array([[float(row[i]) for i in slots] for row in rows])
    early, steady = samples[1:60], samples[60:]
    require(np.isfinite(early).all() and np.all(early[:, 0] > 0), 'invalid startup capture')
    require(len(steady) == 160 and np.isfinite(steady).all() and np.all(steady[:, 0] > 0),
            'invalid steady capture')
    peak = 39 + int(np.argmax(early[39:, 0]))
    print(name, 'P95 (1-59)', round(np.sort(early[:, 0])[56], 2),
          'slowest (40-59)', peak + 1, 'frame / render / GPU / RDG / game wait',
          *[round(v, 2) for v in early[peak]])
    # The same stall can arrive after warm-up. Report it even if fewer
    # than five percent of frames were affected.
    longest = int(np.argmax(steady[:, 0]))
    print(name, 'over 33.33 ms (60-219)', np.count_nonzero(steady[:, 0] > 33.33),
          'peak frame', 60 + longest, 'frame / render / GPU / RDG / game wait',
          *[round(v, 2) for v in steady[longest]])


def check(base, mode):
    if mode in ('timing', 'upper'):
        for name in ('Base01', 'New02', 'New03', 'Base04'):
            startup(base, name, inspect(base, name))
        timing(base, keep_lotus=True, point='seats' if mode == 'timing' else 'upper')
    elif mode == 'archive':
        inspect(base, 'Write')
        inspect(base, 'Resume')
        archive(base)
    elif mode == 'views':
        require(np.allclose(trace(base, 'before'), trace(base, 'after'), atol=.1), 'different walks')
        for name in ('before', 'after'):
            directory = base / name / 'Saved' / 'Guilian'
            require(sorted(directory.glob('Guilian_*.png')) ==
                    [directory / f'Guilian_{n:04}.png' for n in range(420)], 'missing view')
            for n in (0, 40, 55, 90, 118, 160, 224, 285, 330, 419):
                with Image.open(directory / f'Guilian_{n:04}.png') as image:
                    require(image.size == (1280, 800) and np.asarray(image.convert('L'))[180:650].std() > 8,
                            f'empty view {n}')
    else:
        for name in ('keys', 'block', 'side'):
            trace(base, name)
        inspect(base, 'stair')
        upper(base, 'stair')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('mode', choices=['keys', 'views', 'timing', 'upper', 'archive'])
    args = parser.parse_args()
    check(args.base, args.mode)

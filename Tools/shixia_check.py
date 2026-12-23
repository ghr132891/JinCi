"""Compare east-pool copings and a resumed keyboard trip through channel three."""
import argparse
from pathlib import Path
import re
from zlib import crc32

import numpy as np

from check_playtest import inspect_baiyi, inspect_chiwen, inspect_shixia, require
from chiwen_check import view, walk_data
from jinglang_check import timing
from shilu_check import rig, snapshots


def walk(base, name):
    data, log, rows = walk_data(base, name, circle=True, active=True, west=False,
                                south=name.startswith('south'), grouped=True, shelf=True)
    active = rig(name, log, stone=True)
    inspect_shixia(name, log, active=active)
    inspect_baiyi(name, log)
    require('-JinCiHananStudy' in log and all('回中轴' in r[-2] for r in rows[283:445]) and
            all('按 W ' in r[-2] and '水镜台' in r[-2] for r in rows[445:540]), 'pool return')
    return data, log


def canal_records(base, name, *, active, finish):
    write, resume = [(base/f'{name}-{phase}.log').read_text(errors='replace') for phase in ('Write', 'Resume')]
    for log in (write, resume):
        require('LogExit: Exiting.' in log and '-JinCiShixiaCanal' in log and
                not re.search('JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material', log),
                'canal run')
        inspect_chiwen(name, log, grouped=True, shelf=True)
        inspect_shixia(name, log, active=active)
    require('JC_HANAN_WRITE manual=1 auto=2' in write and
            'JC_HANAN_RESUME manual=1 auto=2 lessons=3 retry=1 canal=1' in resume and
            finish in resume, 'missing progress')
    records = list((base/name/'Saved/SaveGames').glob('*.sav'))
    require(len(records) == 3 and len({p.stem[:-2] for p in records}) == 1, 'unexpected slots')
    data = {}
    for p in records:
        require(re.fullmatch('JinCi_ArchiveTest_[0-9A-F]{32}_[ABM]', p.stem), 'profile')
        d = data[p.stem[-1]] = p.read_bytes()
        require(len(d) == 45 and d[:2] == b'JC' and d[7] == 0 and d[23] == 3 and
                crc32(d[:-4]) == int.from_bytes(d[-4:], 'little'), 'record integrity')
    def serial(d):
        return int.from_bytes(d[-8:-4], 'little')
    older, newer = sorted((data['A'], data['B']), key=serial)
    loads = list(map(int, re.findall(r'JC_LOAD (\d+) floor=0', resume)))
    require(loads == [serial(older), serial(data['M']), serial(older)] and
            re.findall(r'JC_SAVE (\d+) floor=0', resume) == [str(serial(newer))] and
            serial(newer) == serial(older)+1 and len({d[33:37] for d in data.values()}) == 1 and
            [(d[2], d[21], d[24]) for d in (data['M'], older, newer)] ==
            [(6, 2, 4), (6, 3, 4), (4, 3, 1)], 'manual slot or west of stage checkpoint')
    return resume


def canal_data(base, name, *, active, count):
    resume = canal_records(base, name, active=active,
                           finish=f'JC_SHIXIA_END frames={count} life=100 pages=2 lessons=3')
    rows = re.findall(r'JC_SHIXIA_WALK i=(\d+) x=(-?[\d.]+) y=(-?[\d.]+) z=(-?[\d.]+) yaw=(-?[\d.]+) '
                      r'goal=\[([^\]]+)\] tip=\[([^\]]*)\]', resume)
    trail = np.array([r[:5] for r in rows], float)
    require(len(trail) == count and np.isfinite(trail).all(), 'incomplete walking sequence')
    return trail, rows, resume


def canal(base, name, rendered):
    current = name == 'current'
    trail, rows, _ = canal_data(base, name, active=current, count=616)
    i, x, y, z, yaw = trail.T
    require(np.array_equal(i, np.arange(616)) and np.isfinite(trail).all() and abs(x[0]+20370.) < .2 and
            np.all(np.diff(x[30:358]) < -9.) and np.all(np.diff(x[420:590]) < -8.) and
            np.all((y[40:] > 30.) & (y[40:] < 60.)) and z.min() > 3650 and z[516] < 3660 and
            z[-1] > 3690 and x[-1] < -25600 and yaw[415] == 180., 'channel crossing, turn or collision')
    approach = np.flatnonzero((x <= -23600.) & (x > -24780.))
    require(len(approach) > 150 and '按 S' in rows[325][-2] and '缓坡' in rows[504][-2] and
            'W 回山门' in rows[516][-2] and '下一道是第二渠' in rows[543][-2] and
            'W 回第二渠' in rows[-1][-2], 'ramp or exit')
    for t in approach:
        goal, tip = rows[t][-2:]
        match = re.search(r'回第三渠 ([\d.]+) 米', goal)
        require('去水镜台' in goal and '回第三渠' in goal and
                ((match and abs(float(match[1])*100-x[t]-24900.) < 5.1 and '缓坡' in tip)
                 if current else (not match and not tip)), 'missing distance or stale tip')
    for t, key in ((340, 'S'), (382, 'D'), (415, 'W')):
        require(key+' 回第三渠' in rows[t][-2], 'direction')
    if rendered:
        frames = {int(f.stem.split('_')[-1]): f for f in (base/name).rglob('Canal_*.png')}
        require(set(frames) == {12, 207, 325, 340, 382, 415, 475, 490, 517, 603}, 'missing views')
        require(all(view(f).std() > 10 for f in frames.values()), 'blank canal')
    print(name, len(approach), 'frames', rows[340][-2:], rows[415][-2:], rows[-1][-2:])
    return trail


def compare(base, pair):
    trails = [walk(base, name)[0][:, 1:] for name in pair]
    require(np.allclose(*trails, atol=.1, rtol=0), 'camera or player moved')
    frames = [35, *range(84, 103), 130, 175, 210, 290, 314, 330, *range(342, 363), 383, 460, 515, 615]
    sets = [snapshots(base, name, frames) for name in pair]
    for label, (y0, y1, x0, x1) in [('lip', (450, 494, 608, 1216)), ('far', (181, 199, 277, 922)),
                                    ('water', (280, 385, 565, 914))]:
        def crop(images):
            return np.stack([view(images[i])[y0:y1, x0:x1].mean(axis=2) for i in range(342, 363)])
        a, b = map(crop, sets)
        def metrics(seq):
            return np.round([seq.mean(), seq.std(), abs(np.diff(seq, axis=0)).mean()], 3)
        changed = (abs(a-b)>8).mean()
        print(pair[1], label, metrics(a), metrics(b), f'changed={changed:.3%}')
        require(changed < .02 if label == 'water' else changed > .03, 'unexpected material coverage')
        require(abs(np.diff(b, axis=0)).mean() < 1.35*abs(np.diff(a, axis=0)).mean()+.25,
                'check moving edge')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('mode', choices=('keys', 'views', 'timing', 'archive', 'canal'))
    args = parser.parse_args()
    if args.mode == 'views':
        for pair in (('before', 'after'), ('southbase', 'south')):
            compare(args.base, pair)
    elif args.mode == 'timing':
        timing(args.base, walk, 700, (('fork', 40, 164), ('bank', 305, 362),
                                     ('turn', 362, 417), ('walk', 35, 605)))
    elif args.mode in ('archive', 'canal'):
        trails = [canal(args.base, name, args.mode == 'canal') for name in ('prior', 'current')]
        require(np.allclose(*trails, atol=.1, rtol=0), 'changed route')
    else:
        for name in ('after', 'south'):
            walk(args.base, name)
    print('PASS', args.mode)

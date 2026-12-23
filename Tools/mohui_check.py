"""Check ink movement, same-bank returns and the retry across the third canal."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import inspect_mohui, require
from chiwen_check import view
from shixia_check import canal_data
from yuyin_check import read_capture_file


def third_channel(base, name, *, current, count):
    data, rows, log = canal_data(base, name, active=True, count=count)
    require('-JinCiMohuiCanal' in log, 'wrong archive branch')
    inspect_mohui(name, log, active=current)
    inspect_mohui(name, (base/f'{name}-Write.log').read_text(errors='replace'), active=current)
    i, x, y, z, yaw = data[:790].T
    goals = [r[-2] for r in rows[:790]]
    require(np.array_equal(i, np.arange(790)) and abs(x[0]+20370.) < .2 and
            np.all(abs(y[80:]-44.) < 1.) and x[:620].min() > -24900. and
            np.all(np.diff(x[540:551]) > 8.) and abs(x[605]+24590.) < 3. and
            3650 < z[517] < 3660 and z[556] > 3690 and 3650 < z[676] < 3660 and
            z[-1] > 3690 and x[-1] < -25600., 'wrong movement or banks')
    require('W 回山门' in goals[517] and 'W 回山门' in goals[676] and
            not any('第二渠' in goal for goal in goals[:682]) and
            'W 回第三渠' in goals[624] and '下一道是第二渠' in goals[704] and
            'W 回第二渠' in goals[-1], 'false crossing or handoff')
    for t, key in ((540,'W'), (556,'W'), (583,'D'), (603,'W')):
        require('退回原岸' in goals[t] and
                (f'按 {key} 再过第三渠' in goals[t] if current else '过渠后返回山门' in goals[t]),
                f'{name} wrong return key at {t}')
    print(name, goals[556], goals[583], goals[603], goals[704])
    return data, rows, log


def route(base, name):
    current = name in ('current', 'New02', 'New03')
    data, _, log = third_channel(base, name, current=current, count=790)
    return data, log


def timing(base, name, log, *, count=790, sections=None):
    require('-csvGpuStats' in log and 'Tracing Screenshot' not in log, 'invalid timing')
    paths = list((base/name/'Saved/Profiling/CSV').glob('Profile*.csv'))
    require(len(paths) == 1 and paths[0].name in log, 'unexpected capture')
    columns, rows = read_capture_file(paths[0], 421+count+49)
    # A delayed log flush can stamp several entries with the same prefix.
    # Prefer the game-thread counter recorded alongside the pose itself.
    if 'game_frame=' in log or '-JinCiTaimuStudy' in log:
        stamps = re.findall(r'JC_SHIXIA_WALK i=(\d+) [^\r\n]* game_frame=(\d+)', log)
        require([(int(i),int(n)) for i,n in stamps] == [(i,i+421) for i in range(count)],
                'game frame mismatch')
    else:
        ticks = re.findall(r'\[\s*(\d+)\]LogTemp: Display: JC_SHIXIA_WALK i=(\d+) ', log)
        require(len(ticks) == count and all((int(i)+421)%1000 == int(n) for n,i in ticks), 'tick mismatch')
    keys = ['FrameTime', 'GPUTime', 'GPU/Basepass', 'View/PosX', 'View/PosY', 'View/PosZ']
    values = np.array([[float(r[columns.index(k)]) for k in keys] for r in rows[421:421+count]])
    require(np.isfinite(values).all() and values[:, :2].min() > 0, 'incomplete profile')
    for label, first, end in sections or [('walk', 10, 778), ('retreat', 490, 556), ('retry', 620, 705)]:
        print(name, label, 'frame, gpu, base median and p95',
              np.percentile(values[first:end, :3], [50, 95], axis=0).T.round(2).tolist())
    return values[:, 3:]


def inspect_views(base):
    expected = {340, 415, 490, 510, 517, 540, 556, 583, 603, *range(622, 637),
                653, *range(666, 708, 3), 724, 775}
    results = []
    for name in ('prior', 'current'):
        folder = base/name/'Saved/Screenshots/MacEditor'
        files = {int(p.stem.split('_')[1]): p for p in folder.glob('Canal_*.png')}
        require(set(files) == expected and not list(folder.glob('ScreenShot*.png')), 'unexpected shots')
        before, after = [view(folder/f'Manual_{i}.png') for i in (7, 8)]
        diff = abs(before[128:620]-after[128:620]).mean()
        require(before.std() > 12 and after.std() > 12 and diff < 18., 'manual save changed view mode')
        water, paving = [], []
        for i in sorted(files):
            rgb = view(files[i])
            require(rgb.std() > 12, f'empty scene at {i}')
            if 622 <= i <= 636:
                water.append(rgb[349:418, 175:882].mean(axis=2))
                paving.append(rgb[175:290, 410:810].mean(axis=2))
        seq = np.stack(water)
        contrast = [np.diff(np.percentile(seq[:, 20:55, j:j+104], [5, 80]))[0] for j in range(0, 700, 118)]
        step = np.abs(np.diff(seq, axis=0)).mean()
        dark = np.percentile(seq, 5)
        require(min(contrast) > 6. and .03 < step < 2., 'ink lost or unstable')
        print(name, len(files), 'manual change', round(diff, 2), 'ink p05', round(dark, 2),
              'visible contrasts', np.round(contrast, 2).tolist(), 'step', round(step, 3))
        results.append((dark, np.stack(paving)))
    (old, path), (new, control) = results
    require(new > old+5 and abs(path-control).mean() < 2., 'dark levels or control changed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('mode', choices=('archive', 'canal', 'timing'))
    args = parser.parse_args()
    timed = args.mode == 'timing'
    ref = None
    for name in (('Base01', 'New02', 'New03', 'Base04') if timed else ('prior', 'current')):
        data, log = route(args.base, name)
        if timed:
            data = np.hstack((data, timing(args.base, name, log)))
        if ref is not None:
            require(np.allclose(data, ref, atol=.25, rtol=0), 'comparison moved')
        ref = data
    if args.mode == 'canal':
        inspect_views(args.base)
    print('PASS', args.mode)

"""Review the third-channel planting beds and a retry at channel two."""
import argparse
from pathlib import Path

import numpy as np

from check_playtest import inspect_qupan, require
from chiwen_check import view
from mohui_check import third_channel, timing

COUNT = 1340
SECTIONS = [('walk', 10, 1328), ('stage', 10, 360), ('banks', 780, 1069), ('cross', 1070, 1328)]


def route(base, name, *, inherited=False):
    current = inherited or name in ('current', 'south', 'New02', 'New03')
    south = name.startswith('south')
    data, rows, log = third_channel(base, name, current=True, count=COUNT)
    write = (base/f'{name}-Write.log').read_text(errors='replace')
    for text in (write, log):
        require('-JinCiQupanCanal' in text and ('-JinCiOldQupan' in text) != current and
                ('-JinCiQupanSouth' in text) == south, 'study settings')
        faces = 2205438 + inspect_qupan(name, text, active=current)
        require(text.count(f'JC_GARDEN_ZONE zone=walk batches=40 triangles={faces} ready=1') == 1,
                'changed batches or faces')
    i, x, y, z, yaw = data.T
    goals = [r[-2] for r in rows]
    sign = -1 if south else 1
    require(np.array_equal(i, np.arange(COUNT)) and np.all(abs(x[780:1070]+25742.27)<.25) and
            np.all(np.diff(y[840:899])*sign>9.) and np.all(np.diff(y[978:1029])*sign< -9.) and
            abs(y[920]-43.93-sign*832.66)<.25 and abs(yaw[920]-(180.-125.*sign))<.2 and
            np.all(abs(y[1059:]-43.93)<.25) and np.all(abs(z[780:1069]-3692.)<1.) and
            abs(x[1144]+26355.)<1. and x[:1261].min()>-26400. and x[-1]<-26850. and
            z[1144]<3660. and z[1172]>3690. and z[1261]<3660. and z[-1]>3690., 'detour or ford')
    require('W 回山门' in goals[1144] and 'W 回山门' in goals[1261] and
            not any('第一渠' in g for g in goals[:1262]) and '下一道是第一渠' in goals[1308],
            'false crossing or first-channel handoff')
    for t, key in ((1172, 'W'), (1195, 'D'), (1225, 'W')):
        require('退回原岸' in goals[t] and
                (f'按 {key} 再过第二渠' in goals[t] if current else '过渠后返回山门' in goals[t]),
                f'wrong retry {t}')
    if current:
        for t in range(780, 1130):
            if abs(y[t]) > 510:
                require('回石道' in goals[t] and '回第二渠' in goals[t], f'no way back at {t}')
            else:
                require('去第三渠' in goals[t] and '回第二渠' in goals[t] and
                        f'{(x[t]+26400.)*.01:.1f} 米' in goals[t], f'wrong distance at {t}')
        require(('S 回石道  ·  A 回第二渠' if south else 'S 回石道  ·  D 回第二渠') in goals[894] and
                ('S+D 回石道  ·  S+A 回第二渠' if south else 'S+A 回石道  ·  S+D 回第二渠') in goals[920],
                'side or diagonal direction')
    else:
        require(not any('回石道' in g or '米' in g for g in goals[780:1130]), 'unexpected new guidance')
    print(name, goals[894], goals[920], goals[1104], goals[1195], goals[1308])
    return data, log


def foliage_pixels(image):
    # Cool paving in shade also has G>R. Exclude blue-grey surfaces by
    # requiring green to exceed both other channels.
    r, g, b = image[150:410].transpose(2, 0, 1)
    return np.count_nonzero((g-r > 9) & (g-b > 8))


def inspect_views(base, old, new):
    expected = {490, 556, 583, 675, 705, 775, 811, 835, 866, 894, *range(908, 935, 2), 958,
                993, 1059, 1104, 1144, 1172, 1195, 1225, 1261, 1308, 1339}
    shots = []
    for n in (old, new):
        folder = base/n/'Saved/Screenshots/MacEditor'
        files = {int(p.stem.split('_')[1]): p for p in folder.glob('Canal_*.png')}
        require(set(files) == expected and len(list(folder.glob('*.png'))) == len(expected),
                f'{n} missing or extra shots')
        shots.append(files)
    near, control, greens, dark = [], [], [], []
    for t in sorted(expected):
        a, b = [view(f[t]) for f in shots]
        require(a.std()>12 and b.std()>12, 'blank screenshot')
        delta = abs(a-b).mean(axis=2)
        if t == 583:
            far = np.count_nonzero(delta[315:420, 410:1030]>14)
            require(far > 2500, 'no change across channel')
        if 920 <= t <= 932:
            near.append(np.count_nonzero(delta[150:410]>14))
            control.append(delta[440:650, 370:655].mean())
            greens.append([foliage_pixels(im) for im in (a,b)])
            dark.append([np.count_nonzero(im[150:410].mean(axis=2)<24) for im in (a,b)])
    green = np.mean(greens, axis=0)
    require(min(near)>6000 and max(control)<1.5 and green[1]>green[0]+350,
            f'{new} plants missing or foreground changed')
    print(new, len(expected), 'far pixels', far, 'near pixels', round(np.mean(near)),
          'green pixels', green.round().tolist(), 'dark pixels', np.mean(dark, axis=0).round().tolist(),
          'player delta', round(max(control), 3))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('mode', choices=('archive', 'canal', 'timing'))
    args = parser.parse_args()
    runs = [('prior', 'current')]
    if args.mode == 'canal':
        runs.append(('southbase', 'south'))
    if args.mode == 'timing':
        runs = [('Base01', 'New02', 'New03', 'Base04')]
    for group in runs:
        ref = None
        for name in group:
            data, log = route(args.base, name)
            if args.mode == 'timing':
                pos = timing(args.base, name, log, count=COUNT, sections=SECTIONS)
                data = np.hstack((data, pos))
            if ref is not None:
                require(np.allclose(data, ref, atol=.25, rtol=0), 'comparison moved')
            ref = data
        if args.mode == 'canal':
            inspect_views(args.base, *group)
    print('PASS', args.mode)

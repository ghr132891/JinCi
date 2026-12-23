"""Verify two courtyard LOD chains, manual return from the stage, and hold-to-face."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import inspect_mohui, inspect_qupan, inspect_taimu, require
from chiwen_check import view
from mohui_check import timing
from qupan_check import COUNT, route
from shixia_check import canal_records


def verify_meshes(base, name, active):
    for phase in ('Write', 'Resume'):
        text = (base/f'{name}-{phase}.log').read_text(errors='replace')
        require('-JinCiTaimuStudy' in text and ('-JinCiTaimuTurn' in text) == (name=='turn'),
                'incorrect branch')
        inspect_taimu(name, text, active=active)
        inspect_qupan(name, text, active=True)
        inspect_mohui(name, text)


def turn(base):
    verify_meshes(base, 'turn', True)
    log = canal_records(base, 'turn', active=True,
                        finish='JC_TAIMU_END life=100 lessons=3 pages=2 locked=-1 failed=0')
    rows = re.findall(r'JC_TAIMU_TURN i=(\d+) x=(-?[\d.]+) y=(-?[\d.]+) z=(-?[\d.]+) yaw=(-?[\d.]+) '
                      r'pitch=(-?[\d.]+) goal=\[([^\]]+)\] tip=\[([^\]]*)\]', log)
    require(len(rows)==620, 'turn sequence length')
    data = np.array([r[:6] for r in rows], float)
    i, x, y, z, yaw, pitch = data.T
    goals, tips = [r[-2] for r in rows], [r[-1] for r in rows]
    angle = np.rad2deg(np.unwrap(np.deg2rad(yaw)))
    require(np.isfinite(data).all() and np.array_equal(i, np.arange(620)) and
            np.ptp(x[:95])<.5 and np.max(abs(y))<.5 and np.ptp(pitch[:95])<.1 and
            abs(angle[2])<.5 and 32<angle[21]<49 and np.ptp(angle[17:29])<.1 and
            np.all(abs(angle[84:]-180.)<.1) and
            np.all((np.diff(angle)>=-.01) & (np.diff(angle)<4.1)), 'turn, pitch or release')
    require('按住 Q' in tips[2] and '按住 Q' in tips[21] and '按住 Q' not in tips[84] and
            '按 S' in goals[2] and '按 W' in goals[84] and 'W 回第三渠' in goals[470] and
            np.all(np.diff(x[140:510])<-9.) and z.min()<3660 and x[-1]<-25100 and
            z[-1]>3690 and '第二渠' in goals[-1], 'turn or landing feedback')
    require(all('正在转向第三渠' in goals[j] for j in (8,12,34,47,57)) and
            all('正在转向' not in goals[j] for j in (2,21,84)) and
            '按 S+D' in goals[21] and '对准后按 W' in tips[47], 'turn direction competed with movement cue')
    print('Q hold, release, finish, pitch, bank', angle[21], angle[84], pitch[84], x[-1], goals[-1])


def compare(base):
    folders = {n:base/n/'Saved/Screenshots/MacEditor' for n in ('prior','current','turn')}
    walk = [10,60,120,180,230,280,340,366,380,398,420,583,924,1308]
    expected = [f'Canal_{i:03d}.png' for i in walk]+[f'Yard_{i}.png' for i in range(4)]
    for name in ('prior','current'):
        require(sorted(p.name for p in folders[name].glob('*.png')) == sorted(expected),
                f'{name} missing or extra screenshot')
    for f in expected:
        a, b = [view(folders[n]/f) for n in ('prior','current')]
        delta = abs(a[128:675]-b[128:675]).mean(axis=2)
        changed = (delta>12).mean()*100
        require(a.std()>12 and b.std()>12 and delta.mean()<3. and changed<4., f'view drift {f}')
        print(f, 'mean change', round(delta.mean(),3), 'over 12 percent', round(changed,3))
    shots = [2,21,47,84,230,470,556,612]
    require(len(list(folders['turn'].glob('*.png')))==len(shots) and
            all(view(folders['turn']/f'Turn_{i}.png').std()>12 for i in shots), 'turn shots')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('mode', choices=('archive', 'canal', 'timing'))
    args = parser.parse_args()
    ref = None
    timed = args.mode == 'timing'
    for name in (('Base01','New02','New03','Base04') if timed else ('prior','current')):
        active = name in ('New02','New03','current')
        verify_meshes(args.base, name, active)
        data, log = route(args.base, name, inherited=True)
        if timed:
            pos = timing(args.base, name, log, count=COUNT,
                         sections=[('walk',10,1328),('stage',10,360),('west',420,760)])
            data = np.hstack((data,pos))
        if ref is not None:
            require(np.allclose(data,ref,atol=.25,rtol=0), 'position changed')
        ref = data
    if not timed:
        turn(args.base)
    if args.mode == 'canal':
        compare(args.base)
    print('PASS',args.mode)

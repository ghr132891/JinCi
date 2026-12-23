"""Compare the east-pool crowns in motion and the paper practice restart."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import inspect_baiyi, inspect_chiwen, require
from chiwen_check import view, walk_data
from jinglang_check import read_walk, timing
from shilu_check import rig, snapshots


def check(name, log, *, lesson=False):
    current = rig(name, log, lesson=lesson, stone=True)
    require('-JinCiBaiyiStudy' in log, 'unexpected study')
    inspect_baiyi(name, log, active=current)
    return current


def walk(base, name):
    data, log, rows = walk_data(base, name, circle=True, active=True, west=False,
                                south=name.startswith('south'), grouped=True, bank_pitch=15.)
    check(name, log)
    require(all('回中轴' in r[-2] for r in rows[283:445]) and
            all('按 W ' in r[-2] and '水镜台' in r[-2] for r in rows[445:540]), 'lost route')
    return data, log


def retry(base, name, shots):
    log = (base/(name+'.log')).read_text(errors='replace')
    current = check(name, log, lesson=True)
    inspect_chiwen(name, log, grouped=True)
    rows = read_walk(log)
    require(len(rows) == 1740 and 'JC_JINGLANG_END frames=1740 pages=2' in log and
            re.findall(r'JC_RUBBING [^\r\n]+', log) == ['JC_RUBBING id=1 count=1 new=1',
                                                       'JC_RUBBING id=1 count=1 new=0'] and
            re.findall(r'JC_LESSON learned=(\d+) life=100', log) == ['1', '3', '7', '15'],
            'missing lesson or rubbing')
    trail = np.array([r[1:-2] for r in rows], float)
    i, x, y, z, yaw, pitch, near, rub, pages, clues = trail.T
    require(np.isfinite(trail).all() and np.array_equal(i, np.arange(len(rows))) and
            not clues.any() and np.all(abs(z-3692.15)<5.) and not pages[:961].any() and
            np.all(pages[961:]==2) and abs(x[1141]+20420.37)<.2 and abs(x[1190]+20126.91)<.2
            and 250<y[1449]<355 and abs(y[-1])<100 and x[-1]<-23600., 'route or progression')
    states = re.findall(r'JC_BAIYI_RETRY i=(\d+) rest=(\d) life=100 lessons=(\d+) locked=(-?\d+) '
                        r'warning=([\d.]+) tip=\[([^\]]+)\]', log)
    require([int(s[0]) for s in states] == list(range(1260, 1450)), 'incomplete retry or damage')
    def at(t):
        return states[t-1260][1:]
    require(float(at(1265)[3]) < .05 and float(at(1267)[3]) > 1.9 and
            at(1326)[:4] == ('0', '3', '23', '2.000') and
            at(1388)[1:4] == ('7', '23', '0.000') and '闪避' in at(1388)[4] and
            at(1449)[:4] == ('1', '15', '-1', '0.000') and
            '回中轴' in rows[1449][-2] and 'S 回第三渠' in rows[-1][-2], 'miss, echo or dodge')
    for t in range(1276, 1325):
        rest, learned, locked, wave, tip = at(t)
        require(learned == '3' and locked == '-1' and '第三渠' in rows[t][-2] and
                (rest == '1' and float(wave) == 0 and '按 F 继续' in tip if current else
                 rest == '0' and float(wave) > 0 and '右键' in tip), 'release, eligibility or handoff')
    if shots:
        images = snapshots(base, name, [*range(1260, 1451, 4), 1141, 1201, 1267, 1326, 1382, 1449, 1500, 1730])
        cyan = {}
        for t in (1267, 1276, 1300, 1326, 1382, 1388, 1449):
            frame = view(images[t])
            require(frame.std() > 10., 'blank capture')
            # The contracting cyan ring sits below the HUD. Leave room
            # for the reflected sky and turquoise trim on the puppet.
            r, g, b = frame[444:666, 10:1100].transpose(2, 0, 1)
            cyan[t] = np.count_nonzero((g-r > 45) & (b-r > 38) & (g > 200))
        require(min(cyan[1267], cyan[1326]) > 2000 and cyan[1382] > 500 and
                max(cyan[1388], cyan[1449]) < 400 and
                all(cyan[t] < 400 if current else cyan[t] > 2000 for t in (1276, 1300)),
                'missing or lingering echo wave')
        print(name, 'wave', cyan)
    print(name, at(1267), at(1300), at(1326), at(1449))
    return trail


def compare(base, pair):
    data = [walk(base, name)[0][:, 1:] for name in pair]
    require(np.allclose(*data, atol=.1, rtol=0), 'actor or camera moved')
    frames = [35, *range(84, 103), 130, 175, 210, 290, 314, 330, *range(342, 363), 383, 460, 515, 615]
    old, new = [snapshots(base, name, frames) for name in pair]
    south = pair[1] == 'south'
    for label, times, box in [('left', range(84, 103), (130, 270, 115, 345)),
                              ('right', range(84, 103), (106, 282, 940, 1160)),
                              ('bank', range(342, 363), (182, 478, 540, 840) if south else
                               (28, 423, 328, 640))]:
        y0, y1, x0, x1 = box
        def sample(images):
            return np.array([view(images[i])[y0:y1, x0:x1].mean(axis=2) for i in times])
        a, b = sample(old), sample(new)
        def summary(seq):
            return np.round([seq.mean(), seq.std(), abs(np.diff(seq, axis=0)).mean()], 3)
        change = (abs(a-b) > 8).mean()
        print(pair[1], label, summary(a), summary(b), f'changed={change:.3%}')
        require(change > .02 and b.std() > 18 and .7 < b.mean()/a.mean() < 1.12,
                'missing or clipped foliage')
        require(abs(np.diff(b, axis=0)).mean() < abs(np.diff(a, axis=0)).mean()*1.25+.25,
                'check crown motion')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('mode', choices=('keys', 'views', 'timing', 'rubbing'))
    args = parser.parse_args()
    if args.mode == 'views':
        for pair in (('before', 'after'), ('southbase', 'south')):
            compare(args.base, pair)
    elif args.mode == 'timing':
        timing(args.base, walk, 700, (('fork', 40, 164), ('bank', 305, 362),
                                     ('turn', 362, 417), ('walk', 35, 605)))
    else:
        if args.mode == 'keys':
            for name in ('after', 'south'):
                walk(args.base, name)
        trails = [retry(args.base, n, args.mode == 'rubbing') for n in ('printbase', 'print')]
        require(np.allclose(*trails, atol=.1, rtol=0), 'changed route')
    print('PASS', args.mode)

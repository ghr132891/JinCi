"""Compare dry and damp paving, then test the lock, seal, echo and dodge."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import inspect_chiwen, inspect_qupan, inspect_shilu, inspect_tinglu, require
from chiwen_check import view, walk_data
from jinglang_check import read_walk, timing
from lianqu_check import validate


def rig(name, log, lesson=False, *, stone=None):
    current = name != 'before' and not name.endswith('base') and not name.startswith('Base')
    validate(name, log, True, lesson=lesson)
    inspect_shilu(name, log, active=current if stone is None else stone)
    require('-JinCiShiluStudy' in log and inspect_tinglu(name, log) == 46674 and
            log.count(f'JC_GARDEN_ZONE zone=walk batches=40 triangles={2205438+inspect_qupan(name, log)} ready=1') == 1 and
            log.count('JC_QINGJIE strips=10 slabs=1834 triangles=73360') == 1,
            'wrong branch, plants or seven-lane road')
    return current


def walk(base, name):
    data, log, rows = walk_data(base, name, circle=True, active=True, west=False,
                                south=name.startswith('south'), grouped=True)
    rig(name, log)
    require(all('回中轴' in r[-2] for r in rows[283:445]) and
            all('按 W ' in r[-2] and '水镜台' in r[-2] for r in rows[445:540]), 'lost return')
    return data, log


def snapshots(base, name, expected):
    folder = base/name/'Saved/Chiwen'
    images = {int(f.stem.split('_')[1]): f for f in folder.glob('Walk_*.png')}
    require(images.keys() == set(expected), f'{name} missing or unexpected frames')
    return images


def inspect_pair(base, pair):
    data = [walk(base, name)[0][:, 1:] for name in pair]
    require(np.allclose(*data, atol=.1, rtol=0), 'actor or camera moved')
    frames = [35, 65, *range(84, 103), 130, 163, 175, 210, 260, 290, 330, 350, 365, 383, 460, 515, 615]
    out = []
    for name in pair:
        images = snapshots(base, name, frames)
        def gray(i, y0, y1, x0, x1):
            return view(images[i])[y0:y1, x0:x1].mean(axis=2)
        fork = np.array([gray(i, 394, 478, 1130, 1270) for i in range(84, 103)])
        lamp = gray(175, 416, 510, 910, 1090)
        pond = gray(350, 242, 410, 350, 990)
        near = gray(350, 510, 665, 600, 1155)
        values = np.array([fork.mean(), np.percentile(fork, 95), abs(np.diff(fork, axis=0)).mean(),
                           np.percentile(lamp, 95), (lamp > 220).mean()*100, pond.mean(),
                           abs(np.diff(near, axis=1)).mean()])
        print(name, 'fork mean/p95/delta, lamp p95/>220%, pond mean, near gradient', values.round(3))
        out.append((values, pond))
    old, new = (r[0] for r in out)
    require(2 < old[0]-new[0] < 14 and new[2] < old[2]+.5 and new[3] < old[3]-5
            and new[4] < old[4]/2 and abs(out[0][1]-out[1][1]).mean() < 1.5
            and new[6] > .95*old[6], 'glare, shimmer, changed water or blurred foreground')


def lesson(base, name, shots):
    log = (base/(name+'.log')).read_text(errors='replace')
    current = rig(name, log, True)
    inspect_chiwen(name, log, grouped=True)
    rows = read_walk(log)
    require(len(rows) == 1620 and 'JC_JINGLANG_END frames=1620 pages=2' in log and
            re.findall(r'JC_RUBBING [^\r\n]+', log) == ['JC_RUBBING id=1 count=1 new=1',
                                                       'JC_RUBBING id=1 count=1 new=0'] and
            re.findall(r'JC_LESSON learned=(\d+) life=100', log) == ['1', '3', '7', '15'],
            'missing input, lesson, health or duplicate print')
    trail = np.array([r[1:-2] for r in rows], float)
    i, x, y, z, yaw, pitch, near, rub, pages, clues = trail.T
    require(np.isfinite(trail).all() and np.array_equal(i, np.arange(len(rows))) and
            not clues.any() and np.all(abs(z-3692.15)<5) and not pages[:961].any() and
            np.all(pages[961:] == 2) and abs(x[1141]+20420.37)<.2 and abs(x[1190]+20126.91)<.2
            and 250 < y[1329] < 355 and abs(y[-1]) < 100 and x[-1] < -23600., 'route or collection')
    inputs = re.findall(r'JC_SHILU_SEAL i=(\d+) locked=(-?\d+) gap=(-?\d+) lessons=(\d+) motion=(\d+) '
                        r'aim=(-?\d+) breath=([\d.]+) warning=([\d.]+) tip=\[([^\]]*)\]', log)
    require([int(r[0]) for r in inputs] == list(range(1120, 1330)), 'incomplete paper data')
    def sample(t):
        return inputs[t-1120][1:]
    rejected, hit, pulse, end = map(sample, (1141, 1202, 1208, 1329))
    require(hit[:1] == ('23',) and hit[3:5] == ('3', '23') and pulse[2] == '3' and
            float(pulse[6]) > 1.8 and '回响' in pulse[-1] and '闪避' in sample(1270)[-1]
            and end[0] == '-1' and end[2] == '15' and float(end[6]) == 0, 'lesson state')
    goals = [r[-2] for r in rows]
    if current:
        require('按 W 靠近纸偶' in goals[1141] and 'F 解除锁定' in rows[1141][-1] and
                sample(1153)[0] == '-1' and '第三渠' in goals[1153] and '按 S' in goals[1153] and
                sample(1157)[0] == '23' and '按 W 靠近纸偶' in goals[1157] and
                all('试印练习' in g for g in goals[1190:1290]), 'opposing objectives or lost unlock')
        require(rejected[:6] == ('23', '17', '1', '0', '-1', '100.00') and
                '1.7 米' in rejected[-1] and sample(1190)[1] == '0' and '范围内' in sample(1190)[-1]
                and '施印中' in hit[-1] and '第三渠' in end[-1] and '回中轴' in goals[1329] and
                all('第三渠' in g and '按 S' in g for g in goals[1380:1550]) and 'S 回第三渠' in goals[-1],
                'lost breath, direction or seal prompt')
    else:
        require(rejected[3:6] == ('3', '-1', '88.00') and '献殿' in end[-1], 'incorrect baseline')
    if shots:
        images = snapshots(base, name, [*range(1122, 1330, 3), 1141, 1153, 1157, 1201, 1262, 1380, 1480, 1610])
        for t in (1141, 1191, 1201, 1262, 1290, 1329, 1380, 1610):
            require(view(images[t]).std() > 10, 'blank playback')
    print(name, rejected, hit, end, goals[-1])
    return trail


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('mode', choices=('keys', 'views', 'timing', 'rubbing'))
    args = parser.parse_args()
    if args.mode == 'views':
        for pair in (('before', 'after'), ('southbase', 'south')):
            inspect_pair(args.base, pair)
    elif args.mode == 'timing':
        timing(args.base, walk, 700, (('fork', 40, 164), ('bank', 305, 362),
                                     ('turn', 362, 417), ('walk', 35, 605)))
    else:
        if args.mode == 'keys':
            for name in ('after', 'south'):
                walk(args.base, name)
        trails = [lesson(args.base, n, args.mode == 'rubbing') for n in ('printbase', 'print')]
        require(np.allclose(*trails, atol=.1, rtol=0), 'changed route')
    print('PASS', args.mode)

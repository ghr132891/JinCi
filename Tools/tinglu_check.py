"""East bank planting, optional lock-on and the third channel."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import inspect_tinglu, require
from chiwen_check import view, walk_data
from jinglang_check import read_walk, timing
from lianqu_check import rubbing, validate
from xiyin_check import frames


def bank(name, log):
    new = name != 'before' and not name.startswith('Base') and not name.endswith('base')
    extra = inspect_tinglu(name, log)
    require('-JinCiTingluStudy' in log and ('-JinCiOldTinglu' in log) != new and
            extra == (46674 if new else 0) and
            log.count(f'JC_GARDEN_ZONE zone=walk batches=40 triangles={2158764+extra} ready=1') == 1,
            'wrong build, triangles or batches')
    return new


def walk(base, name):
    data, log, rows = walk_data(base, name, circle=True, active=True, west=False,
                                south=name.startswith('south'), grouped=True)
    validate(name, log, True)
    bank(name, log)
    goals = [r[-2] for r in rows]
    require(all('回中轴' in g for g in goals[283:445]) and
            all('按 W ' in g and '水镜台' in g for g in goals[445:540]), 'lost return route')
    return data, log


def compare(base, pair):
    poses = [walk(base, n)[0][:, 1:] for n in pair]
    require(np.allclose(*poses, atol=.1, rtol=0), 'different poses')
    sets = [frames(base/n/'Saved/Chiwen', 'Walk', 640) for n in pair]
    for i in (100, 175, 210, 290, 330, 350, 362, 383, 420, 485, 555, 615):
        old, new = (view(s[i]) for s in sets)
        delta = abs(old-new).max(axis=2)
        print(pair[1], i, 'above 16, 48', int((delta>16).sum()), int((delta>48).sum()))
        if i == 350:
            require((delta[75:200] > 24).sum() > 1500 and (delta[430:] > 24).mean() < .01,
                    'missing plants or changes beyond bank')


def skip_print(base):
    _, log, rows = walk_data(base, 'skip', circle=True, active=True,
                             west=False, south=False, through=True, grouped=True)
    validate('skip', log, True)
    require(bank('skip', log) and '-JinCiShuguangReturn' in log and
            'D 靠近倒字' in rows[880][-2] and 'S 去第三渠' in rows[880][-2] and
            all('第三渠' in r[-2] and '按 S' in r[-2] and '第三渠' in r[-1] for r in rows[890:1080])
            and 'S 回第三渠' in rows[-1][-2], 'missing channel cue when skipping the page')
    print('skip', rows[880][-2], rows[890][-1], rows[-1][-2])


def practice(base, name):
    lock = name == 'lock'
    log = (base/(name+'.log')).read_text(errors='replace')
    new = bank(name, log)
    data = rubbing(base, name, lotus=True, lesson=lock)
    rows = read_walk(log)
    hints = {int(i): (int(a), int(k), int(n), tip)
             for i, a, k, n, tip in re.findall(
                 r'JC_TINGLU_PAPER i=(\d+) aim=(-?\d+) locked=(-?\d+) lessons=(\d+) tip=\[([^\]]*)\]', log)}
    require(('-JinCiTingluLock' in log) == lock and len(hints) == log.count('JC_TINGLU_PAPER ') and
            all(hints[i][0] == -1 for i in (900, 946, 1055)) and hints[1099][0] == 23,
            'wrong orientation or paper missing')
    if new:
        require(all(('按 F' in text) == (aim == 23 and k != 23) for aim, k, _, text in hints.values())
                and all('第三渠' in rows[i][-1] for i in range(1050, 1260)),
                'key shown when unavailable or channel cue missing')
    else:
        require('按 F' in hints[1055][-1] and '第三渠' not in rows[1055][-1], 'unexpected baseline')
    if lock:
        require(re.findall(r'JC_LESSON learned=(\d+) life=(\d+)', log) == [('1', '100')] and
                hints[1059][1:3] == (-1, 0) and hints[1101][1] == 23 and '施印' in hints[1101][-1] and
                hints[1104][1:3] == (23, 1) and
                '施印' in hints[1104][-1] and hints[1109][1:3] == (-1, 1) and '重新锁定' in hints[1109][-1],
                'rejected lock, successful lock or release')
    else:
        require(all(k == -1 and n == 0 for _, k, n, _ in hints.values()), 'unrequested lesson')
    print(name, hints[1055], hints[1104], hints[1109])
    return data


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('mode', choices=('keys', 'views', 'timing', 'rubbing'))
    args = parser.parse_args()
    if args.mode in ('keys', 'views'):
        for pair in (('before', 'after'), ('southbase', 'south')):
            if args.mode == 'views':
                compare(args.base, pair)
            else:
                poses = [walk(args.base, n)[0][:, 1:] for n in pair]
                require(np.allclose(*poses, atol=.1, rtol=0), 'unmatched poses')
    if args.mode in ('keys', 'rubbing'):
        route = practice(args.base, 'print')
        if args.mode == 'keys':
            skip_print(args.base)
            require(np.allclose(route, practice(args.base, 'printbase'), atol=.1, rtol=0), 'route changed')
        else:
            for n in ('print', 'lock'):
                frames(args.base/n/'Saved/Chiwen', 'Walk', 1330)
        practice(args.base, 'lock')
    if args.mode == 'timing':
        timing(args.base, walk, 700, (('fork', 40, 164), ('bank', 305, 362),
                                     ('turn', 362, 417), ('walk', 35, 605)))
    print('PASS', args.mode)

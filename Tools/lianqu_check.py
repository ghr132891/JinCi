"""Check flower transforms and reflections, rubbing, and a clean return."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import inspect_chiwen, inspect_shuguang, inspect_baiwan, require
from chiwen_check import view, walk_data
from jinglang_check import read_walk, timing
from xiyin_check import frames


def validate(name, log, enabled, *, lesson=False):
    require('-JinCiLianquStudy' in log and ('-JinCiOldLianqu' in log) != enabled and
            'LogExit: Exiting.' in log and 'JC_QUANTING_LILIES count=45 mesh=SM_QuantingLily collision=0' in log and
            not re.search(r'JC_FAIL|: Error:|Failed to compile Material|Fatal error:|Ensure condition failed|'
                          r'JC_SAVE |JC_LOAD |JC_LIANGQUAN_START ', log) and (lesson or 'JC_LESSON ' not in log),
            'version, shader, lesson or save')
    inspect_shuguang(name, log)
    require(inspect_baiwan(name, log) == 44148, 'missing outer banks')


def walk(base, name, junction=False):
    enabled = not name.endswith('base') and name != 'before' and not name.startswith('Base')
    west = not (junction or name.startswith('east'))
    south = name.endswith('south')
    data, log, rows = walk_data(base, name, circle=True, active=True, west=west, south=south, grouped=enabled)
    validate(name, log, enabled)
    target = '第三渠' if west else '水镜台'
    goals = [r[-2] for r in rows]
    yaw = np.rad2deg(np.unwrap(np.deg2rad(data[305:417, 5])))
    require(abs(abs(yaw[-1]-yaw[0])-360.) < .1 and all('回中轴' in g for g in goals[283:445])
            and all(target in g and '按 W ' in g for g in goals[445:540]) and
            ('W 回第三渠' if west else '水镜台') in goals[-1], 'return guidance changed')
    return data, log


def rubbing(base, name, *, lotus=None, lesson=False):
    enabled = name == 'print' if lotus is None else lotus
    log = (base/(name+'.log')).read_text(errors='replace')
    validate(name, log, enabled, lesson=lesson)
    inspect_chiwen(name, log, grouped=enabled)
    rows = read_walk(log)
    require(len(rows) == 1330 and '-JinCiLianquPrint' in log and
            'JC_JINGLANG_END frames=1330 pages=2' in log and
            re.findall(r'JC_RUBBING [^\r\n]+', log) == ['JC_RUBBING id=1 count=1 new=1',
                                                        'JC_RUBBING id=1 count=1 new=0'],
            'unexpected page, repetition or length')
    data = np.asarray([r[1:-2] for r in rows], float)
    i, x, y, z, yaw, pitch, near, rub, pages, clues = data.T
    require(np.isfinite(data).all() and np.array_equal(i, np.arange(len(rows))) and not clues.any() and
            np.all(abs(z-3692.15)<5.) and abs(x[0]+7300.) < .2 and np.all(abs(y[300:420]-533.45)<.2) and
            np.all(abs(yaw[416:])<.1) and np.all(abs(x[890:1060]+19346.91)<.2) and
            np.all(abs(y[945:1010]-493.45)<.2) and np.all((near[945:1010]==1) & (rub[945:1010]==1)) and
            not pages[:961].any() and np.all(pages[961:]==2) and
            np.all(abs(y[1050:])<.1) and abs(x[-1]+23740.37)<.2, 'route, cue or page state')
    goals, tips = [r[-2] for r in rows], [r[-1] for r in rows]
    require(all('按 E 拓印' in g for g in goals[945:961]) and
            all('按 A ' in g and '回中轴' in g for g in goals[965:1020]) and
            all('第三渠' in g and '按 S ' in g for g in goals[1050:1270]) and 'S 回第三渠' in goals[-1],
            'missing interaction or channel')
    if enabled:
        require(all('D 靠近倒字' in g and 'S 去第三渠' in g for g in goals[890:909]) and
                all('按 E' not in tips[n] for n in range(873, 1040) if near[n] != 1 or pages[n]) and
                all('Tab' in tips[n] for n in range(961, 1010)), 'premature interaction')
    else:
        require('按 E' in tips[900] and '按 E' in tips[961], 'unexpected baseline')
    print(name, goals[900], goals[946], tips[961], goals[-1])
    return data


def compare(base, names):
    data = [walk(base, name)[0][:, 1:] for name in names]
    require(np.allclose(*data, atol=.1, rtol=0), 'pose changed')
    shots = [frames(base/n/'Saved/Chiwen', 'Walk', 640) for n in names]
    for i in (85, 170, 210, 290, 330, 350, 365, 383, 420, 485, 555, 615):
        a, b = (view(s[i]) for s in shots)
        err = abs(a-b).max(axis=2)
        print(names[1], i, 'pixels above 16 / 48', int((err>16).sum()), int((err>48).sum()))
        if i == 350:
            require((err[190:460]>24).sum() > 400 and (err[500:680]>24).mean() < .01,
                    'missing visible change or movement outside pond')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('mode', choices=('keys', 'views', 'timing', 'junction', 'rubbing'))
    args = parser.parse_args()
    if args.mode in ('timing', 'junction'):
        junction = args.mode == 'junction'
        timing(args.base, lambda p, n: walk(p, n, junction), 700,
               (('fork', 40, 164), ('bank', 305, 362), ('turn', 362, 417), ('walk', 35, 605)))
    elif args.mode == 'keys':
        require(np.allclose(rubbing(args.base, 'printbase'), rubbing(args.base, 'print'), atol=.1, rtol=0),
                'motion or interaction changed')
        for variant in ('east', 'eastsouth', 'after', 'south'):
            walk(args.base, variant)
    elif args.mode == 'rubbing':
        rubbing(args.base, 'print')
        frames(args.base/'print/Saved/Chiwen', 'Walk', 1330)
    else:
        compare(args.base, ('before', 'after'))
        compare(args.base, ('eastbase', 'east'))
    print('PASS', args.mode)

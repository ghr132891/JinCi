"""Compare the south courtyard table, approach keys and both water levels."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import inspect_quanan, require
from xiyin_check import frames
from yuyin_check import read_capture


def replay(base, name, *, tongxiu=False):
    log = (base / (name+'.log')).read_text(errors='replace')
    active = tongxiu or name not in ('before', 'Base01', 'Base04')
    mirror = name == 'mirror'
    hold = name != 'tap'
    turn = name == 'turn'
    require('LogExit: Exiting.' in log and 'JC_LIANGQUAN_PROOF old=0 clue=1' in log and
            '-JinCiQuananStudy' in log and ('-JinCiQuananMirror' in log) == mirror and
            ('-JinCiQuananTurn' in log) == turn and
            ('-JinCiGuanquanStudy' in log) == hold and ('-JinCiOldQuanan' in log) != active and
            not re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|'
                          r'JC_SAVE |JC_LOAD |JC_LIUZHAN_STEP ', log), 'wrong version or campaign state')
    inspect_quanan(name, log, active)
    require(re.findall(r'JC_LIANGQUAN_START large=(\d)', log) == ['5', '2'] and
            re.findall(r'JC_LIANGQUAN_STOP large=(\d) small=(\d)', log) == [('2', '3'), ('0', '2')],
            'unintended repetition or wrong stop')
    rows = re.findall(r'\[\s*(\d+)\]LogTemp: Display: JC_QUANAN_RUN i=(\d+) x=([-.\d]+) y=([-.\d]+) '
                      r'z=([-.\d]+) yaw=([-.\d]+) near=(\d) big=([-.\d]+) small=([-.\d]+) '
                      r'goal=\[(.*?)\] prompt=\[(.*?)\]', log)
    require(len(rows) == 400, 'incomplete route')
    data = np.array([row[:-2] for row in rows], float)
    _, i, x, y, z, yaw, near, big, small = data.T
    require(np.isfinite(data).all() and np.array_equal(i, np.arange(400)) and
            np.array_equal(near, i >= 40) and abs(y[0]+4900) < .1 and abs(y[95]+5533.36) < .2 and
            abs(x[95]+16100-(0. if turn else 11.06 if mirror else -11.06)) < .2 and np.ptp(z) < .2 and
            yaw[0] == (-70 if turn else -134 if mirror else -46) and abs(yaw[95]+90.) < .1, 'walk or interaction distance')
    if turn:
        require('向左转 20°' in rows[0][-2] and abs(yaw[6]+90.) < .1 and
                all('按 W ' in r[-2] and 'W+' not in r[-2] for r in rows[6:40]), 'mouse turn or W')
    elif active:
        key = 'W+D' if mirror else 'W+A'
        require(all('按 '+key in r[-2] for r in rows[:40]) and '6.0 m' in rows[0][-2] and
                '0.6 m' in rows[39][-2], 'missing approach key or distance')
    else:
        require(all('可到石案旁试引泉水' in r[-2] for r in rows[:40]), 'baseline changed')
    require(not rows[39][-1] and '试引泉水' in rows[40][-1] and '按住俯看' in rows[95][-1] and
            '观察两杯' in rows[189][-2] and '小杯已满' in rows[253][-2] and
            '大杯已空' in rows[389][-2] and (big[253], small[253], big[389], small[389]) == (2, 3, 0, 2),
            'prompt or cup amounts')
    if hold:
        require(re.findall(r'JC_GUANQUAN frame=(\d+) amount=([\d.]+) yaw=-90.0', log) ==
                [('114','1.000'), ('174','1.000'), ('187','0.000'), ('240','1.000'), ('302','0.000')] and
                'JC_GUANQUAN_MOVE amount=0.000 held=1' in log and x[-1]-x[95] > 30 and
                '松开 E 返回' in rows[189][-1], 'hold, release or move cancellation')
    else:
        require(all('松开 E 返回' not in r[-1] for r in rows) and np.ptp(x[95:]) < .1, 'tap entered close view')
    print(name, rows[0][-2], rows[40][-1], rows[253][-2], rows[389][-2])
    return data, log


def compare(base, images):
    names = ('before', 'after')
    poses = [replay(base, n)[0][:, 1:] for n in names]
    require(np.allclose(*poses, atol=.1, rtol=0), 'motion or amount changed')
    if not images:
        for name in ('mirror', 'tap', 'turn'):
            replay(base, name)
        return
    shots = [frames(base/n/'Saved/Guanquan', 'Walk', 400) for n in names]
    for index in (3, 30, 95, 172, 189, 203, 243, 299, 314, 389):
        a, b = [np.asarray(Image.open(seq[index]).convert('RGB'), dtype=np.int16) for seq in shots]
        require(a.shape == b.shape == (800, 1280, 3), 'resolution')
        changed = abs(b-a).max(axis=2) > 8
        cup = changed[333:455, 794:950].sum()
        high = changed[240:410, 228:474].sum()
        front = changed[357:535, 290:836].sum()
        print(index, 'total / large / small / front', changed.sum(), high, cup, front)
        if index in (3, 30):
            require(changed[185:530, :450].sum() > 5000, 'table missing while walking')
        elif index in (95, 389):
            require(front > 18000, 'missing relief on the table')
        else:
            require(high < 150 and front > 5000, 'source changed or no tray')
            if index in (189, 203, 314):
                require(cup > 600, 'no localized water impact')
            elif index == 243:
                require(cup < 150, 'foam persisted after flow stopped')


def timing(base):
    reference = None
    for name in ('Base01', 'New02', 'New03', 'Base04'):
        data, log = replay(base, name)
        require('Tracing Screenshot' not in log and '-csvGpuStats' in log, 'invalid timer')
        cols, rows = read_capture(log, user_dir=base/name, expected_frames=520)
        keys = ('FrameTime', 'GPUTime', 'View/PosX', 'View/PosY', 'View/PosZ')
        values = np.array([[float(rows[int(n)][cols.index(k)]) for k in keys] for n in data[:, 0]])
        pose = np.hstack((data[:, 1:], values[:, 2:]))
        require(np.isfinite(values).all() and values[:, :2].min() > 0 and
                (reference is None or np.allclose(reference, pose, atol=.25, rtol=0)), 'timing or pose')
        reference = pose
        for part, a, b in (('walk', 7, 75), ('front', 78, 130), ('pour', 166, 249), ('return', 340, 399)):
            print(name, part, 'frame and GPU median/p95',
                  np.percentile(values[a:b, :2], [50, 95], axis=0).T.round(2).tolist())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('mode', choices=('keys', 'views', 'timing'))
    args = parser.parse_args()
    if args.mode == 'timing':
        timing(args.base)
    else:
        compare(args.base, args.mode == 'views')
    print('PASS', args.mode)

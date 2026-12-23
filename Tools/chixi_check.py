"""South court, from the optional cup lesson past the pools and through the gate."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import inspect_chixi, inspect_quanan, inspect_tingyu, inspect_xingwan, inspect_xinggen, require
from xiyin_check import frames
from yuyin_check import read_capture


def replay(base, name, *, tongxiu=False, tingyu=False, xingwan=False, xinggen=False):
    log = (base / (name+'.log')).read_text(errors='replace')
    active = tongxiu or name not in ('before', 'Base01', 'Base04')
    skip = name == 'skip'
    require('LogExit: Exiting.' in log and 'JC_CHIXI_END frames=740 clue=1' in log and
            '-JinCiChixiStudy' in log and ('-JinCiChixiSkip' in log) == skip and
            ('-JinCiOldChixi' in log) != active and
            not re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|'
                          r'JC_SAVE |JC_LOAD |JC_LIUZHAN_STEP ', log), 'wrong route or campaign state')
    inspect_quanan(name, log)
    extra = inspect_chixi(name, log)
    baseline = 2233206-8460 if tongxiu else 2106156
    baseline += inspect_tingyu(name,log,active=tingyu)
    baseline += inspect_xingwan(name,log,active=xingwan)
    baseline += inspect_xinggen(name,log,active=xinggen)
    require(extra == (8460 if active else 0) and
            log.count(f'JC_GARDEN_ZONE zone=walk batches=40 triangles={baseline+extra} ready=1') == 1 and
            'JC_QUANYI gauges=3 others=6 material=M_LianyaoWater' in log and
            'JC_XILI pools=9 stones=714 triangles=39984 bank=M_XiliBank' in log, 'pond or planting')
    require(log.count('JC_LIANGQUAN_START ') == log.count('JC_LIANGQUAN_STOP ') == int(not skip) and
            ('JC_LIANGQUAN_STOP large=2 small=3' in log) != skip, 'wrong cup state')
    rows = re.findall(r'\[\s*(\d+)\]LogTemp: Display: JC_CHIXI_RUN i=(\d+) x=([-.\d]+) y=([-.\d]+) '
                      r'z=([-.\d]+) yaw=([-.\d]+) near=(\d) tried=(\d) busy=(\d) '
                      r'goal=\[(.*?)\] hint=\[(.*?)\]', log)
    require(len(rows) == 740, 'incomplete route')
    data = np.array([row[:-2] for row in rows], float)
    _, i, x, y, z, yaw, near, tried, busy = data.T
    require(np.isfinite(data).all() and np.array_equal(i, np.arange(740)) and
            np.array_equal(near, i < 93) and abs(x[0]+16100) < .1 and abs(y[0]+5530) < .1 and
            np.all(np.diff(x[85:425]) > 19.) and np.ptp(y[:425]) < .2 and
            np.all(abs(x[432:]+9200) < 40.) and np.all(np.diff(y[462:645]) > 19.) and
            abs(y[649]+1696.55) < .2 and np.ptp(z) < 12., 'blocked lane or gate')
    if skip:
        require(not tried.any() and not busy.any() and '折返试水' in rows[93][-1], 'skip failed')
    else:
        require(tried[-1] and busy[93] and not busy[140:].any() and '观察两杯' in rows[92][-2],
                'pour ended too early or stalled on departure')
    if active:
        sections = [(93,415,'沿池去院门')]
        if tingyu:
            sections = [(93,270,'沿池去院门'), (270,364,'穿过池边拱门'), (364,415,'直走到转角')]
            require('到转角再去院门' in rows[319][-1] and '挂灯笼的院门' in rows[380][-1], 'courtyard detail')
        require(all(label in r[-2] and '按 W+D' in r[-2] for a,b,label in sections for r in rows[a:b]) and
                all('穿院门回石道' in r[-2] and '按 W' in r[-2] for r in rows[450:634]),
                'wrong route or stale cup prompt')
        if xingwan:
            angle = np.degrees(np.arctan2(-1900.-y,-9200.-x))-yaw
            for j in range(415,450):
                goal = rows[j][-2]
                if abs(angle[j])<=4.:
                    require(goal=='穿院门回石道  ·  按 W', 'no forward cue')
                else:
                    turn = re.fullmatch(r'面向灯笼院门  ·  向右转 ([0-9]+)°', goal)
                    require(turn and abs(int(turn[1])-angle[j])<.52, f'gate heading at {j}')
            require(np.all(np.diff(angle[428:450])<=.02), 'turn reverses')
        else:
            pivot = '向左转 15°' if '-JinCiXingwanMouse' in log else '向右转 7°'
            require('按 S+D' in rows[415][-2] and pivot in rows[435][-2], 'wrong baseline turn')
    else:
        require('沿院墙' in rows[93][-2] and '金环' in rows[590][-2], 'unexpected baseline')
    require('金环' in rows[649][-2], 'missing main walk objective')
    print(name, rows[93][-2:], rows[450][-2], data[649, 2:5])
    return data, log


def compare(base, images):
    names = ('before', 'after')
    poses = [replay(base, n)[0][:, 1:] for n in names]
    require(np.allclose(*poses, atol=.1, rtol=0), 'movement or demonstration changed')
    if not images:
        skip = replay(base, 'skip')[0]
        require(np.allclose(poses[1][:, :6], skip[:, 1:7], atol=.1, rtol=0), 'different skip route')
        return
    shots = [frames(base/n/'Saved/Chixi', 'Walk', 740) for n in names]
    counts = {}
    for index in (30, 115, 140, 177, 215, 283, 327, 450, 585, 649, 655, 685, 727):
        a, b = [np.asarray(Image.open(seq[index]).convert('RGB'), dtype=np.int16) for seq in shots]
        require(a.shape == b.shape == (800, 1280, 3), 'resolution')
        changed = abs(b-a).max(axis=2) > 8
        bank = changed[165:670].sum()
        counts[index] = bank
        print(index, 'total / outside HUD', changed.sum(), bank)
    # Ignore the objective and action bars. Detail grows as the camera approaches
    # the coping, then disappears when the player turns away from the pools.
    passing = [counts[i] for i in (115, 140, 177, 215, 283, 327)]
    require(counts[30] < 400 and 300 < min(passing) and max(passing) < 18000 and
            np.median(passing) > 900, 'missing or excessive change along the pools')
    require(max(counts[i] for i in (450, 585, 649)) < 400, 'unexpected change beyond the pools')
    require(all(30000 < counts[i] < 180000 for i in (655, 685, 727)), 'close bank coverage')


def timing(base):
    reference = None
    for name in ('Base01', 'New02', 'New03', 'Base04'):
        data, log = replay(base, name)
        require('Tracing Screenshot' not in log and '-csvGpuStats' in log, 'invalid timer')
        cols, rows = read_capture(log, user_dir=base/name, expected_frames=800)
        keys = ('FrameTime', 'GPUTime', 'View/PosX', 'View/PosY', 'View/PosZ')
        values = np.array([[float(rows[int(n)][cols.index(k)]) for k in keys] for n in data[:, 0]])
        pose = np.hstack((data[:, 1:], values[:, 2:]))
        require(np.isfinite(values).all() and values[:, :2].min() > 0 and
                (reference is None or np.allclose(reference, pose, atol=.25, rtol=0)), 'timing or pose')
        reference = pose
        for part, a, b in (('cups', 8, 50), ('bank', 115, 363), ('gate', 450, 640), ('close', 660, 735)):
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

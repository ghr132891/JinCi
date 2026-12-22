"""Follow the inscription, enter the hall, revisit both courts and re-enter."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import inspect_chixi, inspect_guihuan, inspect_quanan, inspect_xianbian, require
from xiyin_check import frames
from yuyin_check import read_capture


def replay(base, name):
    text = (base/(name+'.log')).read_text(errors='replace')
    active = name not in ('before', 'Base01', 'Base04')
    courtyard = name in ('north', 'south')
    require('-JinCiXianbianStudy' in text and 'LogExit: Exiting.' in text and
            ('-JinCiXianbianNorth' in text) == (name == 'north') and
            ('-JinCiXianbianSouth' in text) == (name == 'south') and
            f'JC_XIANBIAN_END frames=660 walk={int(courtyard)}' in text and
            not re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|'
                          r'JC_SAVE |JC_LOAD |JC_LIUZHAN_STEP |JC_LIANGQUAN_START ', text), 'route or save')
    inspect_xianbian(name, text, active)
    inspect_guihuan(name, text)
    inspect_quanan(name, text)
    require(inspect_chixi(name, text) == 8460 and text.count('JC_TEMPLE_WALK pieces=') == 2 and
            text.count('JC_APPROACH ready=1 visit=1') == 1, 'missing rebuild, garden or visit')
    rows = re.findall(r'\[\s*(\d+)\]LogTemp: Display: JC_XIANBIAN_RUN i=(\d+) x=([-.\d]+) y=([-.\d]+) '
                      r'z=([-.\d]+) yaw=([-.\d]+) pitch=([-.\d]+) walk=(\d) enter=(\d) back=(\d) '
                      r'pages=(\d+) clues=(\d+) goal=\[(.*?)\] tip=\[(.*?)\]', text)
    require(len(rows) == 660, 'incomplete route')
    data = np.array([r[:-2] for r in rows], float)
    _, i, x, y, z, yaw, pitch, walk, enter, back, pages, clues = data.T
    expected = (i < 191) | ((i >= 276) & (i < (660 if courtyard else 611)))
    ready = (i >= 165) & (i < 191)
    if not courtyard:
        ready |= (i >= 580) & (i < 611)
    require(np.isfinite(data).all() and np.array_equal(i, np.arange(660)) and
            np.array_equal(walk, expected) and np.array_equal(enter, ready) and
            np.array_equal(back, (i >= 247) & (i < 276)) and not pages.any() and not clues.any() and
            abs(x[0]+9166.54) < .1 and abs(pitch[115]-11.) < .1 and abs(x[190]+7033.09) < .2 and
            abs(x[202]+4200.) < .1 and abs(x[275]+4733.45) < .2 and abs(x[303]+7300.) < .1 and
            abs(yaw[303]-180.) < .1 and abs(x[420]+9153.45) < .2 and
            np.all(abs(z[expected]-3692.) < 6.) and np.all(abs(z[~expected]-510.) < 14.),
            'blocked path, transfer timing, or journal state')
    goals, tips = [r[-2] for r in rows], [r[-1] for r in rows]
    if active:
        require(all('回访两院' in g and '按 W' in g for g in goals[276:403]) and
                all('转身可重入' in t for t in tips[276:403]) and '南院试水 D' in goals[420] and '北院听瓦 A' in goals[420],
                'premature reversal on revisit')
    else:
        require('按 S' in goals[303] and '金环' in goals[420], 'unexpected baseline')
    if courtyard:
        sign = 1 if name == 'north' else -1
        label = '听音砖' if sign == 1 else '铜杯'
        require(np.all(sign*np.diff(y[440:620]) > 19.) and abs(y[-1]*sign-3733.45) < .2 and
                all(label in g for g in goals[452:]), 'wrong yard or pillar collision')
    else:
        require(abs(x[-1]+4200.) < .1 and np.max(abs(y)) < .1 and '金环' in goals[475] and
                '按 E 入献殿' in goals[602], 'failed to re-enter')
    print(name, goals[303], goals[420], goals[500], 'last', data[-1, 2:5])
    return data, text


def timing(base):
    reference = None
    for name in ('Base01', 'New02', 'New03', 'Base04'):
        data, log = replay(base, name)
        require('Tracing Screenshot' not in log and '-csvGpuStats' in log, 'invalid timer')
        cols, rows = read_capture(log, user_dir=base/name, expected_frames=720)
        keys = ('FrameTime', 'GPUTime', 'GPU/Prepass', 'GPU/Basepass', 'GPU/ShadowDepths',
                'View/PosX', 'View/PosY', 'View/PosZ')
        values = np.array([[float(rows[int(n)][cols.index(k)]) for k in keys] for n in data[:, 0]])
        pose = np.hstack((data[:, 1:], values[:, 5:]))
        require(np.isfinite(values).all() and values[:, :2].min() > 0 and
                (reference is None or np.allclose(reference, pose, atol=.25, rtol=0)), 'timing or pose')
        reference = pose
        for part, a, b in (('board', 20, 158), ('return', 310, 416), ('again', 480, 590)):
            print(name, part, 'frame / gpu / depth / base / shadow median and p95',
                  np.percentile(values[a:b, :5], [50, 95], axis=0).T.round(2).tolist())


def compare(base, images):
    names = ('before', 'after')
    poses = [replay(base, n)[0][:, 1:] for n in names]
    require(np.allclose(*poses, atol=.1, rtol=0), 'movement or actions changed')
    if not images:
        for name in ('north', 'south'):
            replay(base, name)
        return
    shots = [frames(base/n/'Saved/Xianbian', 'Walk', 660) for n in names]
    for index in (35, 85, 116, 130, 150, 175, 208, 250, 306, 385, 416, 480, 519, 590, 650):
        a, b = [np.asarray(Image.open(seq[index]).convert('RGB'), dtype=np.int16) for seq in shots]
        require(a.shape == b.shape == (800, 1280, 3), 'resolution')
        error = abs(b-a).max(axis=2)
        face = error[:450, 375:850]
        lower = error[470:670, :]
        if index in (35, 85, 116, 130, 480, 519):
            require(3000 < (face > 8).sum() < 35000, f'board range at {index}')
        if index == 150:
            require(30000 < (face > 8).sum() < 75000 and (lower > 8).sum() < 500, 'close relief or occlusion')
        if index in (208, 250, 650):
            require((error > 8).sum() < 1600, f'unexpected change in offering hall at {index}')
        if index in (306, 385, 416):
            require((face > 8).sum() < 500 and (error > 8).sum() > 700, 'visit hint or unexpected movement')
        print(index, 'board / below / total', (face > 8).sum(), (lower > 8).sum(), (error > 8).sum())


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

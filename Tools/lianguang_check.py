"""Follow the return route via the rubbing stand, the water stage and the third channel."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import inspect_apron, inspect_jinglang, require
from jinglang_check import read_walk, timing
from xiyin_check import frames


def replay(base, name):
    log = (base/(name+'.log')).read_text(errors='replace')
    active = name not in ('before', 'Base01', 'Base04')
    skip = name == 'skip'
    still = name == 'still'
    require(('-JinCiLianguangStill' in log) == still, 'ripple control')
    require('-JinCiLianguangStudy' in log and 'LogExit: Exiting.' in log and
            ('-JinCiOldLianguang' in log) != active and ('-JinCiLianguangSkip' in log) == skip and
            f'JC_JINGLANG_END frames=600 pages={0 if skip else 2}' in log and
            not re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|'
                          r'JC_SAVE |JC_LOAD |JC_LIUZHAN_STEP |JC_LIANGQUAN_START |JC_LESSON ', log), 'route or save')
    inspect_jinglang(name, log)
    inspect_apron(name, log, wenjin=True, zhuzi=True, yishi=True, suiying=True, lianguang=active)
    rows = read_walk(log)
    require(len(rows) == 600, 'incomplete route')
    data = np.array([r[:-2] for r in rows], float)
    _, i, x, y, z, yaw, pitch, near, rub, pages, clues = data.T
    touch = (i >= 174) & (i < 279) & (not skip)
    require(np.isfinite(data).all() and np.array_equal(i, np.arange(600)) and
            np.all(abs(yaw-180.) < .05) and np.all(abs(pitch+9.) < .05) and np.max(abs(z-3692.15)) < 5 and
            abs(x[0]+17600.) < .1 and np.all(np.diff(x[50:125]) < -19.) and
            np.all(abs(x[135:320]+19353.45) < .2) and np.all(np.diff(x[335:545]) < -19.) and
            abs(x[-1]+23806.91) < .2 and np.all(abs(y[305:]) < .2) and
            np.array_equal(near, np.where(touch, 1, -1)) and np.array_equal(rub, touch) and
            np.array_equal(pages, (0 if skip else 2)*(i >= 201)) and not clues.any(), 'state or collision')
    require(re.findall(r'JC_RUBBING id=(\d+) count=(\d+) new=(\d)', log) ==
            ([] if skip else [('1','1','1'), ('1','1','0')]), 'rubbing count')
    pulses = re.findall(r'JC_LIANGUANG_WAVE x=([-.\d]+) y=([-.\d]+) age=([-.\d]+)', log)
    if active and not skip and not still:
        require(len(pulses) == log.count('JC_LIANGUANG_WAVE ') == 41, 'missing or duplicate ripple')
        dx, dy, age = np.array(pulses, float).T
        require(np.all(dx == 345) and np.all(dy == 492) and age[-1] == -1 and
                np.allclose(age[:-1], np.arange(1,41)/30, atol=.0001) and
                log.index('JC_RUBBING id=1 count=1 new=1') < log.index('JC_LIANGUANG_WAVE ') and
                log.rindex('JC_LIANGUANG_WAVE ') < log.index('JC_RUBBING id=1 count=1 new=0'),
                'wrong edge, duration or timing')
    else:
        require('JC_LIANGUANG_WAVE ' not in log, 'unexpected impulse')
    goals, tips = [r[-2] for r in rows], [r[-1] for r in rows]
    if skip:
        require(np.max(abs(y)) < .1, 'lateral input on skip')
    else:
        require(abs(y[204]-493.45) < .2 and '按 A ' in goals[135] and
                all('按 E 拓印' in g for g in goals[174:201]), 'approach')
    if active:
        if not skip:
            require('卷轴' in tips[135] and all('回中轴' in g and '按 D ' in g for g in goals[202:291])
                    and 'Tab' in tips[285], 'return to axis')
        start = 333 if skip else 291
        require(all('第三渠' in g and '按 W ' in g for g in goals[start:538]) and
                np.allclose([float(g.split()[-2]) for g in goals[start:538]], (24900.+x[start:538])*.01,
                            atol=.051), 'channel direction or distance')
    else:
        require('靠近青衣纸偶' in goals[470], 'unexpected baseline')
    require(all('W 回第三渠' in g for g in goals[538:]), 'channel handoff')
    print(name, goals[215], goals[470], goals[-1], 'pulse frames', len(pulses))
    return data, log


def compare(base, images):
    names = ('before', 'after')
    poses = [replay(base, n)[0][:, 1:] for n in names]
    require(np.allclose(*poses, atol=.1, rtol=0), 'movement or actions changed')
    if not images:
        replay(base, 'skip')
        return
    control = replay(base, 'still')[0][:, 1:]
    require(np.allclose(control, poses[1], atol=.1, rtol=0), 'impulse control drift')
    shots = [frames(base/n/'Saved/Lianguang', 'Walk', 600) for n in (*names, 'still')]
    glitter, rings = [], []
    indices = (35, 105, 130, 165, 188, 193, 197, 205, 210, 215, 220, 225, 230, 235, 243, 256, 281, 307, 335, 361, 390, 465, 555)
    for index in indices:
        old, new, off = [np.asarray(Image.open(seq[index]).convert('RGB'), dtype=np.int16) for seq in shots]
        require(old.shape == new.shape == off.shape == (800, 1280, 3), 'resolution')
        error = abs(new-old).max(axis=2)
        pulse = abs(new-off).max(axis=2)
        light = [v[520:680, 935:1200].mean(axis=2) for v in (old, new)]
        counts = [int((v > 230).sum()) for v in light]
        ring = int((pulse[480:735, 380:935] > 8).sum())
        print(index, 'over 230', *counts, 'scene delta', (error[200:680] > 8).sum(), 'pulse', ring)
        if 188 <= index <= 256:
            glitter.append(counts)
        if 205 <= index <= 235:
            rings.append(ring)
        if index <= 197 or index >= 256:
            require(ring < 80, 'impulse at rest or on repeat')
        if index >= 390:
            require((error[200:680] > 8).sum() < 500, 'scene changed past pool')
    a, b = np.median(glitter, axis=0)
    require(a > 7000 and 0 < b < .85*a, 'glare or missing reflection')
    require(max(rings) > 300 and sum(n > 100 for n in rings) >= 3, 'no visible wave packet')
    print('median bright pixels', a, b, 'peak pulse', max(rings))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('mode', choices=('keys', 'views', 'timing'))
    args = parser.parse_args()
    if args.mode == 'timing':
        timing(args.base, replay, 660, (('stand', 180, 267), ('pool', 120, 370), ('walk', 35, 546)))
    else:
        compare(args.base, args.mode == 'views')
    print('PASS', args.mode)

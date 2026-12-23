"""Verify paired pool returns, bank materials, highlights and traversal."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import inspect_apron, inspect_chiwen, inspect_jinglang, require
from jinglang_check import read_walk, timing
from xiyin_check import frames


def walk_data(base, name, *, circle, active, west, south, through=False, grouped=False, bank_pitch=-34., shelf=False):
    count = 1150 if through else 640
    log = (base/(name+'.log')).read_text(errors='replace')
    require(('-JinCiBaiwanStudy' in log) == circle, 'wrong camera route')
    require('-JinCiChiwenStudy' in log and 'LogExit: Exiting.' in log and
            ('-JinCiChiwenWest' in log) == west and ('-JinCiChiwenSouth' in log) == south and
            f'JC_JINGLANG_END frames={count} pages=0' in log and
            not re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|'
                          r'JC_SAVE |JC_LOAD |JC_RUBBING |JC_LIANGQUAN_START |JC_LESSON ', log), 'route or save')
    inspect_jinglang(name, log)
    inspect_apron(name, log, wenjin=True, zhuzi=True, yishi=True, suiying=True, lianguang=True)
    inspect_chiwen(name, log, active, grouped=grouped, shelf=shelf)
    rows = read_walk(log)
    require(len(rows) == count, 'incomplete route')
    data = np.array([r[:-2] for r in rows], float)
    _, i, x, y, z, yaw, pitch, near, rub, pages, clues = data.T
    sign = -1 if south else 1
    start, stop, end = (-19550., -22203.45, -23776.91) if west else (-7300., -11293.45, -13926.91)
    if through:
        end = -23746.91
        require(not west and np.all(np.diff(x[480:1095]) < -19.), 'blocked crossing the theatre')
    require(np.isfinite(data).all() and np.array_equal(i, np.arange(count)) and
            not pages.any() and not clues.any() and not rub.any() and np.all(near == -1) and
            np.all(abs(z-3692.15) < 5) and abs(x[0]-start)<.2 and np.all(abs(x[246:470]-stop)<.2) and
            abs(x[-1]-end)<.2 and np.all(np.diff(x[50:170]) < -19.) and np.all(np.diff(x[480:550]) < -19.) and
            np.all(abs(y[300:420]*sign-533.45) < .2) and np.all(abs(y[460:]) < .1) and
            np.all(np.diff(y[270:290])*sign > 19.) and np.all(np.diff(y[430:450])*sign < -19.) and
            abs(yaw[350]-(180.-90.*sign)) < .1 and abs(pitch[350]-bank_pitch) < .1, 'route, lamp or state')
    return data, log, rows


def replay(base, name, *, circle=False):
    active = circle or name not in ('before', 'westbase', 'Base01', 'Base04')
    west = circle or name.startswith('west')
    south = name.startswith('south') if circle else name.endswith('south')
    data, log, rows = walk_data(base, name, circle=circle, active=active, west=west, south=south)
    yaw = data[:, 5]
    goals, tips = [r[-2] for r in rows], [r[-1] for r in rows]
    if active:
        key = '按 A ' if south else '按 D '
        target = '第三渠' if west else '水镜台'
        for n in range(283, 445):
            if circle and '-JinCiOldBaiwan' in log and abs((yaw[n]+180.)%360.-180.) < 36.87:
                require('青衣纸偶' in goals[n] and not tips[n], 'missing old interruption')
            else:
                require('回中轴' in goals[n] and target in tips[n] and '石灯' in tips[n],
                        f'wrong pool objective at {n}')
        require(all(key in goals[n] for n in (300, 416 if circle else 406, 435)) and '转' in goals[330] and
                all('按 S ' in g for g in goals[342:363]) and
                all(target in g and '按 W ' in g for g in goals[445:540]), 'misleading recovery')
        if west:
            require('W 回第三渠' in goals[-1], 'channel handoff')
        else:
            require('水镜台' in goals[-1] and '按 W ' in goals[-1], 'missed theatre')
    else:
        require(('青衣纸偶' if west else '直行至献殿') in goals[460], 'unexpected baseline')
    print(name, goals[300], goals[350], goals[460], goals[-1])
    return data, log


def view(path):
    with Image.open(path) as image:
        require(image.size == (1280, 800), 'resolution')
        return np.asarray(image.convert('RGB'), dtype=np.int16)


def compare(base, pair, images):
    poses = [replay(base, n)[0][:, 1:] for n in pair]
    require(np.allclose(*poses, atol=.1, rtol=0), 'route mismatch')
    if not images:
        return
    seq = [frames(base/n/'Saved/Chiwen', 'Walk', 640) for n in pair]
    for index in (50, 120, 180, 210, 240, 300, 325, 350, 378, 410, 475, 525, 609):
        old, new = (view(s[index]) for s in seq)
        delta = abs(new-old).max(axis=2)
        print(pair[1], index, 'scene pixels above 8 / 48', (delta[110:680] > 8).sum(),
              (delta[110:680] > 48).sum())
        if index == 350:
            require((delta[110:680] > 8).sum() > 1200, 'no close water response')
    if pair[1] == 'after':
        # Keep the stone trim, lamps, lotus cluster and path outside the sample.
        metrics = []
        for side in seq:
            samples = []
            for path in side[180:256]:
                patch = view(path)[412:442, 1065:1145].mean(axis=2)
                samples.append([patch.mean(), (patch > 230).sum(), patch.std(),
                                np.mean(abs(np.diff(patch, axis=0)))])
            metrics.append(np.median(samples, axis=0))
        a, b = metrics
        require(190 < b[0] < a[0]-2 and b[1] < .65*a[1] and b[3] > .60*a[3],
                'sunlit water lost its texture or glare increased')
        print('76-frame sunlit water, mean / over 230 / sigma / row variation', a.round(2), b.round(2))
        # The gravel strip must not become a uniform dark band.
        for side in seq:
            edge = [view(path)[374:414, 650:860].mean(axis=2) for path in side[342:363]]
            value = np.median([patch.mean() for patch in edge])
            variation = np.median([abs(np.diff(patch, axis=1)).mean() for patch in edge])
            require(65 < value < 140 and variation > 1., 'submerged edge')
            print('near edge, mean / column variation', round(value, 2), round(variation, 2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('mode', choices=('keys', 'views', 'timing'))
    args = parser.parse_args()
    if args.mode == 'timing':
        timing(args.base, replay, 700, (('fork', 40, 164), ('pool', 164, 270),
                                      ('near', 321, 380), ('walk', 35, 605)))
    else:
        compare(args.base, ('before', 'after'), args.mode == 'views')
        if args.mode == 'views':
            compare(args.base, ('westbase', 'west'), True)
        else:
            for variant in ('south', 'west', 'westsouth'):
                replay(args.base, variant)
    print('PASS', args.mode)

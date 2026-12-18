"""Compare a full gate crown with its per-leaf distance switch in matched UE captures."""
import argparse
from pathlib import Path
import re

import numpy as np
from check_playtest import (inspect_channels, inspect_fan_range, inspect_garden,
                            inspect_paving, inspect_quming, require)
from quying_check import frame


def check(base):
    shots = 'Play Avenue Zoom Cross Near Retreat Return Buds Wind'.split()
    times = [f'Time{i:02d}' for i in range(24)]
    beds, cameras = [], []
    for side in ('before', 'after'):
        log = (base/(side+'.log')).read_text()
        active = side == 'after'
        require(('-JinCiOldYuanxing' in log) != active and '-JinCiYuanxingStudy' in log, side+' edition')
        require('-JinCiVerifyBeds' in log and 'JC_SHUXING_END frames=33' in log, side+' capture')
        require('LogExit: Exiting.' in log and 'JC_FAIL' not in log, side+' process')
        inspect_garden(side, log, ('walk',), jianshi=True, taihen=True, yanjie=True,
                       suifeng=True, qutai=True, yuantai=False, shuxing=True, xingye=True)
        inspect_channels(side, log, chengli=True)
        inspect_quming(side, log)
        inspect_paving(side, log, chentong=True, qushi=True, runpo=True)
        inspect_fan_range(side, log, enabled=active, travel=active)
        for stamp in ('JC_TEMPLE_WALK pieces=4386 supports=136 ready=1',
                      'JC_LINTING_CROWN evergreen=15960 gold=5880 invalid=0',
                      'JC_SHUYING bark=184420 invalid=0',
                      'JC_HANFANG_CHECK zone=walk floral=83248 foliage=369664 invalid=0'):
            require(log.count(stamp) == 1, side+' '+stamp)
        if active:
            require('JC_YUANXING_CHECK near=126000 far=50400 invalid=0' in log, 'fan vertex or triangle')
            # Match the state when each still is taken. Zoom in at the same distance,
            # then walk out and back without resetting the hysteresis.
            state = (None, None)
            states = []
            for line in log.splitlines():
                if 'JC_YUANXING_LOD ' in line:
                    state = re.search(r'far=(\d) reset=(\d)', line).groups()
                if 'JC_QUYING_VIEW shot=' in line:
                    states.append(state)
            require(all(s[0] is not None for s in states) and [int(s[0]) for s in states] == [0,1,0,0,0,1,0,0,1]+[1]*24, 'wrong visible mesh')
            require(all(s[1]=='0' for s in states[5:7]), 'retreat or return interrupted')
        require(re.findall(r'JC_QUYING_VIEW shot=(\w+)', log) == shots+times, side+' labels')
        cameras.append(re.findall(r'JC_ART_CAMERA eye=[^\r\n]+', log))
        rows = re.findall(r'JC_BED_CHECK walk (\d+) (verts=\d+ indices=\d+ hash=\w+ [^\r\n]+collision=0)', log)
        require([int(i) for i, _ in rows] == list(range(40)), side+' batches or collision')
        beds.append([row for _, row in rows])
    require(len(cameras[0]) == 8 and cameras[0] == cameras[1], 'camera mismatch')
    require([i for i, (a,b) in enumerate(zip(*beds)) if a != b] == [1], 'other planting changed')
    for shot in shots:
        old, new = [frame(base, side, shot) for side in ('before', 'after')]
        diff = abs(old-new)
        print(f'{shot} mean RGB difference={diff.mean():.3f}')
        require(min(old.std(), new.std()) > 10, shot+' blank')
        if shot in ('Avenue','Retreat','Wind'):
            def colours(image):
                r,g,b = image[208:467,548:851].transpose(2,0,1)
                return int(((b>=r-10)&(b>125)&(g>110)).sum()), int(((r>b+32)&(g>b+18)).sum())
            (sky0,gold0),(sky1,gold1) = map(colours, (old,new))
            print(f'  sky-like={sky0}/{sky1} amber={gold0}/{gold1}')
            require(gold0 > 15000 and .94*gold0 < gold1 < 1.06*gold0, 'missing or changed canopy')
            require(abs(sky1-sky0) < 1200 and diff.mean() < 1, 'changed silhouette')
        else:
            require(diff.mean() < .6, shot+' near detail or route changed')
    motion = []
    for side in ('before','after'):
        steps = []
        previous = None
        for label in times:
            current = frame(base, side, label)[260:473,577:833]
            if previous is not None:
                steps.append(abs(current-previous).mean())
            previous = current
        print(f'{side} motion={np.mean(steps):.3f} peak={max(steps):.3f}')
        require(min(steps) > .2 and max(steps) < 3*np.median(steps), side+' frozen or sudden jump')
        motion.append(np.mean(steps))
    require(.7*motion[0] < motion[1] < 1.3*motion[0], 'wind amplitude')
    print('Yuanxing OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('base', type=Path)
    check(parser.parse_args().base)

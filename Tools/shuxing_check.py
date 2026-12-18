"""Verify the first canal ginkgo in two UE captures, including its wind sequence."""
import argparse
from pathlib import Path
import re

import numpy as np
from check_playtest import inspect_channels, inspect_garden, inspect_paving, inspect_quming, require
from quying_check import frame


def check(base):
    shots = 'Play Cross Fork East Edge Root Path Look Buds'.split()
    times = [f'Time{i:02d}' for i in range(24)]
    beds, cameras = [], []
    for side in ('before', 'after'):
        log = (base/(side+'.log')).read_text()
        new = side == 'after'
        require(('-JinCiOldShuxing' in log) != new, side+' edition')
        require('-JinCiVerifyBeds' in log and 'JC_SHUXING_END frames=33' in log, side+' capture')
        require('LogExit: Exiting.' in log and 'JC_FAIL' not in log, side+' process')
        inspect_garden(side, log, ('walk',), jianshi=True, taihen=True, yanjie=True,
                       suifeng=True, qutai=True, yuantai=False, shuxing=new)
        inspect_channels(side, log, chengli=True)
        inspect_quming(side, log)
        inspect_paving(side, log, chentong=True, qushi=True, runpo=True)
        for stamp in ('JC_TEMPLE_WALK pieces=4386 supports=136 ready=1',
                      'JC_LINTING_CROWN evergreen=15960 gold=6720 invalid=0',
                      'JC_JIANYE clipped=45360 invalid=0',
                      'JC_TAIGEN trees=20 faces=29760 invalid=0',
                      f'JC_SHUYING bark={172660+1680*new} invalid=0',
                      f'JC_HANFANG_CHECK zone=walk floral=83248 foliage={253184+15680*new} invalid=0'):
            require(log.count(stamp) == 1, side+' '+stamp)
        require(re.findall(r'JC_QUYING_VIEW shot=(\w+)', log) == shots+times, side+' labels')
        cameras.append(re.findall(r'JC_ART_CAMERA eye=[^\r\n]+', log))
        rows = re.findall(r'JC_BED_CHECK walk (\d+) (verts=\d+ indices=\d+ hash=\w+ [^\r\n]+collision=0)', log)
        require([int(i) for i, _ in rows] == list(range(40)), side+' batches or collision')
        beds.append([row for _, row in rows])
    require(len(cameras[0]) == 8 and cameras[0] == cameras[1], 'camera mismatch')
    require([i for i, (a,b) in enumerate(zip(*beds)) if a != b] == [1,2,3], 'other planting changed')
    for shot in shots:
        old, new = [frame(base, side, shot) for side in ('before', 'after')]
        diff = abs(old-new)
        changed = int((diff.max(axis=2)>12).sum())
        print(shot, changed)
        require(min(old.std(),new.std()) > 10, shot+' blank')
        if shot == 'Play':
            require(diff[20:260,380:690].mean() > 5, 'gate tree missing')
            require(max(diff[435:].mean(), diff[:145,:365].mean(), diff[:238,1020:].mean()) < 1,
                    'HUD, route, or canal changed')
        elif shot == 'Root':
            require(diff.mean() < 1, 'base moved')
        else:
            require(changed > 100000, shot+' missing crown')
        if shot in ('Cross','Path'):
            def colours(image):
                r,g,b = image[:296,358:1130].transpose(2,0,1)
                return int(((b>=r-10)&(b>125)&(g>110)).sum()), int(((r>b+32)&(g>b+18)).sum())
            (sky0,gold0),(sky1,gold1) = map(colours, (old,new))
            print(f'  sky-like={sky0}/{sky1} amber={gold0}/{gold1}')
            require(sky1 > sky0+2000 and gold1 > gold0*.72, 'crown occluded or too sparse')
    for side in ('before','after'):
        steps = []
        previous = None
        for label in times:
            current = frame(base, side, label)
            if previous is not None:
                steps.append(abs(current-previous).mean())
            previous = current
        print(f'{side} motion={np.mean(steps):.3f} peak={max(steps):.3f}')
        require(min(steps) > .2 and max(steps) < 3*np.median(steps), side+' frozen or sudden jump')
    print('Shuxing OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('base', type=Path)
    check(parser.parse_args().base)

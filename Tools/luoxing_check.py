"""Check the grounded fan leaves without masking changes to the other beds."""
import argparse
from pathlib import Path
import re

import numpy as np
from check_playtest import (inspect_channels, inspect_fan_range, inspect_garden,
                            inspect_paving, inspect_quming, require)
from quying_check import frame


def amber(image):
    r, g, b = image.transpose(2, 0, 1)
    return (r > g+7) & (g > b+9) & (r > b+35)


def check(base):
    shots = ['Play', 'Cross', 'Paving', 'Roots', 'Rim', 'Bed', 'Low', 'Leaf', 'Still']
    times = [f'Time{i:02d}' for i in range(24)]
    beds, cameras = [], []
    for side in ('before', 'after'):
        log = (base/(side+'.log')).read_text()
        active = side == 'after'
        require(('-JinCiOldLuoxing' in log) != active and '-JinCiLuoxingStudy' in log, side+' edition')
        require('-JinCiVerifyBeds' in log and 'JC_SHUXING_END frames=33' in log, side+' capture')
        require('LogExit: Exiting.' in log and not re.search(
            r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material', log), side+' process')
        inspect_garden(side, log, ('walk',), jianshi=True, taihen=True, yanjie=True,
                       suifeng=True, qutai=True, yuantai=False, shuxing=True, xingye=True, luoxing=active)
        inspect_channels(side, log, chengli=True)
        inspect_quming(side, log)
        inspect_paving(side, log, chentong=True, qushi=True, runpo=True)
        inspect_fan_range(side, log)
        require('JC_YUANXING_CHECK near=126000 far=50400 invalid=0' in log, 'canopy geometry')
        require('JC_TEMPLE_WALK pieces=4386 supports=136 ready=1' in log, 'paving layout')
        require(re.findall(r'JC_LUOXING_CHECK [^\r\n]+', log) ==
                (['JC_LUOXING_CHECK contacts=480 invalid=0'] if active else []), 'ground contact')
        require('JC_QINGLU_CHECK moving=709392 moss=42512 invalid=0' in log, 'wind or mesh')
        require(re.findall(r'JC_QUYING_VIEW shot=(\w+)', log) == shots+times, side+' labels')
        cameras.append(re.findall(r'JC_ART_CAMERA eye=[^\r\n]+', log))
        rows = re.findall(r'JC_BED_CHECK walk (\d+) (verts=\d+ indices=\d+ hash=\w+ [^\r\n]+collision=0)', log)
        require([int(i) for i, _ in rows] == list(range(40)), side+' batches or collision')
        beds.append([row for _, row in rows])
    require(len(cameras[0]) == 8 and cameras[0] == cameras[1], 'camera mismatch')
    require([i for i, (a,b) in enumerate(zip(*beds)) if a != b] == [0], 'other planting changed')
    require(beds[0][0].split(' centre=')[1] == beds[1][0].split(' centre=')[1], 'changed culling bounds')
    for shot in shots:
        old, new = (frame(base, side, shot) for side in ('before', 'after'))
        diff = abs(old-new)
        added = amber(new) & ~amber(old) & (diff.max(axis=2) > 20)
        print(f'{shot} added amber pixels={added.sum()} mean RGB change={diff.mean():.3f}')
        require(min(old.std(), new.std()) > 10, shot+' blank')
        if shot in ('Play', 'Cross'):
            require(diff.mean() < .5 and diff[-120:].mean() < .5, shot+' route or HUD')
        elif shot != 'Bed':
            require(added.sum() > 4000, shot+' missing leaves')
        if shot == 'Rim':
            require(diff[:, :325].mean() < .5, 'water changed')
        if shot in ('Roots', 'Paving'):
            require(diff[:200].mean() < .5, shot+' background')
    # The upper lobe beside the rooted grass stays on the same stone over 2.3 s.
    masks = []
    for label in times:
        old, new = (frame(base, side, label) for side in ('before', 'after'))
        require(min(old.std(), new.std()) > 10, label+' blank')
        # The original paving itself has warm speckles. Count only changed pixels.
        original = old[259:360, 594:747]
        patch = new[259:360, 594:747]
        masks.append(amber(patch) & (abs(patch-original).max(axis=2) > 20))
    fixed = np.logical_and.reduce(masks).sum()
    extent = np.logical_or.reduce(masks).sum()
    require(fixed > 5000 and fixed > .90*extent, 'leaf moved or disappeared')
    print(f'Luoxing OK, fixed amber pixels={fixed}/{extent}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('base', type=Path)
    check(parser.parse_args().base)

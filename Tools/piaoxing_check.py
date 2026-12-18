"""Validate paired UE renders of the first channel and the moving leaf wakes."""
from pathlib import Path
import argparse
import re

import numpy as np
from check_playtest import (inspect_channels, inspect_fan_range, inspect_garden,
                            inspect_paving, inspect_quming, require)
from quying_check import frame


def wet_leaf(photo):
    r, g, b = photo.transpose(2, 0, 1)
    return (r > g+10) & (g > b+7) & (r > b+25)


def track(old, new):
    # Eddy looks nearly vertically down. The right side of the image is +Y.
    # Measure the water behind each moving blade without counting the blade.
    mask = wet_leaf(new)
    change = abs(new-old).max(axis=2)
    y, x = np.nonzero(mask)
    row, col = np.ogrid[:850, :1400]
    result = []
    for side in (x < 810, x >= 810):
        require(2800 < side.sum() < 9000, 'missing, merged or clipped leaf')
        cx, cy = x[side].mean(), y[side].mean()
        distance2 = (col-cx)**2 + (row-cy)**2
        near = (distance2 < 85**2) & ~mask
        band = (distance2 > 85**2) & (distance2 < 155**2) & ~mask
        downstream = change[band & (col > cx+60)].mean()
        upstream = change[band & (col < cx-60)].mean()
        result.append([cx, cy, side.sum(), change[near].mean(), downstream, upstream])
    return result


def paired_views(base, shots, times, *, huilan=False):
    cameras, beds = [], []
    for side in ('before', 'after'):
        log = (base/(side+'.log')).read_text()
        enabled = side == 'after'
        flag = '-JinCiOldHuilan' if huilan else '-JinCiOldPiaoxing'
        require((flag in log) != enabled and '-JinCiPiaoxingStudy' in log, side+' edition')
        if huilan:
            ticks = re.findall(r'\[\s*(\d+)\]LogTemp: Display: JC_QUYING_VIEW shot=Time', log)
            require('-JinCiHuilanStudy' in log and '-fps=30 ' in log and '-benchmark' in log
                    and list(map(int, ticks)) == list(range(418, 490, 3)), side+' wave interval')
        require('-JinCiVerifyBeds' in log and 'JC_SHUXING_END frames=33' in log, side+' capture')
        require('LogExit: Exiting.' in log and not re.search(
            r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|missing usage flag',
            log), side+' process')
        inspect_garden(side, log, ('walk',), jianshi=True, taihen=True, yanjie=True,
                       suifeng=True, qutai=True, yuantai=False, shuxing=True, xingye=True, luoxing=True,
                       qucao=huilan, yeshao=huilan)
        inspect_channels(side, log, chengli=True, piaoxing=huilan or enabled, huilan=huilan and enabled)
        inspect_quming(side, log)
        inspect_paving(side, log, chentong=True, qushi=True, runpo=True)
        inspect_fan_range(side, log)
        require('JC_LUOXING_CHECK contacts=480 invalid=0' in log, 'original ground contact')
        require(re.findall(r'JC_QUYING_VIEW shot=(\w+)', log) == shots+times, side+' order')
        cameras.append(re.findall(r'JC_ART_CAMERA eye=[^\r\n]+', log))
        beds.append(re.findall(r'JC_BED_CHECK walk [^\r\n]+collision=0', log))
    require(len(cameras[0]) == 8 and cameras[0] == cameras[1], 'camera mismatch')
    require(len(beds[0]) == 40 and beds[0] == beds[1], 'changed planting')


def check(base):
    shots = ['Play', 'Rim', 'Approach', 'Channel', 'Across', 'Lip', 'Ink', 'Second', 'Eddy']
    times = [f'Time{n:02d}' for n in range(24)]
    paired_views(base, shots, times)
    for label in shots:
        old, new = (frame(base, side, label) for side in ('before', 'after'))
        diff = abs(new-old)
        added = wet_leaf(new) & ~wet_leaf(old) & (diff.max(axis=2) > 16)
        print(f'{label} warm gain={added.sum()} mean RGB change={diff.mean():.3f}')
        require(min(old.std(), new.std()) > 6, label+' blank')
        if label in ('Ink', 'Second'):
            require(diff.mean() < .45 and added.sum() < 100, label+' unintended changes')
        elif label == 'Play':
            require(diff.mean() < .65 and diff[-110:].mean() < .45, 'route or HUD')
        elif label == 'Eddy':
            require(added.sum() > 7500, 'missing fan pair')
        else:
            require(added.sum() > 120, label+' missing wet leaves')
    paths = np.array([track(frame(base, 'before', name), frame(base, 'after', name)) for name in times])
    for i, path in enumerate(paths.transpose(1, 0, 2)):
        steps = np.linalg.norm(np.diff(path[:, :2], axis=0), axis=1)
        travel = np.linalg.norm(path[-1, :2]-path[0, :2])
        contact, down, up = path[:, 3:].mean(axis=0)
        print(f'leaf {i+1} net={travel:.1f}px largest step={steps.max():.1f}px '
              f'contact={contact:.2f} downstream={down:.2f} upstream={up:.2f}')
        require(travel > 40 and steps.max() < 15, 'frozen or jumping fan')
        require(path[:, 2].min() > .85*path[:, 2].max(), 'flickering blade')
        require(contact > 1.5 and down > 1.25 and down > 2*up, 'missing water contact or wake')
    require(np.linalg.norm(np.diff(paths[:, :, :2], axis=0).mean(axis=0)[0] -
                           np.diff(paths[:, :, :2], axis=0).mean(axis=0)[1]) > 1., 'locked motion')
    print('Piaoxing OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('base', type=Path)
    check(parser.parse_args().base)

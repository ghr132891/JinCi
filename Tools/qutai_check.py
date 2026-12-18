"""Gate channel vegetation, matched Mac captures at 1400 x 850."""
from pathlib import Path
import argparse
import re

import numpy as np
from PIL import Image
from check_playtest import inspect_channels, inspect_garden, inspect_quming, inspect_paving, inspect_fan_range, require


def frame(base, side, label):
    path = base/side/'Saved/Screenshots/MacEditor'/f'Moss{label}.png'
    with Image.open(path) as im:
        require(im.size == (1400, 850), str(path))
        return np.asarray(im.convert('RGB'), dtype=np.int16)


def bank_batches(side, log):
    rows = re.findall(r'JC_BED_CHECK walk (\d+) verts=(\d+) indices=(\d+) hash=(\w+) (centre=.*? collision=0)', log)
    require([int(r[0]) for r in rows] == list(range(40)), side+' incomplete garden')
    require('JC_LUOXING_CHECK contacts=480 invalid=0' in log, side+' dry leaves')
    require('JC_YANJIE_WIND pinned=170 vertices=9486' in log, side+' seed heads')
    require('JC_QINGLU_CHECK moving=' in log and 'moss=42512 invalid=0' in log, side+' foliage geometry')
    return rows


def blade_pixels(photo):
    r, g, b = photo.transpose(2, 0, 1)
    return (g > b+12) & (g > r+5)


def tip_metrics(photo):
    # At West the curved outer blade crosses a bright slab. Require a path
    # across the arc, not just one green pixel somewhere in each column.
    r, g, b = photo[368:398, 598:646].transpose(2, 0, 1)
    blade = (r < 181) & (g > b + 15)
    reachable = blade[:, 0]
    for column in blade.T[1:]:
        # A steep part of this blade advances up to two rows per column.
        previous = np.pad(reachable, 2)
        reachable = column & np.logical_or.reduce([previous[i:i+len(column)] for i in range(5)])
    return reachable.any(), (~blade.any(axis=0)).sum(), blade.sum()


def inspect_tips(base, tips):
    for side in ('before', 'after'):
        results, patches = [], set()
        for name in tips:
            photo = frame(base, side, name)
            patches.add(photo[310:427, 540:669, 0].tobytes())
            results.append(tip_metrics(photo))
        require(len(patches) == len(tips), side+' repeated west-bank image')
        paths, gaps, areas = np.array(results).T
        print(f'{side} tip paths={paths.sum()}/{len(tips)} empty columns={gaps.mean():.2f} '
              f'blade pixels={areas.min()}..{areas.max()}')
        if side == 'before':
            require(gaps.mean() > 5 and paths.sum() < len(tips)/2, 'missing reference gap')
        else:
            require(paths.all(), 'broken blade at west bank')
            require(areas.min() > 100 and areas.max() < 225, 'blade too thin or thick')


def check(base, qucao=False, yeshao=False):
    qucao = qucao or yeshao
    shots = 'Play Walk Ripple West Root Edge East Five Nine Shade Breeze'.split()
    samples = [f'Wind{i:02}' for i in range(12)]
    tips = [f'Tip{i:02}' for i in range(24)] if yeshao else []
    cameras, batches = [], []
    for side in ('before', 'after'):
        log = (base/(side+'.log')).read_text()
        flag = '-JinCiOldYeshao' if yeshao else '-JinCiOldQucao' if qucao else '-JinCiOldQutai'
        stamp = 'JC_YESHAO_END frames=47' if yeshao else 'JC_QUTAI_END frames=23'
        require(stamp in log and (flag in log) == (side == 'before'), side)
        if yeshao:
            numbers = re.findall(r'\[\s*(\d+)\]LogTemp: Display: JC_QUTAI_VIEW shot=Tip', log)
            require('-JinCiYeshaoStudy' in log and '-benchmark' in log and '-fps=30 ' in log and
                    list(map(int, numbers)) == list(range(597, 667, 3)), side+' tip interval')
        require('LogExit: Exiting.' in log and not re.search(
            r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|missing usage flag',
            log), side+' process')
        inspect_channels(side, log, quying=not qucao, chengli=qucao, piaoxing=qucao)
        inspect_quming(side, log)
        if qucao:
            inspect_paving(side, log, chentong=True, qushi=True, runpo=True)
            inspect_fan_range(side, log)
            batches.append(bank_batches(side, log))
        inspect_garden(side, log, ('walk',), jianshi=True, taihen=True, yanjie=True,
                       suifeng=True, qutai=qucao or side == 'after', yuantai=False,
                       shuxing=qucao, xingye=qucao, luoxing=qucao,
                       qucao=yeshao or (qucao and side == 'after'), yeshao=yeshao and side == 'after')
        require(log.count('JC_TAIGEN trees=20 faces=29760 invalid=0') == 1, side+' tree roots')
        pieces = 4386 if qucao else 4400
        require(log.count(f'JC_TEMPLE_WALK pieces={pieces} supports=136 ready=1') == 1, side+' supports')
        require(log.count('JC_QINGLU beds=41 blades=3010 batches=10 material=M_YejuLeaf') == 1, side+' leaf material')
        require(re.findall(r'JC_QUTAI_VIEW shot=(\w+)', log) == shots+samples+tips, side+' frames')
        cameras.append(re.findall(r'JC_ART_CAMERA eye=[^\r\n]+', log))
    require(len(cameras[0]) == (10 if yeshao else 9) and cameras[0] == cameras[1], 'unmatched camera transforms')
    if yeshao:
        require(cameras[0][1] == cameras[0][-1], 'tip lens does not match west bank')
        inspect_tips(base, tips)
    if qucao:
        for i, (a, b) in enumerate(zip(*batches)):
            if i in (0, 12):
                # Each side contains 66 tufts, plus 48 pockets with 12 low leaves each.
                if yeshao:
                    rows = -(66*(5*4+6) + 48*12)
                    ends = 0
                else:
                    rows = 66*(11*12 + 6*10 - 72) + 48*12*2
                    ends = 66*6*2
                require(int(b[1])-int(a[1]) == rows*3+ends and int(b[2])-int(a[2]) == rows*12,
                        'blade topology')
                require(a[3] != b[3] and a[4] == b[4], 'bank hash or bounds')
            else:
                require(a == b, f'planting changed outside bank {i}')
    for shot in shots:
        old, new = [frame(base, side, shot) for side in ('before', 'after')]
        diff = abs(new-old).mean(axis=2)
        changed = int((diff > 12).sum())
        print(shot, changed, f'mean={diff.mean():.3f}')
        if shot in ('Play', 'Walk'):
            # These are the ordinary arrival and turn. The plants should be
            # peripheral and the character, title and quest prompt undisturbed.
            require(changed < 12000 and diff[:114].mean() < 2, shot+' changed framing')
        elif yeshao:
            # A fold change affects far fewer pixels than replacing the tuft.
            # Require it on foliage, not the larger adjacent area of moving water.
            previous, current = blade_pixels(old), blade_pixels(new)
            leaves = (diff > 12) & (previous | current)
            require(leaves.sum() > max(300, .25*changed), shot+' changes not on foliage')
            require(previous.sum() < current.sum() < 1.4*previous.sum(), shot+' footprint')
            if shot == 'Ripple':
                require(leaves[140:340, :150].sum() > 60 and leaves[140:340, 550:].sum() > 60,
                        'missing one side of channel')
                require(diff[340:760, 350:920].mean() < .25, 'changed open water')
        else:
            require(changed > 2500, shot+' no vegetation difference')
    for side in ('before', 'after'):
        # Sample the central tuft, its foot and a stone away from the water.
        # Temporal AA can move edge pixels slightly even on static geometry.
        data = np.stack([frame(base, side, label).mean(axis=2, dtype=np.float32) for label in samples])
        variation = np.ptp(data, axis=0)
        canopy = variation[321:472, 377:672]
        foot = variation[479:526, 441:617]
        paving = variation[603:704, 407:594]
        print(f'{side} leaf={canopy.mean():.2f} root={foot.mean():.2f} stone={paving.mean():.2f}')
        require(paving.mean() < 3 and foot.mean() < 5, side+' unstable contact')
        require(canopy.mean() > 2*foot.mean() and (canopy > 12).mean() > .06, side+' missing wind response')
    print('Yeshao OK' if yeshao else 'Qucao OK' if qucao else 'Qutai OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('base', type=Path)
    version = parser.add_mutually_exclusive_group()
    version.add_argument('--yeshao', action='store_true', help='Check tip continuity against 1.176')
    version.add_argument('--qucao', action='store_true', help='Compare the curved bank blades to 1.175')
    args = parser.parse_args()
    check(args.base, args.qucao, args.yeshao)

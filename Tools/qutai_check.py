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


def check(base, qucao=False):
    shots = 'Play Walk Ripple West Root Edge East Five Nine Shade Breeze'.split()
    samples = [f'Wind{i:02}' for i in range(12)]
    cameras, batches = [], []
    for side in ('before', 'after'):
        log = (base/(side+'.log')).read_text()
        flag = '-JinCiOldQucao' if qucao else '-JinCiOldQutai'
        require('JC_QUTAI_END frames=23' in log and (flag in log) == (side == 'before'), side)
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
                       shuxing=qucao, xingye=qucao, luoxing=qucao, qucao=qucao and side == 'after')
        require(log.count('JC_TAIGEN trees=20 faces=29760 invalid=0') == 1, side+' tree roots')
        pieces = 4386 if qucao else 4400
        require(log.count(f'JC_TEMPLE_WALK pieces={pieces} supports=136 ready=1') == 1, side+' supports')
        require(log.count('JC_QINGLU beds=41 blades=3010 batches=10 material=M_YejuLeaf') == 1, side+' leaf material')
        require(re.findall(r'JC_QUTAI_VIEW shot=(\w+)', log) == shots+samples, side+' frames')
        cameras.append(re.findall(r'JC_ART_CAMERA eye=[^\r\n]+', log))
    require(len(cameras[0]) == 9 and cameras[0] == cameras[1], 'unmatched camera transforms')
    if qucao:
        for i, (a, b) in enumerate(zip(*batches)):
            if i in (0, 12):
                # Each side contains 66 tufts, plus 48 pockets with 12 low leaves each.
                rows = 66*(11*12 + 6*10 - 72) + 48*12*2
                require(int(b[1])-int(a[1]) == rows*3+66*6*2 and int(b[2])-int(a[2]) == rows*12,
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
    print('Qucao OK' if qucao else 'Qutai OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('base', type=Path)
    parser.add_argument('--qucao', action='store_true', help='Compare the curved bank blades to 1.175')
    args = parser.parse_args()
    check(args.base, args.qucao)

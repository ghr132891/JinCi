"""Gate channel vegetation, matched Mac captures at 1400 x 850."""
from pathlib import Path
import argparse
import re

import numpy as np
from PIL import Image
from check_playtest import inspect_channels, inspect_garden, inspect_quming, require


def frame(base, side, label):
    path = base/side/'Saved/Screenshots/MacEditor'/f'Moss{label}.png'
    with Image.open(path) as im:
        require(im.size == (1400, 850), str(path))
        return np.asarray(im.convert('RGB'), dtype=np.int16)


def check(base):
    shots = 'Play Walk Ripple West Root Edge East Five Nine Shade Breeze'.split()
    samples = [f'Wind{i:02}' for i in range(12)]
    cameras = []
    for side in ('before', 'after'):
        log = (base/(side+'.log')).read_text()
        require('JC_QUTAI_END frames=23' in log and ('-JinCiOldQutai' in log) == (side == 'before'), side)
        inspect_channels(side, log, quying=True)
        inspect_quming(side, log)
        inspect_garden(side, log, ('walk',), jianshi=True, taihen=True, yanjie=True,
                       suifeng=True, qutai=side == 'after')
        require(log.count('JC_TAIGEN trees=20 faces=29760 invalid=0') == 1, side+' tree roots')
        require(log.count('JC_TEMPLE_WALK pieces=4400 supports=136 ready=1') == 1, side+' supports')
        require(log.count('JC_QINGLU beds=41 blades=3010 batches=10 material=M_YejuLeaf') == 1, side+' leaf material')
        require(re.findall(r'JC_QUTAI_VIEW shot=(\w+)', log) == shots+samples, side+' frames')
        cameras.append(re.findall(r'JC_ART_CAMERA eye=[^\r\n]+', log))
    require(len(cameras[0]) == 9 and cameras[0] == cameras[1], 'unmatched camera transforms')
    for shot in shots:
        old, new = [frame(base, side, shot) for side in ('before', 'after')]
        diff = abs(new-old).mean(axis=2)
        changed = int((diff > 12).sum())
        if shot in ('Play', 'Walk'):
            # These are the ordinary arrival and turn. The plants should be
            # peripheral and the character, title and quest prompt undisturbed.
            require(changed < 12000 and diff[:114].mean() < 2, shot+' changed framing')
        else:
            require(changed > 2500, shot+' no vegetation difference')
        print(shot, changed)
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
    print('Qutai OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('base', type=Path)
    check(parser.parse_args().base)

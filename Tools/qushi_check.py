"""Compare segmented coping against the continuous banks at the gate."""
import argparse
from pathlib import Path
import re

import numpy as np
from check_playtest import inspect_channels, inspect_paving, inspect_quming, require
from quying_check import frame


def check(base):
    shots = 'Play Side Gauge Lamp Pair Five Nine East Bank Ripple Joint Turn Inlay Sun Road Lip Rush Crest Sill'.split()
    cameras = []
    for side in ('before', 'after'):
        log = (base/(side+'.log')).read_text()
        require(('-JinCiOldQushi' in log) == (side == 'before'), side+' edition')
        require('-JinCiVerifyBeds' in log and 'JC_QUSHI_END frames=19' in log, side+' capture')
        require('LogExit: Exiting.' in log and 'JC_FAIL' not in log, side+' process')
        inspect_channels(side, log, chengli=True)
        inspect_quming(side, log)
        inspect_paving(side, log, chentong=True, qushi=side == 'after')
        blocks = 4400 - 2*4 - 2*3
        for line in (f'JC_TEMPLE_WALK pieces={blocks} supports=136 ready=1',
                     'JC_WENJIN part=rim count=2 material=M_WenjinBrass collision=0',
                     'JC_QUTAI beds=96 tufts=132 grains=144 triangles=75936'):
            require(log.count(line) == 1, side+' '+line)
        require(re.findall(r'JC_QUYING_VIEW shot=(\w+)', log) == shots, side+' labels')
        cameras.append(re.findall(r'JC_ART_CAMERA eye=[^\r\n]+', log))
    require(len(cameras[0]) == 18 and cameras[0] == cameras[1], 'camera mismatch')
    for shot in shots:
        prior, current = [frame(base, side, shot) for side in ('before', 'after')]
        delta = abs(prior-current)
        changed = int((delta.max(axis=2) > 12).sum())
        print(shot, changed)
        require(current.std() > 10, shot+' blank')
        if shot in ('Joint', 'Sun', 'Lip', 'Sill', 'Crest', 'Rush'):
            require(changed > 3000, shot+' missing stone')
        if shot == 'Joint':
            # Reuse the two inlay samples on either side of the joint.
            x = np.r_[180:550, 850:1180]
            y = (718-.445*x).astype(int)[None,:] + np.arange(-4,5)[:,None]
            require(delta[y,x].mean() < 1, 'stone covering copper at joint')
            # Sample the actual cross-cut, excluding the copper and its pins.
            x = np.arange(830, 1130)
            y = (.36*x+187).astype(int)
            def relief(im):
                return im[y-24,x].mean() - im[y-4,x].mean()
            old, new = map(relief, (prior, current))
            print(f'  shoulder minus joint={old:.2f}/{new:.2f}')
            require(new > 10 and new > old+5, 'missing recessed joint')
        if shot == 'Sill':
            x = np.arange(926, 1210)
            y = (.83*x-340).astype(int)[None,:] + np.arange(-5,6)[:,None]
            require(delta[y,x].mean() < 1, 'stone covering copper at end')
            # Keep the existing light band at the waterline from spreading.
            x = np.arange(550, 970)
            y = (.71*x-314).astype(int)[None,:] + np.arange(-60,61)[:,None]
            old, new = [(im[y,x].mean(axis=2) > 130).sum() for im in (prior, current)]
            print(f'  light bank pixels={old}/{new}')
            require(old > 4000 and new < old*1.1, 'wider bright strip along water')
        if shot == 'Play':
            require(changed > 800 and delta[:200].mean() < 1.5, 'missing stone or altered HUD')
            require(delta[220:408, 494:565].mean() < 2, 'gauge changed')
        if shot == 'Inlay':
            require(delta.mean() < 1, 'unrelated road trim changed')
        if shot == 'Pair':
            require(delta[315:670, 280:1090].mean() < 1.5, 'ink or bed changed')
    print('Qushi OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('base', type=Path)
    check(parser.parse_args().base)

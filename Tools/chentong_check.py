"""Matched old and worn trims. The ramp, pavers, clue and channel material must agree."""
import argparse
from pathlib import Path
import re

import numpy as np
from check_playtest import inspect_channels, inspect_paving, inspect_quming, require
from quying_check import frame


def check(base):
    shots = 'Play Side Gauge Lamp Pair Five Nine East Bank Ripple Joint Turn Inlay Sun Road'.split()
    cameras = []
    for side in ('before', 'after'):
        log = (base/(side+'.log')).read_text()
        require(('-JinCiOldChentong' in log) == (side == 'before'), side+' edition')
        require('-JinCiVerifyBeds' in log and 'JC_CHENTONG_END frames=15' in log, side+' capture')
        require('LogExit: Exiting.' in log and 'JC_FAIL' not in log, side+' process')
        inspect_channels(side, log, chengli=True)
        inspect_quming(side, log)
        inspect_paving(side, log, chentong=side == 'after')
        blocks = 4400 if side == 'before' else 4400 - 2*4 - 2*3
        for line in (f'JC_TEMPLE_WALK pieces={blocks} supports=136 ready=1',
                     'JC_WENJIN part=rim count=2 material=M_WenjinBrass collision=0',
                     'JC_QUTAI beds=96 tufts=132 grains=144 triangles=75936'):
            require(log.count(line) == 1, side+' '+line)
        require(re.findall(r'JC_QUYING_VIEW shot=(\w+)', log) == shots, side+' labels')
        cameras.append(re.findall(r'JC_ART_CAMERA eye=[^\r\n]+', log))
    require(len(cameras[0]) == 14 and cameras[0] == cameras[1], 'camera mismatch')
    for shot in shots:
        prior, current = [frame(base, side, shot) for side in ('before', 'after')]
        delta = abs(prior-current)
        changed = int((delta.max(axis=2) > 12).sum())
        print(shot, changed)
        require(current.std() > 10, shot+' blank')
        if shot in ('Joint', 'Sun', 'Inlay', 'Turn', 'Road'):
            require(changed > 3000, shot+' missing trim')
        if shot == 'Joint':
            # Stay inside the common top face, away from the central joint and pins.
            x = np.r_[180:550, 850:1180]
            y = (718-.445*x).astype(int)[None,:] + np.arange(-4,5)[:,None]
            old, new = [im[y,x].mean(axis=2) for im in (prior, current)]
            print(f'  face mean={old.mean():.2f}/{new.mean():.2f} std={old.std():.2f}/{new.std():.2f}')
            require(20 < new.mean() < old.mean()*.82 and new.std() > old.std()+4, 'flat or missing alloy')
        if shot in ('Five', 'Nine'):
            def bright(im):
                r, g, b = im[300:, 500:].transpose(2,0,1)
                return int(((r > 210) & (r-b > 100) & (r-g > 20)).sum())
            old, new = map(bright, (prior, current))
            print(f'  bright amber pixels={old}/{new}')
            require(old > 1500 and new < .40*old, shot+' sustained highlight')
        if shot == 'Play':
            require(changed > 800 and delta[:200].mean() < 1.5, 'missing trim or altered HUD')
            require(delta[220:408, 494:565].mean() < 2, 'gauge changed')
        if shot in ('Side', 'Lamp', 'Ripple'):
            require(delta.mean() < 1.5, shot+' isolated reflection changed')
        if shot == 'Pair':
            require(delta[315:670, 280:1090].mean() < 1.5, 'ink or bed changed')
    print('Chentong OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('base', type=Path)
    check(parser.parse_args().base)

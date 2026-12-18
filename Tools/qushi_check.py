"""Compare the gate coping, or keep the coping fixed and compare the exposed slopes."""
import argparse
from pathlib import Path
import re

import numpy as np
from check_playtest import inspect_channels, inspect_paving, inspect_quming, require
from quying_check import frame


def check(base, *, runpo=False):
    edition = 'Runpo' if runpo else 'Qushi'
    shots = 'Play Side Gauge Lamp Pair Five Nine East Bank Ripple Joint Turn Inlay Sun Road Lip Rush Crest Sill'.split()
    cameras = []
    for side in ('before', 'after'):
        log = (base/(side+'.log')).read_text()
        require((f'-JinCiOld{edition}' in log) == (side == 'before'), side+' edition')
        require('-JinCiVerifyBeds' in log and 'JC_QUSHI_END frames=19' in log, side+' capture')
        require('LogExit: Exiting.' in log and 'JC_FAIL' not in log, side+' process')
        inspect_channels(side, log, chengli=True)
        inspect_quming(side, log)
        inspect_paving(side, log, chentong=True, qushi=runpo or side == 'after',
                       runpo=runpo and side == 'after')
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
            if runpo:
                require(old > 10 and abs(new-old) < 1, 'slope changed recessed joint')
            else:
                require(new > 10 and new > old+5, 'missing recessed joint')
        if runpo and shot == 'Lip':
            # Backlit slope below the cap. Retain texture and avoid crushing blacks.
            x = np.arange(120, 1080)
            y = (.14*x+545).astype(int)[None,:] + np.arange(60,141)[:,None]
            old, new = [im[y,x].mean(axis=2) for im in (prior, current)]
            print(f'  wet slope={old.mean():.2f}/{new.mean():.2f} std={old.std():.2f}/{new.std():.2f}')
            require(15 < new.mean() < .85*old.mean() and new.std() > 3, 'flat or missing wet slope')
        if shot == 'Sill':
            x = np.arange(926, 1210)
            y = (.83*x-340).astype(int)[None,:] + np.arange(-5,6)[:,None]
            require(delta[y,x].mean() < 1, 'stone covering copper at end')
            # Keep the existing light band at the waterline from spreading.
            x = np.arange(550, 970)
            y = (.71*x-314).astype(int)[None,:] + np.arange(-60,61)[:,None]
            old, new = [(im[y,x].mean(axis=2) > 130).sum() for im in (prior, current)]
            print(f'  light bank pixels={old}/{new}')
            if runpo:
                require(old > 4000 and new < old*.1, 'continuous light strip along water')
                require(delta[50:228,956:1300].mean() < 1, 'open water changed')
            else:
                require(old > 4000 and new < old*1.1, 'wider bright strip along water')
        if shot == 'Play':
            require(changed > 800 and delta[:200].mean() < 1.5, 'missing stone or altered HUD')
            require(delta[220:408, 494:565].mean() < 2, 'gauge changed')
            if runpo:
                # Sample each of the two visible counterflow marks against adjacent water.
                for x, y in ((1000, 524), (1140, 544)):
                    def contrast(im):
                        return im[y-12:y-8,x-3:x+3].mean() - im[y:y+4,x-3:x+3].mean()
                    old, new = map(contrast, (prior, current))
                    print(f'  ink at x={x} contrast={old:.2f}/{new:.2f}')
                    require(new > 12 and abs(old-new) < 2, 'player lost an ink mark')
        if shot == 'Inlay':
            require(delta.mean() < 1, 'unrelated road trim changed')
        if runpo and shot in ('Five', 'Nine'):
            # Same foreground samples as the original Chengli water study.
            box = np.s_[565:698, 412:625] if shot == 'Five' else np.s_[671:794, 182:470]
            def ink_span(im):
                low, high = np.percentile(im[box].mean(axis=2), [10, 85])
                return high-low
            old, new = map(ink_span, (prior, current))
            print(f'  ink span={old:.2f}/{new:.2f}')
            require(new > 8 and abs(new-old) < 2, shot+' ink changed')
        if runpo and shot == 'Lamp':
            lamp = current[405:461,670:771]
            warmth = (lamp[:,:,0]-lamp[:,:,2]).mean()
            depth = current[202:264,104:480].mean()-current[547:694,104:480].mean()
            print(f'  lamp warmth={warmth:.2f} shallow minus deep={depth:.2f}')
            require(warmth > 26 and depth > 4, 'lost warm reflection or depth gradient')
        if shot == 'Pair':
            require(delta[315:670, 280:1090].mean() < 1.5, 'ink or bed changed')
    print(edition, 'OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('base', type=Path)
    parser.add_argument('--runpo', action='store_true', help='compare exposed slopes with segmented coping')
    args = parser.parse_args()
    check(args.base, runpo=args.runpo)

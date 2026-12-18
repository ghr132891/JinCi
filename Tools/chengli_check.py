"""Matched gate water shots, 1400 x 850 on Mac Metal. Check signal against old water."""
import argparse
from pathlib import Path
import re

import numpy as np
from check_playtest import inspect_channels, inspect_quming, require
from quying_check import frame, movement


def measures(image):
    # First channel looking obliquely down. Two disjoint unmarked regions and
    # the ink in the foreground. Use a short spatial lag for submerged relief.
    gray = image.mean(axis=2, dtype=np.float32)
    clean = gray[320:500, 180:735]
    clear = image[320:500, 180:735]
    bottom = gray[660:800, 320:1000]
    ink = gray[540:610, 220:480]
    relief = np.mean([abs(a[:, 8:] - a[:, :-8]).mean() for a in (clean, bottom)])
    return relief, clean.mean()-ink.mean(), clear[:, :, 1].mean()-clear[:, :, 0].mean()


def check(base):
    shots = 'Play Side Gauge Lamp Pair Five Nine East Bank Ripple'.split()
    times = [f'Time{i:02}' for i in range(24)]
    cameras = []
    for side in ('before', 'after'):
        log = (base/(side+'.log')).read_text()
        require(('JinCiOldChengli' in log) == (side == 'before'), side+' wrong edition')
        require('JC_QUYING_END frames=34' in log and 'LogExit: Exiting.' in log, side+' incomplete')
        inspect_channels(side, log, quying=side == 'before', chengli=side == 'after')
        inspect_quming(side, log)
        for stamp in ('JC_TAIGEN_ANCHORS materials=3', 'JC_TEMPLE_WALK pieces=4400 supports=136 ready=1',
                      'JC_QUTAI beds=96 tufts=132 grains=144 triangles=75936'):
            require(log.count(stamp) == 1, side+' '+stamp)
        require('JC_YUANTAI ' not in log, side+' unexpected experimental ground')
        require(re.findall(r'JC_QUYING_VIEW shot=(\w+)', log) == shots+times, side+' frames')
        cameras.append(re.findall(r'JC_ART_CAMERA eye=[^\r\n]+', log))
    require(len(cameras[0]) == 9 and cameras[0] == cameras[1], 'camera transforms changed')
    for shot in shots:
        old, new = [frame(base, side, shot) for side in ('before', 'after')]
        changed = int((abs(new-old).max(axis=2) > 8).sum())
        require(changed > 1000, shot+' missing material change')
        print(shot, changed)
        if shot == 'Pair':
            prior, now = measures(old), measures(new)
            for label, a, b in zip(('bed relief', 'ink contrast', 'green minus red'), prior, now):
                print(f'  {label}: {a:.3f} -> {b:.3f}')
            require(now[0] > 1.08*prior[0] and now[2] > prior[2]+3, 'bed relief or colour missing')
            require(now[1] > .83*prior[1], 'lost ink contrast')
        if shot in ('Five', 'Nine'):
            # A nearby mark and adjacent water, away from the paving and bank shadow.
            box = np.s_[565:698, 412:625] if shot == 'Five' else np.s_[671:794, 182:470]
            contrast = []
            for im in (old, new):
                low, high = np.percentile(im[box].mean(axis=2), [10, 85])
                contrast.append(high-low)
            print(f'  foreground ink span: {contrast[0]:.3f} -> {contrast[1]:.3f}')
            require(contrast[1] > max(8., .78*contrast[0]), shot+' faded ink')
        if shot == 'Lamp':
            for im in (old, new):
                warm = im[405:461, 670:771]
                shore = im[202:264, 104:480]
                centre = im[547:694, 104:480]
                strength = (warm[:, :, 0]-warm[:, :, 2]).mean()
                print(f'  lamp warmth={strength:.2f} shore={shore.mean():.2f} centre={centre.mean():.2f}')
                require(shore.mean() > centre.mean()+4, 'shallow bank flattened')
                require(strength > 26, 'lamp reflection lost')
        if shot == 'Play':
            require(abs(new[:200]-old[:200]).mean() < 1.5, 'unexpected change above water')
    a, b = [movement(base, side, times) for side in ('before', 'after')]
    require(abs(a[0]-b[0]) < 10 and .55*a[1] < b[1] < 1.25*a[1], 'lost motion or exposure drift')
    require(b[2] <= a[2]+.02 and b[3] <= a[3]+4, 'unstable wall reflection')
    print('Chengli OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('base', type=Path)
    check(parser.parse_args().base)

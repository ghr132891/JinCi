"""Compare both UE runs. Fixed 1400 x 850 Mac views and 100 ms samples."""
from pathlib import Path
import argparse
import re

import numpy as np
from PIL import Image
from check_playtest import inspect_channels, inspect_quming, require


def frame(base, side, label):
    path = base/side/'Saved/Screenshots/MacEditor'/f'Flow{label}.png'
    with Image.open(path) as im:
        require(im.size == (1400, 850), str(path))
        return np.asarray(im.convert('RGB'), dtype=np.int16)


def movement(base, side, samples):
    # Exclude the grass, wall, banks and journal. Compare the same reflected
    # roof band across time. A frozen surface must fail the lower bound.
    tiles = []
    for label in samples:
        image = frame(base, side, label)
        tiles.append(image[406:630, 320:1240].mean(axis=2, dtype=np.float32))
    data = np.stack(tiles)
    delta = abs(np.diff(data, axis=0))
    jumps = (delta >= 12).mean()
    p99 = np.percentile(delta, 99)
    print(f'{side} mean={data.mean():.2f} step={delta.mean():.2f} p99={p99:.2f} jumps={jumps:.2%}')
    require(np.all(delta.mean(axis=(1, 2)) > .3), side+' still water')
    return data.mean(), delta.mean(), jumps, p99


def check(base):
    shots = 'Play Side Gauge Lamp Pair Five Nine East Bank Ripple'.split()
    times = [f'Time{i:02}' for i in range(24)]
    cameras, pieces = [], []
    for side in ('before', 'after'):
        log = (base/(side+'.log')).read_text()
        require('JC_QUYING_END frames=34' in log and ('-JinCiOldQuying' in log) == (side == 'before'), side)
        inspect_channels(side, log, quying=side == 'after')
        inspect_quming(side, log)
        walk = re.findall(r'JC_TEMPLE_WALK pieces=(\d+) supports=136 ready=1', log)
        require(len(walk) == 1, side+' walk')
        require(log.count('JC_TAIGEN_ANCHORS materials=3') == 1, side+' tree alignment')
        pieces.append(int(walk[0]))
        require(re.findall(r'JC_QUYING_VIEW shot=(\w+)', log) == shots+times, side+' frames')
        cameras.append(re.findall(r'JC_ART_CAMERA eye=[^\r\n]+', log))
    require(pieces[1]-pieces[0] == 6, 'missing channel end closures')
    require(len(cameras[0]) == 9 and cameras[0] == cameras[1], 'unmatched views')
    for shot in shots:
        old, new = [frame(base, side, shot) for side in ('before', 'after')]
        diff = (new-old).mean(axis=2)
        changed = int((abs(diff) > 4).sum())
        require(changed > 1000, shot+' no water change')
        if shot == 'Lamp':
            warmth = (new-old)[405:461, 670:771]
            require((warmth[:, :, 0]-warmth[:, :, 2]).mean() > 17, 'missing lamp light')
        if shot == 'Gauge':
            require(diff[324:609, 608:680].mean() < -7, 'missing stone shaft')
            require(diff[365:424, 274:373].mean() < -8, 'missing lectern')
        if shot == 'Ripple':
            seam = diff[178:184, 195:415]
            require(seam.mean() < -25, 'daylight under plinth')
        print(shot, changed)
    old, new = [movement(base, side, times) for side in ('before', 'after')]
    require(abs(old[0]-new[0]) < 4 and .25*old[1] < new[1] < .92*old[1], 'lost motion or exposure drift')
    require(new[2] < .72*old[2] and new[3] < .8*old[3], 'unfiltered reflection jumps')
    print('Quying OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('base', type=Path)
    check(parser.parse_args().base)

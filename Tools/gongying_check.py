"""Evaluate the visible pond-to-film handoff at the southeast stair foot."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image
from check_playtest import require
from shuye_check import shots


def image(base,side,index):
    path=base/side/'Saved/Qianhen/after'/f'Qianhen_{index:04d}.png'
    with Image.open(path) as im:
        return np.asarray(im.convert('RGB'),dtype=np.int16)


def change(a,b):
    # The bottom 550 rows include the wet floor and exclude most dry masonry.
    delta=np.abs(a[250:]-b[250:]).max(axis=2)
    return float(delta.mean()),float((delta>=15).mean())


def check(base):
    shots(base,'Qianhen')
    before,after='before','after'
    # Tie the transition to the two frames straddling the physical -700 cm bed.
    log=(base/'after.log').read_text()
    levels=[float(z) for z in re.findall(r'JC_QIANHEN_VIEW frame=\d+ shot=2 tide=([-\d.]+)',log)]
    crossing=180+next(i for i,z in enumerate(levels) if z<=-700)
    require(crossing==205 and levels[24]>-700,'Unexpected water timing')
    prior=image(base,before,crossing-1)
    current=image(base,after,crossing-1)
    require(change(prior,current)[1]<.002,'Deep water changed before the bed was exposed')
    old=change(prior,image(base,before,crossing))
    values=[]
    for i in range(crossing,crossing+15):
        following=image(base,after,i)
        values.append(change(current,following))
        current=following
    peak=tuple(max(row[k] for row in values) for k in (0,1))
    # Compare the exposed arch mouth after the film has drained.
    def mouth(side):
        return image(base,side,269)[277:427,368:628].mean()
    dim=mouth(before)-mouth(after)
    print(f'crossing={crossing} baseline={old} new={values[0]} peak={peak} arch_delta={dim:.2f}')
    require(peak[0]<old[0] and peak[1]<old[1],'Sheet transition exceeds the earlier single-frame change')
    require(2<dim<20,'Check arch occlusion and visible runnel')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('label')
    args=parser.parse_args()
    require(re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}',args.label),'Invalid label')
    check(Path('Saved/Gongying')/args.label)

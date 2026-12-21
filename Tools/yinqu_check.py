"""Inspect two 1400 x 850 JinCi_Gallery screenshots taken by the same proof route."""
import argparse
import numpy as np
from PIL import Image


def read(path):
    with Image.open(path) as image:
        if image.size!=(1400,850):
            raise ValueError(f'{path}: expected 1400 x 850')
        return np.asarray(image.convert('RGB'),dtype=np.float32)


def compare(before,after):
    # Water only, away from enemies, the steps, floor lamps and marker rings.
    for label,x,y,w,h in [('left',357,390,166,74),('right',775,386,192,80)]:
        old,new=[image[y:y+h,x:x+w] for image in (before,after)]
        delta=np.abs(new-old).mean()
        def levels(patch):
            return np.percentile(patch.mean(axis=2),[5,50,95]).round(2)
        print(label,'RGB mean P05/50/95',levels(old),'->',levels(new),'MAD',round(float(delta),2))
        if delta<1 or np.mean(np.max(new,axis=2)>=250)>.01:
            raise ValueError(f'{label}: no visible change or excessive clipping')
    # Check that the room remains aligned. Never use the moving lantern glows
    # as the sole control for changes in exposure.
    for label,x,y,w,h in [('masonry',391,81,117,158),('objective',1021,39,283,39)]:
        old,new=[image[y:y+h,x:x+w] for image in (before,after)]
        delta=np.abs(new-old).mean()
        print(label,'MAD',round(float(delta),2))
        if delta>5:
            raise ValueError(f'{label}: check framing and exposure')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    args=parser.parse_args()
    compare(read(args.before),read(args.after))

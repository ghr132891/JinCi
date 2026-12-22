"""Compare the same retreat through a wing with and without the sight mask."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image

from check_playtest import require
from chuishou_check import inspect, route
from guilian_check import timing


def views(base):
    before,after=[route(base,n,sight=True) for n in ('before','after')]
    require(np.allclose(before,after,rtol=0.,atol=.01),'wing changes gameplay')
    folders=[base/n/'Saved/Guilian' for n in ('before','after')]
    for folder in folders:
        require(sorted(p.name for p in folder.glob('Guilian_*.png'))==
                [f'Guilian_{i:04d}.png' for i in range(480)],'incomplete capture')

    def frame(folder,i):
        with Image.open(folder/f'Guilian_{i:04d}.png') as p:
            require(p.size==(1280,800),'resolution')
            return np.asarray(p.convert('RGB'),np.int16)[150:678]

    for i in (8,87,161,225,254,293,326,335,341,343,345,348,351,355,360,370,388,450,476):
        a,b=[frame(folder,i) for folder in folders]
        delta=abs(a-b).max(axis=2)>12
        core=delta[170:504,432:601].sum()
        outside=delta[:,:337].sum()+delta[:,705:].sum()
        print(i,'scene',delta.sum(),'centre',core,'sides',outside)
        if i in (341,343,345,348,351):
            require(core>8500 and outside<1200,'lost sight line or whole flyer hidden')
        if i in (87,161,293,326,335,370,388,476):
            require(delta.sum()<1750,'change away from foreground crossing')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=['views','keys','timing'])
    args=parser.parse_args()
    if args.mode=='keys':
        route(args.base,'keys',sight=True)
    elif args.mode=='views':
        views(args.base)
    else:
        for name in ('Base01','New02','New03','Base04'):
            inspect(args.base,name,sight=True)
        timing(args.base,keep_lotus=True,point='wing')

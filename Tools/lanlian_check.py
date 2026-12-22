"""Review the drained crossing from approach to all three departures."""
import argparse
from pathlib import Path
import re
import numpy as np
from PIL import Image

from check_playtest import require
from guilian_check import archive, read, timing


def inspect(base,name):
    log=read(base,name,True)
    active=name not in ('before','Base01','Base04')
    require(('-JinCiOldLanlian' in log)!=active,'wrong rail variant')
    caps=re.findall(r'JC_LANLIAN tris=(\d+) invalid=0 collision=0 shadow=0 max=123\.30',log)
    require(log.count('JC_LANLIAN tris=')==len(caps)==int(active),'rail section or bounds')
    if active:
        require(40000<=int(caps[0])<=60000,'rail budget')
    return log


def run(base,name):
    log=inspect(base,name)
    active=name!='before'
    require('JC_GUILIAN_END frames=540 rest=1' in log and log.count('JC_GUILIAN_REST ')==1,
            'missing finish or checkpoint repeated')
    require(('-JinCiLanlianKeys' in log)==(name=='keys'),'wrong capture mode')
    require(('JC_LANLIAN_TIDE z=-830.00 hidden=0' in log)==active,'tide visibility')
    data=np.asarray(re.findall(
        r'JC_GUILIAN_FRAME i=(\d+) x=([-.\d]+) y=([-.\d]+) z=([-.\d]+) rest=(\d) light=([-.\d]+) shown=(\d)',log),float)
    route=np.asarray(re.findall(
        r'JC_LANLIAN_RUN frame=(\d+) floor=(\d) yaw=([-.\d]+) keys=(-?\d+),(-?\d+),(-?\d+) fork=(\d) visible=(\d)',log),float)
    for frames in (data,route):
        require(len(frames)==540 and np.isfinite(frames).all() and
                np.array_equal(frames[:,0],np.arange(540)),'missing or unordered samples')
    require(np.all(route[:,1]==1) and np.all(route[:,7]==int(active)) and np.all(data[:,6]==1),
            'lost ground, cap visibility or lotus')
    require(np.all(data[:44,4]==0) and np.all(data[54:,4]==1) and np.all(data[74:,5]==1),
            'checkpoint activation')
    require(np.max(data[:74,2])>175 and np.allclose(data[80:90,1:4],(0.,0.,107.65),atol=1.),'R return')
    for i,keys in {15:(0,-2,-2),270:(7,5,1),283:(-1,-1,-1),360:(2,0,4),450:(6,4,0),
                   301:(0,6,2),391:(0,6,2),481:(0,6,2)}.items():
        require(route[i,6]==1 and np.array_equal(route[i,3:6],keys),f'fork keys at {i}')
    for i,axis,sign in ((359,1,1),(449,2,-1),(539,2,1)):
        arm=data[i-59:i+1]
        require(route[i,6]==0 and 705.<arm[-1,axis]*sign<725. and
                np.max(abs(arm[:,3-axis]))<1. and np.all(np.diff(arm[:,axis])*sign>=0.)
                and abs(arm[-1,3]-92.15)<1.,f'exit at {i}')
    print(name,'PASS checkpoint, R, camera-relative hints, grounded W/A/D departures')
    return data


def views(base):
    old,new=[run(base,name) for name in ('before','after')]
    require(np.allclose(old,new,atol=.1,rtol=0),'changed travel or activation')
    folders=[base/name/'Saved/Guilian' for name in ('before','after')]
    for folder in folders:
        require(sorted(p.name for p in folder.glob('Guilian_*.png'))==
                [f'Guilian_{i:04d}.png' for i in range(540)],'missing views')

    def frame(folder,i):
        with Image.open(folder/f'Guilian_{i:04d}.png') as im:
            require(im.size==(1280,800),'capture size')
            return np.array(im.convert('RGB'),dtype=np.int16)
    for i in (0,15,44,135,221,270,301,359,391,449,481,539):
        diff=abs(frame(folders[0],i)-frame(folders[1],i)).max(axis=2)>12
        count=diff[140:680].sum()
        require(count>(35000 if i==135 else 1200),f'scene change at {i}')
        if i<90 or i>=270:
            hud=diff[50:138,1175:1243].sum()
            require(hud<35 if i in (0,359,449,539) else hud>100,f'key column at {i}')
        print(i,'changed scene pixels',count)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=['keys','views','archive','timing'])
    args=parser.parse_args()
    if args.mode=='keys':
        run(args.base,'keys')
    elif args.mode=='views':
        views(args.base)
    elif args.mode=='archive':
        for name in ('Write','Resume'):
            inspect(args.base,name)
        archive(args.base)
    else:
        for name in ('Base01','New02','New03','Base04'):
            inspect(args.base,name)
        timing(args.base,keep_lotus=True)

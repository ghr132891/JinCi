"""Validate the south-east masonry and four keyboard escapes at high water."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import require
from nanjian_check import pairs
from shenqing_check import keys as approach
from suimo_check import timing
from yanan_check import sectors
from tairang_check import (BAY,COVE,EAST,ELBOW,FOOT,LAGOON,LOAM,MOSS,PLANK,REED,
                           RETURN,ROOT,SILL,WALL,WINCH,corner,high_water,profile,
                           surface as east,waits,walk)


QUOIN=[f'Quoin_{i:03d}' for i in [24,54,84]+[90+k*120+n for k in range(4) for n in (15,38,52,103)]]


def surface(log,old):
    east(log,False)
    edition(log,old)


def edition(log,old):
    require('-JinCiJiaodunStudy' in log and ('-JinCiOldJiaodun' in log)==old,'corner edition')


def retreat(log,old):
    rows=re.findall(r'JC_JIAODUN_RUN step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) yaw=([-\d.]+) '
                    r'vx=([-\d.]+) vy=([-\d.]+) floor=(\d) warn=(\d) wet=([\d.]+) phase=(\d) hint=\[(.*?)\]',log)
    require([int(r[0]) for r in rows]==list(range(90,570)),'corner traversal count')
    data=np.asarray([r[:-1] for r in rows],float)
    require(np.isfinite(data).all(),'invalid position')
    for k,(sx,sy,angle,side,key) in enumerate(((1,1,45,'后方','W'),(-1,1,45,'左侧','D'),
                                               (-1,-1,135,'左侧','D'),(1,-1,45,'右侧','A'))):
        section=slice(k*120,(k+1)*120)
        step,x,y,z,yaw,vx,vy,floor,warn,wet,phase=data[section].T
        hints=[r[-1] for r in rows[section]]
        require((phase==k%2).all() and not wet.any() and floor[15:].all() and
                (abs(z[15:]-242)<1).all() and (yaw==angle).all(),'phase or support')
        require((sx*x>3000).all() and (sy*y>3000).all() and abs(sx*x[52]-3080)<1 and
                abs(sy*y[52]-3080)<1 and sx*vx[38]<-400 and sy*vy[38]<-400 and
                sx*x[103]>3400 and sy*y[103]>3400,'corner approach or retreat')
        expected='前方深水  ·  入水后 3 秒内离开' if old and k<3 else f'{side}深水  ·  按 {key} 远离水边  ·  入水限 3 秒'
        require(warn[38:53].all() and hints[38]==hints[52]==expected and
                '按 ' not in hints[71] and not warn[103] and not hints[103],f'cue {k} {hints[52]}')
        print('escape',k,hints[52],x[103],y[103])
    return data[:,:7]


def keys(base):
    def route(log,old):
        return np.concatenate((walk(log,False),corner(log,False)[:,:7],retreat(log,old)))
    approach(base,check_wall=surface,extra=route)


def views(base):
    keys(base)
    extra=EAST+PLANK+COVE+BAY+REED+LOAM+FOOT+ROOT+MOSS+WALL+LAGOON+WINCH+RETURN+SILL+ELBOW+QUOIN
    for name,mask in pairs(base,extra=extra):
        cue=int(mask[600:652,340:940].sum())
        centre=int(mask[130:690,370:910].sum())
        print(name,int(mask.sum()),cue,centre)
        if name in QUOIN[:3]:
            require(centre>500,'missing masonry at '+name)
        # Probe the paving-side opening, clear of the bevel and the on-screen cue.
        for shot,x,y in (('Quoin_084',630,352),('Elbow_182',637,683)):
            if name!=shot:
                continue
            with Image.open(base/'after/keys/Saved/Guiting'/(name+'.png')) as image:
                patch=np.asarray(image.convert('L'))[y-8:y+8,x-12:x+12]
            require(np.median(patch)>40 and (patch<18).mean()<.05,'open coping at '+name)
        if name in QUOIN[4:15:4]+QUOIN[5:15:4]:
            require(cue>1000,'missing retreat prompt at '+name)


def measure(base):
    def bank(log,old):
        # East-only profiling starts after the winch sequence.
        edition(log,old)
        sectors(log,False)
    profile(base,check_surface=bank)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','views','timing','profile'))
    args=parser.parse_args()
    if args.mode=='timing':
        timing(args.base,settled=True,check_surface=surface)
        high_water(args.base)
        waits(args.base)
    else:
        {'keys':keys,'views':views,'profile':measure}[args.mode](args.base)
    print('PASS',args.mode)

"""North-east masonry, diagonal approach, camera rotation and escape."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import require
from donggen_check import (BAY,COVE,EAST,ELBOW,FLARE,FOOT,LAGOON,LOAM,MOSS,PLANK,QUOIN,
                           REED,RETURN,ROOT,SILL,WALL,WINCH,approach,corner,high_water,
                           legs,measure,pairs,retreat,sectors,surface as grove,timing,waits,walk)

RIM=[f'Rim_{n:03d}' for n in [27,61]+[70+k*120+j for k in range(3) for j in (15,36,41,51,60,78,103)]]


def edition(log,old):
    require('-JinCiBeidunStudy' in log and ('-JinCiOldBeidun' in log)==old,'north-east edition')


def surface(log,old):
    edition(log,old)
    grove(log,False)
    sectors(log,False)


def diagonal(log,old):
    rows=re.findall(r'JC_BEIDUN_RUN step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) yaw=([-\d.]+) '
                    r'vx=([-\d.]+) vy=([-\d.]+) floor=(\d) warn=(\d) wet=([\d.]+) phase=(\d) hint=\[(.*?)\]',log)
    require([int(r[0]) for r in rows]==list(range(70,430)),'diagonal sample count')
    data=np.asarray([r[:-1] for r in rows],float)
    require(np.isfinite(data).all(),'non-finite diagonal')
    for k,(phase,side,key) in enumerate(((0,'右','A'),(1,'左','D'),(3,'',''))):
        block=slice(120*k,120*(k+1))
        step,x,y,z,yaw,vx,vy,floor,warn,wet,stage=data[block].T
        hints=[r[-1] for r in rows[block]]
        out,along,away,cross=(y,x,vy,vx) if k==1 else (x,y,vx,vy)
        require((stage==phase).all() and floor[15:].all() and (abs(z[15:]-242)<1).all() and
                not wet.any() and (yaw[:54]==(0 if k==1 else 90)).all() and (yaw[54:]==45).all(),
                'ground, phase or turn')
        require(away[36]<-420 and cross[36]>420 and out[44]>3000>out[45] and
                (abs(out[47:67]-2992.50)<.1).all() and not warn[45:67].any() and
                away[78]>590 and (abs(along[47:]-2756.50)<.1).all() and out[103]>3380,
                'approach and escape')
        if phase==3:
            require(not warn[15:].any() and not any(hints[15:]),'drained warning')
        else:
            before=f'{side}侧深水  ·  按 {key} 远离水边  ·  入水限 3 秒'
            after=f'{side}后方深水  ·  按 W+{key} 远离水边  ·  入水限 3 秒'
            require(hints[44]==before and all(hints[i]==('' if old else before if i<54 else after)
                    for i in range(45,67)),'lost or stale retreat key')
            require(hints[78]==f'{side}后方深水  ·  入水后 3 秒内离开' and
                    all('按 ' not in h for h in hints[70:]),'retreat did not cancel key')
        print('diagonal',phase,out[51],hints[51],hints[60],out[103])
    return data[:,:7]


def keys(base):
    def route(log,old):
        return np.concatenate((walk(log,False),corner(log,False)[:,:7],retreat(log,False),
                               legs(log,False),diagonal(log,old)))
    approach(base,check_wall=surface,extra=route)


def views(base):
    keys(base)
    extra=EAST+PLANK+COVE+BAY+REED+LOAM+FOOT+ROOT+MOSS+WALL+LAGOON+WINCH+RETURN+SILL+ELBOW+QUOIN+FLARE+RIM
    for name,mask in pairs(base,extra=extra):
        joint=int(mask[481:534,640:712].sum())
        near=int(mask[140:625,360:920].sum())
        cue=int(mask[600:652,340:940].sum())
        print(name,int(mask.sum()),joint,near,cue)
        if name in ('Rim_027','Rim_061'):
            require(near>1600,'missing return at '+name)
        if name in ('Flare_106','Flare_346'):
            require(joint>100,'missing joint at '+name)
        if name in ('Rim_121','Rim_130','Rim_241','Rim_250'):
            require(cue>1500,'missing warning at '+name)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','views','timing','profile'))
    args=parser.parse_args()
    if args.mode=='timing':
        timing(args.base,settled=True,check_surface=surface)
        high_water(args.base)
        waits(args.base)
    elif args.mode=='profile':
        measure(args.base,bank=edition)
    else:
        {'keys':keys,'views':views}[args.mode](args.base)
    print('PASS',args.mode)

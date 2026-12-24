"""West pond corners, dry footing and keyboard retreat before and after drainage."""
import argparse
from pathlib import Path
import re

import numpy as np

from beipu_check import (BAY,COVE,EAST,ELBOW,FLARE,FOOT,LAGOON,LOAM,MOSS,PLANK,QUOIN,
                          REED,RETURN,RIM,ROOT,RUSH,SILL,WALL,WINCH,approach,corner,diagonal,
                          high_water,legs,pairs,retreat,sectors,surface as bank,timing,waits,walk,
                          route as north)
from check_playtest import require
from donggen_check import planting
from yuyin_check import read_capture_file

JOINT=[f'Joint_{i:03d}' for i in [24,54,84,114]+[120+k*150+j for k in range(4)
       for j in (15,35,48,61,76,90,108,137)]]


def edition(log,old):
    require('-JinCiXidunStudy' in log and ('-JinCiOldXidun' in log)==old and
            '-JinCiOldBeipu' not in log and '-JinCiBeipuStudy' in log,'west bank variant')
    sectors(log,False)


def surface(log,old):
    edition(log,old)
    bank(log,False)


def route(log,old):
    rows=re.findall(r'JC_XIDUN_RUN step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) yaw=([-\d.]+) '
                    r'vx=([-\d.]+) vy=([-\d.]+) floor=(\d) warn=(\d) wet=([\d.]+) phase=(\d) hint=\[(.*?)\]',log)
    require([int(r[0]) for r in rows]==list(range(120,720)),'west route samples')
    data=np.asarray([r[:-1] for r in rows],float)
    require(np.isfinite(data).all(),'west route non-finite')
    for k,phase in enumerate((0,1,3,3)):
        block=slice(150*k,150*(k+1))
        step,x,y,z,yaw,vx,vy,floor,warn,wet,stage=data[block].T
        hints=[r[-1] for r in rows[block]]
        sign=1 if k%2==0 else -1
        side,key=('右','A') if sign==1 else ('左','D')
        require((stage==phase).all() and floor[15:].all() and not wet.any() and
                (abs(z[15:]-242)<1).all() and abs(x[15]+3105.95)<.1 and abs(y[15]-3150*sign)<.1 and
                (abs(y[48:]-2756.55*sign)<.1).all() and (abs(x[69:94]+2992.50)<.1).all() and
                abs(x[-1]+3505.95)<.1 and vy[35]*sign<-590 and vx[61]>320 and vx[108]<-590 and
                yaw[76]==-90*sign and yaw[90]==-45*sign,'west approach/retreat '+str(k))
        if phase==3:
            require(not warn[15:].any() and not any(hints[15:]),'warning after drainage')
        else:
            require(warn[48] and not warn[76] and not warn[90] and warn[108] and
                    not warn[137] and not hints[137],'west water volume')
            if old:
                require(not any(hints[69:94]),'unexpected baseline warning')
            else:
                straight=side+'侧深水  ·  按 '+key+' 远离水边  ·  入水限 3 秒'
                diagonal_hint=side+'前方深水  ·  按 S+'+key+' 远离水边  ·  入水限 3 秒'
                require(all(h==straight for h in hints[48:81]) and
                        all(h==diagonal_hint for h in hints[81:94]) and
                        hints[108]==side+'前方深水  ·  入水后 3 秒内离开','west keys '+str(k))
        print('west',k,hints[76],hints[90],x[137])
    return data[:,:7]


def keys(base):
    def full(log,old):
        return np.concatenate((walk(log,False),corner(log,False)[:,:7],retreat(log,False),
                               legs(log,False),diagonal(log,False),north(log,False),route(log,old)))
    approach(base,check_wall=surface,extra=full)


def views(base):
    keys(base)
    extra=EAST+PLANK+COVE+BAY+REED+LOAM+FOOT+ROOT+MOSS+WALL+LAGOON+WINCH+RETURN+SILL+ELBOW+QUOIN+FLARE+RIM+RUSH+JOINT
    for name,mask in pairs(base,extra=extra):
        near=int(mask[60:700,175:1100].sum())
        cue=int(mask[600:652,340:940].sum())
        print(name,int(mask.sum()),near,cue)
        if name in JOINT[:4]:
            require(near>3000,'no joint at '+name)
        if name in ('Joint_196','Joint_210','Joint_346','Joint_360'):
            require(cue>1500,'no lip cue at '+name)


def measure(base,*,check_wall=edition,check_route=route):
    reference=None
    for name in ('Base01','New02','New03','Base04'):
        old=name.startswith('Base')
        log=(base/(name+'.log')).read_text(errors='replace')
        check_wall(log,old)
        planting(log,False)
        require('-JinCiXidunProfile' in log and 'Tracing Screenshot' not in log and
                'JC_GUITING_END steps=2340' in log and 'LogExit: Exiting.' in log,'profile completion')
        path=check_route(log,old)
        files=list((base/name/'Saved/Profiling/CSV').glob('Profile*.csv'))
        require(len(files)==1,'west CSV')
        fields,rows=read_capture_file(files[0],720)
        ix=[fields.index(k) for k in ('FrameTime','GPUTime','RenderThreadTime','View/PosX','View/PosY','View/PosZ')]
        data=np.asarray([[float(r[i]) for i in ix] for r in rows])
        require(np.isfinite(data).all() and data[16:717,:2].min()>0,'invalid west timing')
        eyes=data[16:717,3:]
        if reference is None:
            reference=path,eyes
        require(np.allclose(reference[0],path,atol=.06,rtol=0) and
                np.allclose(reference[1],eyes,atol=.25,rtol=0),'west profile drift')
        for key,start,end in [('nw',14,29),('sw',44,59),('nwlow',74,89),('swlow',104,119),
                              ('north',135,267),('south',285,417),('northlow',435,567),('southlow',585,717)]:
            t,g,r=data[start:end,:3].T
            values=[np.median(t),np.percentile(t,95),t.max(),np.percentile(g,95),np.percentile(r,95)]
            print('terrace',name,key,len(t),*np.round(values,3),int((t>50).sum()))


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

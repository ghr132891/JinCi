"""North pond reeds, northwest lip and two uninterrupted passes below the tower."""
import argparse
from pathlib import Path
import re

import numpy as np

from beidun_check import (BAY,COVE,EAST,ELBOW,FLARE,FOOT,LAGOON,LOAM,MOSS,PLANK,QUOIN,
                          REED,RETURN,RIM,ROOT,SILL,WALL,WINCH,approach,corner,diagonal,
                          high_water,legs,pairs,retreat,sectors,surface as bank,timing,waits,walk)
from check_playtest import require
from donggen_check import planting
from yuyin_check import read_capture_file

RUSH=[f'Rush_{i:03d}' for i in [24,54,84]+[90+k*120+j for k in range(3) for j in (36,51,60,78,103)]
      +[450+k*180+j for k in range(2) for j in (26,80,121,169)]]


def edition(log,old):
    require('-JinCiBeipuStudy' in log and ('-JinCiOldBeipu' in log)==old and
            '-JinCiOldBeidun' not in log and '-JinCiBeidunStudy' in log,'north bank variant')
    sectors(log,False)


def surface(log,old):
    edition(log,old)
    bank(log,False)


def route(log,old):
    rows=re.findall(r'JC_BEIPU_RUN step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) yaw=([-\d.]+) '
                    r'vx=([-\d.]+) vy=([-\d.]+) floor=(\d) warn=(\d) wet=([\d.]+) phase=(\d) hint=\[(.*?)\]',log)
    require([int(r[0]) for r in rows]==list(range(90,810)),'reed route samples')
    data=np.asarray([r[:-1] for r in rows],float)
    require(np.isfinite(data).all(),'north route non-finite')
    for k,phase in enumerate((0,1,3)):
        block=slice(120*k,120*(k+1))
        step,x,y,z,yaw,vx,vy,floor,warn,wet,stage=data[block].T
        hints=[r[-1] for r in rows[block]]
        require((stage==phase).all() and floor[15:].all() and not wet.any() and
                (abs(z[15:]-242)<1).all() and (yaw[:54]==180).all() and (yaw[54:]==135).all(),
                'ground, phase or bearing')
        require(vx[36]<-420 and vy[36]<-420 and y[44]>3000>y[45] and
                np.allclose(y[47:67],2992.5,atol=.1) and not warn[45:67].any() and
                np.allclose(x[47:],-2756.5,atol=.1) and vy[78]>590 and y[103]>3490 and
                not warn[103] and not hints[103],'northwest diagonal approach and retreat')
        if phase==3:
            require(not warn[15:].any() and not any(hints[15:]),'warning after drain')
        elif old:
            require(hints[36].startswith('前方深水') and not any(hints[45:67]),'old warning')
        else:
            require(all(hints[i]=='右侧深水  ·  按 A 远离水边  ·  入水限 3 秒' for i in range(36,54)) and
                    all(hints[i]=='右后方深水  ·  按 W+A 远离水边  ·  入水限 3 秒' for i in range(54,67))
                    and hints[78]=='右后方深水  ·  入水后 3 秒内离开','northwest turn')
        print('northwest',phase,hints[36],hints[51],hints[60],y[103])
    for k in range(2):
        block=slice(360+180*k,540+180*k)
        step,x,y,z,yaw,vx,vy,floor,warn,wet,stage=data[block].T
        require((stage==1).all() and floor[9:].all() and warn[9:].all() and not wet.any() and
                (abs(z[9:]-242)<1).all() and np.allclose(y,3170,atol=.1) and
                abs(x[89]-1366.55)<.1 and abs(x[-1]-2740)<.1 and vx[26]<-590 and vx[121]>590,
                'blocked or submerged on pass '+str(k))
        for i,r in enumerate(rows[block]):
            if i>=9:
                side='右侧' if i<90 else '左侧'
                require(r[-1]==side+'深水  ·  入水后 3 秒内离开','northward warning '+str(r[0]))
        print('walk',k,x[9],x[89],x[-1])
    require(np.allclose(data[369:540,1:],data[549:720,1:],rtol=0,atol=.05),'second walk drift')
    return data[:,:7]


def keys(base):
    def full(log,old):
        return np.concatenate((walk(log,False),corner(log,False)[:,:7],retreat(log,False),
                               legs(log,False),diagonal(log,False),route(log,old)))
    approach(base,check_wall=surface,extra=full)


def views(base):
    keys(base)
    extra=EAST+PLANK+COVE+BAY+REED+LOAM+FOOT+ROOT+MOSS+WALL+LAGOON+WINCH+RETURN+SILL+ELBOW+QUOIN+FLARE+RIM+RUSH
    for name,mask in pairs(base,extra=extra):
        near=int(mask[60:700,175:1100].sum())
        cue=int(mask[600:652,340:940].sum())
        print(name,int(mask.sum()),near,cue)
        if name in RUSH[:3]:
            require(near>3000,'no reeds at '+name)
        if name in ('Rim_130','Flare_106'):
            require(int(mask[:600].sum())>350,'missing in play at '+name)
        if name in ('Rush_141','Rush_150','Rush_261','Rush_270'):
            require(cue>1500,'no lip cue at '+name)


def measure(base):
    reference=None
    for name in ('Base01','New02','New03','Base04'):
        old=name.startswith('Base')
        log=(base/(name+'.log')).read_text(errors='replace')
        edition(log,old)
        planting(log,False)
        require('-JinCiBeipuProfile' in log and 'Tracing Screenshot' not in log and
                'JC_GUITING_END steps=2340' in log and 'LogExit: Exiting.' in log,'profile completion')
        path=route(log,old)
        files=list((base/name/'Saved/Profiling/CSV').glob('Profile*.csv'))
        require(len(files)==1,'north CSV')
        fields,rows=read_capture_file(files[0],810)
        ix=[fields.index(k) for k in ('FrameTime','GPUTime','RenderThreadTime','View/PosX','View/PosY','View/PosZ')]
        data=np.asarray([[float(r[i]) for i in ix] for r in rows])
        require(np.isfinite(data).all() and data[16:807,:2].min()>0,'invalid north timing')
        eyes=data[16:807,3:]
        if reference is None:
            reference=path,eyes
        require(np.allclose(reference[0],path,atol=.06,rtol=0) and
                np.allclose(reference[1],eyes,atol=.25,rtol=0),'north profile drift')
        for key,start,end in [('north',15,29),('east',43,59),('back',73,89),
                              ('first',459,629),('again',639,809)]:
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

"""Check the shifted north-east stem, two approaches and the drained walk."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import require
from jiaodun_check import (BAY,COVE,EAST,ELBOW,FOOT,LAGOON,LOAM,MOSS,PLANK,QUOIN,
                           REED,RETURN,ROOT,SILL,WALL,WINCH,corner,high_water,
                           retreat,sectors,surface as masonry,waits,walk)
from nanjian_check import pairs
from shenqing_check import keys as approach
from suimo_check import timing
from yuyin_check import read_capture_file

FLARE=[f'Flare_{n:03d}' for n in [27,61]+[70+k*120+j for k in range(3) for j in (15,36,41,54,78,103)]]


def planting(log,old):
    require('-JinCiDonggenStudy' in log and ('-JinCiOldDonggen' in log)==old and
            '-JinCiOldJiaodun' not in log and 'JC_LINGLAN_GROVE visible=SM_Taibai ' in log,'tree variant')
    expected='Fenting' if old else 'Donggen'
    require(re.findall(r'JC_DONGGEN mesh=SM_(\w+)_6 slots=5 collision=0 cast=0',log)==[expected],
            'root mesh or collision')


def surface(log,old):
    masonry(log,False)
    planting(log,old)


def legs(log,old):
    rows=re.findall(r'JC_DONGGEN_RUN step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) yaw=([-\d.]+) '
                    r'vx=([-\d.]+) vy=([-\d.]+) floor=(\d) warn=(\d) wet=([\d.]+) phase=(\d) hint=\[(.*?)\]',log)
    require([int(r[0]) for r in rows]==list(range(70,430)),'north-east walk')
    data=np.asarray([r[:-1] for r in rows],float)
    require(np.isfinite(data).all(),'non-finite north-east walk')
    for k,(phase,side,key) in enumerate(((0,'右侧','A'),(1,'左侧','D'),(3,'',''))):
        section=slice(120*k,120*(k+1))
        step,x,y,z,yaw,vx,vy,floor,warn,wet,stage=data[section].T
        hints=[r[-1] for r in rows[section]]
        along,out,speed,away=(x,y,vx,vy) if k==1 else (y,x,vy,vx)
        require((stage==phase).all() and floor[15:].all() and (abs(z[15:]-242)<1).all() and
                not wet.any() and (yaw==(0 if k==1 else 90)).all(),'floor or tide')
        require((abs(out[15:63]-3095)<1).all() and along[41]<2900 and along[42]>2900 and
                speed[36]>590 and abs(along[54]-2953)<1 and away[78]>590 and
                out[103]>3550 and not warn[103] and not hints[103],'movement across boundary')
        if phase==3:
            require(not warn[15:].any() and all('深水' not in s for s in hints[15:]),'stale high-water cue')
        else:
            cue=f'{side}深水  ·  按 {key} 远离水边  ·  入水限 3 秒'
            require(warn[15:79].all() and all(hints[i]==('前方深水  ·  入水后 3 秒内离开'
                    if old and i<42 else cue) for i in range(15,63)),'unstable direction at corner')
            require(hints[78]==f'{side}深水  ·  入水后 3 秒内离开','key remains on retreat')
        print('north-east',phase,hints[41],hints[42],out[103])
    return data[:,:7]


def keys(base):
    def route(log,old):
        return np.concatenate((walk(log,False),corner(log,False)[:,:7],retreat(log,False),legs(log,old)))
    approach(base,check_wall=surface,extra=route)


def views(base):
    keys(base)
    extra=EAST+PLANK+COVE+BAY+REED+LOAM+FOOT+ROOT+MOSS+WALL+LAGOON+WINCH+RETURN+SILL+ELBOW+QUOIN+FLARE
    for name,mask in pairs(base,extra=extra):
        centre=int(mask[120:735,155:1110].sum())
        cue=int(mask[600:652,340:940].sum())
        print(name,int(mask.sum()),centre,cue)
        if name in FLARE[:2]:
            require(centre>4000,'no root geometry at '+name)
        if name=='Quoin_142':
            require(mask[150:345,275:550].sum()>1000,'no change from the pond')
        if name in FLARE[2:5]+FLARE[8:11]:
            require(cue>1000,'straight bank warning missing at '+name)


def measure(base,*,bank=None):
    reference=None
    for name in ('Base01','New02','New03','Base04'):
        old=name.startswith('Base')
        log=(base/(name+'.log')).read_text(errors='replace')
        if bank:
            bank(log,old)
        planting(log,old if not bank else False)
        sectors(log,False)
        require('-JinCiDonggenProfile' in log and 'Tracing Screenshot' not in log and
                'JC_GUITING_END steps=2340' in log and 'LogExit: Exiting.' in log,'profile completion')
        path=legs(log,old if not bank else False)
        files=list((base/name/'Saved/Profiling/CSV').glob('Profile*.csv'))
        require(len(files)==1,'north-east CSV')
        fields,rows=read_capture_file(files[0],430)
        ix=[fields.index(k) for k in ('FrameTime','GPUTime','RenderThreadTime','View/PosX','View/PosY','View/PosZ')]
        data=np.asarray([[float(r[i]) for i in ix] for r in rows])
        require(np.isfinite(data).all() and data[16:425,:2].min()>0,'invalid north-east timing')
        eyes=data[16:425,3:]
        if reference is None:
            reference=path,eyes
        require(np.allclose(reference[0],path,atol=.06,rtol=0) and
                np.allclose(reference[1],eyes,atol=.25,rtol=0),'north-east profile drift')
        for key,start,end in [('root',16,33),('bed',40,69),('east',86,187),
                              ('north',206,307),('low',326,427)]:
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

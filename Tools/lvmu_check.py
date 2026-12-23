"""Fixed east deck surface and first-lock feedback on the way to the bell."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import require
from nanjian_check import pairs
from shenqing_check import keys as approach
from suimo_check import timing
from tuoliang_check import EAST, east, timber


PLANK=[f'Plank_{n:03d}' for n in (28,60,78,126)]


def surface(log,old):
    timber(log,False)
    require('-JinCiLvmuStudy' in log and ('-JinCiOldLvmu' in log)==old,'plank edition')
    require(re.findall(r'JC_LVMU boards=(\d+) pins=(\d+) wood=(\d+) metal=(\d+) invalid=(\d+) '
                       r'sections=(\d+) collision=(\d+)',log)==
            ([] if old else [('55','110','6600','5280','0','2','0')]),'deck geometry')


def lock_route(log,old):
    prev=east(log,False)
    rows=re.findall(r'JC_LVMU_RUN step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) floor=(\d) '
                    r'lock=(-?\d+) target=(-?\d+) lesson=(\d) gap=(-?\d+) advice=\[(.*?)\]',log)
    require([int(row[0]) for row in rows]==list(range(140)),'lock route samples')
    state=np.array([row[:-1] for row in rows],float)
    step,x,y,z,floor,lock,target,lesson,gap=state.T
    require(np.isfinite(state).all() and floor[10:].all() and np.all(abs(z[10:]-992.)<2.) and
            np.all(abs(y-3500.)<.1) and x[28]==-935. and -705.<x[-1]<-695.,'east footing')
    held=(step>=64)&(step<85)
    require(np.array_equal(lock,np.where(held,0,-1)) and np.array_equal(gap,np.where(held,34,-1)) and
            np.array_equal(lesson,step>=65),'invalid lock, lesson, release or facing')
    for i,row in enumerate(rows):
        text=row[-1]
        distance=np.hypot(90.-x[i],3400.-y[i])
        if old or i>=64:
            require(not text,'stale advice')
        elif distance>850.:
            dm=int(np.ceil((distance-850.)/10.))
            require(target[i]==-1 and text==f'距锁定范围还差 {dm*.1:.1f} 米','range or rounding')
        else:
            require(target[i]==0 and '按 F 锁定东卫' in text,'eligible lock')
    print('plank',rows[28][-1],rows[45][-1],rows[46][-1],'lock',lock[78],'gap',gap[78])
    return np.concatenate((prev,state[:,[0,1,2,3,4,5,7]]))


def keys(base):
    approach(base,check_wall=surface,extra=lock_route)


def views(base):
    keys(base)
    for name,mask in pairs(base,extra=EAST+PLANK):
        wood=int(mask[398:670,320:940].sum())
        hud=int(mask[688:719,350:930].sum())
        print(name,int(mask.sum()),wood,hud)
        if name in ('East_128','East_239','Plank_028','Plank_060','Plank_126'):
            require(wood>8000,'board visibility')
        if name in ('Plank_028','Plank_060'):
            require(hud>250,'lock advice')
        if name=='East_030':
            require(mask.sum()<3500,'brackets changed')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','views','timing'))
    args=parser.parse_args()
    if args.mode=='timing':
        timing(args.base,settled=True,check_surface=surface)
    else:
        (keys if args.mode=='keys' else views)(args.base)
    print('PASS',args.mode)

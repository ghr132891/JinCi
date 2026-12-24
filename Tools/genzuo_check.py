"""East cypress pockets and the high-water approach from the south-east."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import require
from nanjian_check import pairs
from shenqing_check import keys as approach
from suimo_check import timing
from pingshi_check import (BAY,COVE,EAST,FOOT,LAGOON,LOAM,MOSS,PLANK,REED,RETURN,
                           ROOT,WALL,WINCH,high_water,surface as bank,waits,wind)


SILL=[f'Sill_{n:03d}' for n in (24,54,76,98,122,158,218,242,278)]


def surface(log,old):
    bank(log,False)
    require('-JinCiGenzuoStudy' in log and ('-JinCiOldGenzuo' in log)==old,'edition')
    name='Fenting' if old else 'Genzuo'
    if '-JinCiTairangStudy' in log and '-JinCiOldTairang' not in log:
        require(not old,'tairang requires east bed')
        name='Tairang'
    require(re.findall(r'JC_GENZUO mesh=(\w+) slots=(\d+) collision=(\d) cast=(\d)',log)==
            [(f'SM_{name}_8','5','0','0')],'east floor')


def walk(log,old):
    prior=wind(log,False)
    rows=re.findall(r'JC_GENZUO_RUN step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) yaw=([-\d.]+) '
                    r'vx=([-\d.]+) floor=(\d) warn=(\d) wet=([\d.]+) phase=(\d) hint=\[(.*?)\]',log)
    require([int(r[0]) for r in rows]==list(range(60,300)),'east samples')
    state=np.asarray([r[:-1] for r in rows],float)
    step,x,y,z,yaw,vx,floor,warn,wet,phase=state.T
    require(np.isfinite(state).all() and not wet.any() and np.array_equal(phase,step>=180),'phase or water')
    for start,angle,side,key in ((0,90,'右侧','A'),(120,-90,'左侧','D')):
        run=slice(start+16,start+119)
        a,b,c,e=start+16,start+38,start+62,start+98
        require(floor[run].all() and (abs(y[run]+2840)<1).all() and (abs(z[run]-242)<1).all(),
                'path from cypress')
        require(x[a]>3400 and vx[b]<-500 and 3050<x[c]<3120 and x[e]>3400 and yaw[c]%360==angle%360,
                'approach, quarter turn or escape')
        require(not warn[a] and warn[b] and warn[c] and not warn[e],'warning band')
        if not old:
            require('前方深水  ·  按 S' in rows[b][-1] and f'{side}深水  ·  按 {key}' in rows[c][-1],
                    'bank direction')
            require('远离水边' not in rows[start+73][-1] and '深水' not in rows[e][-1],'stale retreat')
        else:
            require('远离水边' not in rows[c][-1],'baseline')
        print('east',x[c],rows[b][-1],rows[c][-1],x[e],rows[e][-1])
    return np.concatenate((prior,state[:,:7]))


def keys(base):
    approach(base,check_wall=surface,extra=walk)


def views(base):
    keys(base)
    extra=EAST+PLANK+COVE+BAY+REED+LOAM+FOOT+ROOT+MOSS+WALL+LAGOON+WINCH+RETURN+SILL
    for name,mask in pairs(base,extra=extra):
        cue=mask[600:652,340:940].sum()
        print(name,int(mask.sum()),cue)
        if name in SILL[:2]:
            require(mask.sum()>4000,'east bed missing')
        if name in ('Sill_098','Sill_122','Sill_218','Sill_242'):
            require(cue>1000,'retreat key')
        if name=='Lagoon_125':
            require(mask[:390].sum()>500,'unchanged view from the bank')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','views','timing'))
    args=parser.parse_args()
    if args.mode=='timing':
        timing(args.base,settled=True,check_surface=surface)
        high_water(args.base)
        waits(args.base)
    else:
        (keys if args.mode=='keys' else views)(args.base)
    print('PASS',args.mode)

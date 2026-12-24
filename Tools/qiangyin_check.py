"""South wall fern beds and retreat hints for oblique approaches to the pond."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import require
from nanjian_check import pairs
from qinggen_check import (BAY, COVE, EAST, FOOT, LOAM, MOSS, PLANK, REED, ROOT,
                           framing, high_water, profile, surface as cypress)
from shenqing_check import keys as approach
from suimo_check import timing


WALL=[f'Wall_{n:03d}' for n in (30,66,106,115,142,190,199,226)]


def surface(log,old):
    cypress(log,False)
    require('-JinCiQiangyinStudy' in log and ('-JinCiOldQiangyin' in log)==old,'wrong edition')


def retreat(log,old):
    prior=framing(log,False)
    rows=re.findall(r'JC_QIANGYIN_RUN step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) yaw=([-\d.]+) '
                    r'vx=([-\d.]+) vy=([-\d.]+) floor=(\d) warning=(\d) wet=([\d.]+) phase=(\d) hint=\[(.*?)\]',log)
    require([int(r[0]) for r in rows]==list(range(240)),'wall samples')
    state=np.asarray([row[:-1] for row in rows],float)
    step,x,y,z,yaw,vx,vy,floor,warning,wet,phase=state.T
    require(np.isfinite(state).all() and (phase==(step>=156)).all(),'water phase')
    for start,angle,side,key in ((72,30,'右','S+A'),(156,150,'左','S+D')):
        a,b,c,d=start+18,start+34,start+43,start+70
        run=slice(a,d+1)
        require(floor[run].all() and warning[run].all() and not wet[run].any() and
                (abs(z[run]-242.)<1.).all() and y[run].max()<-3000 and y[run].min()>-3400,
                'bank bounds')
        require(y[b]-y[a]>65 and abs(vx[b])>vy[b]>290 and vy[c]<-400 and
                y[d]<y[a] and yaw[b]==angle and yaw[d]==(angle-90 if start==72 else -120),
                'diagonal advance, retreat or turn')
        for j in range(a,d+1):
            message=side+('前' if j<start+58 else '后')+'方深水  ·  '
            show=vy[j]>=60 and (not old or vy[j]>=abs(vx[j]))
            message+=f'按 {key} 远离水边  ·  入水限 3 秒' if show else '入水后 3 秒内离开'
            require(rows[j][-1]==message,f'warning {j}: {rows[j][-1]}')
        print('wall',int(phase[b]),rows[b][-1],y[b],y[d],rows[d][-1])
    return np.concatenate((prior,state[:,[0,1,2,3,4,5,6]]))


def keys(base):
    approach(base,check_wall=surface,extra=retreat)


def views(base):
    keys(base)
    for name,mask in pairs(base,extra=EAST+PLANK+COVE+BAY+REED+LOAM+FOOT+ROOT+MOSS+WALL):
        cue=int(mask[600:652,360:920].sum())
        print(name,int(mask.sum()),cue)
        if name in WALL[:2]:
            require(mask.sum()>6000,'missing wall plants')
        if name in ('Wall_106','Wall_190'):
            require(cue>1100,'missing key on screen')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','views','timing','profile'))
    args=parser.parse_args()
    if args.mode=='timing':
        timing(args.base,settled=True,check_surface=surface)
        high_water(args.base)
    elif args.mode=='profile':
        profile(args.base,verify=surface,route=retreat,frames=6760,wall=True)
    else:
        (keys if args.mode=='keys' else views)(args.base)
    print('PASS',args.mode)

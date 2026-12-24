"""South pond ripples, shoreline shading and keyboard guidance at the brink."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import require
from nanjian_check import pairs
from qiangyin_check import (BAY, COVE, EAST, FOOT, LOAM, MOSS, PLANK, REED, ROOT, WALL,
                            high_water, retreat, surface as wall)
from shenqing_check import keys as approach
from suimo_check import timing


LAGOON=[f'Lagoon_{n:03d}' for n in (30,66,91,111,125,148,175,195,209,232)]


def surface(log,old):
    wall(log,False)
    require('-JinCiNanlanStudy' in log and ('-JinCiOldNanlan' in log)==old,'wrong edition')
    require(re.findall(r'JC_NANLAN pair=(\d)',log)==([] if old else ['1']),'water pair')


def lip(log,old):
    prior=retreat(log,False)
    rows=re.findall(r'JC_NANLAN_RUN step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) yaw=([-\d.]+) '
                    r'vx=([-\d.]+) vy=([-\d.]+) floor=(\d) warning=(\d) wet=([\d.]+) phase=(\d) hint=\[(.*?)\]',log)
    require([int(r[0]) for r in rows]==list(range(240)),'shore samples')
    state=np.asarray([row[:-1] for row in rows],float)
    step,x,y,z,yaw,vx,vy,floor,warning,wet,phase=state.T
    require(np.isfinite(state).all() and (phase==(step>=156)).all(),'water phase')
    for start,angle,side,key in ((72,0,'右','A'),(156,180,'左','D')):
        a,b,c,d=start+19,start+39,start+53,start+76
        run=slice(a,d+1)
        require(floor[run].all() and warning[run].all() and not wet[run].any() and
                (abs(z[run]-242.)<1.).all() and y[run].max()<-3000 and y[run].min()>-3400 and
                (abs(x[run]-(1820 if start==72 else -1820))<1).all(),'shore bounds')
        require(y[a]<-3120<=y[b] and y[b]==y[c] and y[d]<y[a] and
                vy[b]==vy[c]==vy[d]==0 and yaw[b]==90 and yaw[c]==yaw[d]==angle,
                'approach, pause, turn and retreat')
        for j in range(a,d+1):
            facing=j<start+42
            require(yaw[j]==(90 if facing else angle),'mouse turn')
            message=('前方' if facing else side+'侧')+'深水  ·  '
            show=vy[j]>=60 or (not old and y[j]>=-3120 and vy[j]>=0)
            button='S' if facing else key
            message+=f'按 {button} 远离水边  ·  入水限 3 秒' if show else '入水后 3 秒内离开'
            require(rows[j][-1]==message,f'warning {j}: {rows[j][-1]}')
        print('lip',int(phase[b]),rows[b][-1],rows[c][-1],y[b],y[d])
    return np.concatenate((prior,state[:,[0,1,2,3,4,5,6]]))


def keys(base):
    approach(base,check_wall=surface,extra=lip)


def views(base):
    keys(base)
    for name,mask in pairs(base,extra=EAST+PLANK+COVE+BAY+REED+LOAM+FOOT+ROOT+MOSS+WALL+LAGOON):
        cue=int(mask[600:652,360:920].sum())
        print(name,int(mask.sum()),cue)
        if name in LAGOON[:2]:
            require(mask.sum()>6000,'missing pond detail')
        if name in ('Lagoon_111','Lagoon_125','Lagoon_195','Lagoon_209'):
            require(cue>1100,'missing key on screen')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','views','timing'))
    args=parser.parse_args()
    if args.mode=='timing':
        timing(args.base,settled=True,check_surface=surface)
        high_water(args.base)
    else:
        (keys if args.mode=='keys' else views)(args.base)
    print('PASS',args.mode)

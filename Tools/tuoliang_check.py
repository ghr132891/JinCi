"""North tower east gallery, fixed brackets, return to centre and tower handoff."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import require
from nanjian_check import pairs
from shenqing_check import keys as approach
from shushao_check import trees, walk
from suimo_check import timing


EAST=[f'East_{step:03d}' for step in (30,90,128,152,239,308)]


def timber(log,old):
    trees(log,False)
    require('-JinCiTuoliangStudy' in log and ('-JinCiOldTuoliang' in log)==old,'gallery edition')
    require(re.findall(r'JC_TUOLIANG posts=(\d+) wood=(\d+) iron=(\d+) invalid=(\d+) collision=(\d+) cast=(\d+)',log)
            ==([] if old else [('3','2480','2160','0','0','1')]),'fixed timber and straps')


def east(log,old):
    bridge=walk(log,False)
    rows=re.findall(r'JC_TUOLIANG_RUN step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) yaw=([-\d.]+) '
                    r'floor=(\d) phase=(\d) visible=(\d) goal=\[(.*?)\]',log)
    require([int(row[0]) for row in rows]==list(range(320)),'east walk samples')
    state=np.array([r[:-1] for r in rows],float)
    step,x,y,z,yaw,floor,phase,visible=state.T
    require(np.isfinite(state).all() and floor[10:].all() and np.all(abs(z[10:]-992.)<2.) and
            np.all(phase==1) and np.all(visible==int(not old)),'floor, water or visibility')
    require(y[90]==3270. and np.all(abs(y[128:]-3500.)<20.) and x[128]==-2350. and
            abs(yaw[152]-20.)<.1 and not yaw[170:].any(),'strafe and look')
    require(np.all(np.diff(x[190:288])>0.) and -250.<x[-1]<-175.,'tower landing')
    for i,row in enumerate(rows):
        goal=row[-1]
        if x[i]>=-325.:
            require('阵卫尚缚 2/2' in goal,'tower handoff')
        elif old:
            require('解开两座阵卫' in goal,'legacy objective')
        elif y[i]<3326.:
            require('按 D 回中' in goal,'edge')
        elif abs(yaw[i])>10.:
            require('转向廊道长边' in goal,'unsafe heading')
        else:
            match=re.fullmatch(r'北钟楼 ([.\d]+) m  ·  沿东廊按 W',goal)
            require(match and abs(float(match[1])-np.hypot(300.-x[i],3500.-y[i])*.01)<.051,'safe route')
    print('east',rows[90][-1],rows[128][-1],rows[152][-1],rows[239][-1],
          'handoff',int(step[x>=-325.][0]),'end',x[-1],y[-1])
    return np.concatenate((bridge,state[:,:7]))


def keys(base):
    approach(base,check_wall=timber,extra=east)


def views(base):
    keys(base)
    for name,mask in pairs(base,extra=EAST):
        hull=int(mask[150:690].sum())
        hud=int(mask[58:89,915:1220].sum())
        print(name,int(mask.sum()),hull,hud)
        if name=='East_030':
            require(hull>3000,'brackets')
        elif name in EAST:
            require((hud>150)==(name!='East_308'),'east guidance')
        if name=='Seal_280':
            require(hull>100,'bridge sightline')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','views','timing'))
    args=parser.parse_args()
    if args.mode=='timing':
        timing(args.base,settled=True,check_surface=timber)
    else:
        (keys if args.mode=='keys' else views)(args.base)
    print('PASS',args.mode)

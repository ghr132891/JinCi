"""Verify the south-east coping and a visit to the lift while water is falling."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import require
from nanjian_check import pairs
from shenqing_check import keys as approach
from suimo_check import timing
from tingdian_check import (BAY, COVE, EAST, FOOT, LAGOON, LOAM, MOSS, PLANK, REED, ROOT,
                            WALL, WINCH, high_water, lip, surface as coping, waits)


RETURN=[f'Return_{i:03d}' for i in (71,79,106,136,149,185,225)]


def surface(log,old):
    coping(log,False)
    require('-JinCiYananStudy' in log and ('-JinCiOldYanan' in log)==old,'edition')
    sectors(log,old)


def sectors(log,old):
    names=['Chuiman'+str(i) for i in range(8)]
    names[4]='Puxian4'
    if not old:
        names[1]='Jiaodun1' if '-JinCiJiaodunStudy' in log and '-JinCiOldJiaodun' not in log else 'Yanan1'
    if '-JinCiBeidunStudy' in log and '-JinCiOldBeidun' not in log:
        names[3]='Beidun3'
        if '-JinCiBeipuStudy' in log and '-JinCiOldBeipu' not in log:
            names[3],names[7]='Beipu3','Beipu7'
            if '-JinCiXidunStudy' in log and '-JinCiOldXidun' not in log:
                names[0],names[2]='Xidun0','Xidun2'
                if 'JC_FENAN mesh=SM_Xijue' in log and '-JinCiOldXijue' not in log:
                    names[2],names[5]='Xijue2','Xijue5'
    require(re.findall(r'JC_FENAN mesh=SM_(\w+) wet=1 cast=1 collision=0',log)==names,'shore, wet stone or collision')


def visit(log,old):
    prior=lip(log,False)
    events=re.findall(r'JC_YANAN_RUN step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) yaw=([-\d.]+) '
                      r'floor=(\d) phase=(\d) ride=(\d) wait=(\d) tip=(\d) goal=\[(.*?)\] hint=\[(.*?)\]',log)
    require([int(r[0]) for r in events]==list(range(240)),'lift samples')
    state=np.asarray([r[:-2] for r in events],float)
    step,x,y,z,yaw,floor,phase,ride,wait,tip=state.T
    radius=np.hypot(x-40.,y-3160.)
    require(np.isfinite(state).all() and np.array_equal(phase,np.where(step<36,1,np.where(step<142,2,3))),
            'drain did not complete')
    require(floor[30:153].all() and y[30:153].min()>3035. and (abs(z[30:153]-992.)<2.).all(),
            'lost support on platform')
    require(radius[71]<155<radius[106] and radius[136]<155 and yaw[71]==-90 and yaw[106]==0,'exit and re-entry')
    require(np.array_equal(wait,(phase==2)&(radius<=155)&(not old)),'preview outside lift')
    for i in (71,79,136):
        require(('退尽按 E 乘风' in events[i][-2])!=old and not events[i][-1],'premature lift')
    require(bool(tip[79])!=old and not tip[:74].any() and not ride[:153].any(),'early interaction')
    require('归风盘在' in events[106][-2] and '顺风落至飞梁' in events[149][-1],'turn and unlock')
    require(ride[185] and not ride[225] and floor[225] and abs(x[225])<5 and abs(y[225]-1370.)<20 and
            '莲心' in events[225][-2],'ride or landing')
    print('early',events[71][-2],events[106][-2],events[136][-2],events[149][-1],events[225][-2])
    return np.concatenate((prior,state[:,:7]))


def keys(base):
    approach(base,check_wall=surface,extra=visit)


def views(base):
    keys(base)
    for name,mask in pairs(base,extra=EAST+PLANK+COVE+BAY+REED+LOAM+FOOT+ROOT+MOSS+WALL+LAGOON+WINCH+RETURN):
        cue=int(mask[54:94,900:1260].sum())
        print(name,int(mask.sum()),cue)
        if name in RETURN:
            require(cue>500 if name in RETURN[:2]+[RETURN[3]] else cue<150,'wind hint on screen')
        if name=='Lagoon_030':
            require(mask[565:715,530:810].sum()>800,'unchanged coping')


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

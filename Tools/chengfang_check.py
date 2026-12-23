"""South split gallery supports and the first lock from either side of the camera."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import require
from langyi_check import COVE, EAST, PLANK, surface as water, turn
from nanjian_check import pairs
from shenqing_check import keys as approach
from suimo_check import timing


BAY=[f'Bay_{n:03d}' for n in (30,66,102,138,164,197,218,236)]


def surface(log,old):
    water(log,False)
    require('-JinCiChengfangStudy' in log and ('-JinCiOldChengfang' in log)==old,'wrong edition')
    require(log.count('JC_CHENGFANG_STONE removed=6 hidden=1 visible=1 collision=0')==int(not old),
            'terrace stone replacement')
    sections='2' if '-JinCiShiguStudy' in log and '-JinCiOldShigu' not in log else '1'
    require(re.findall(r'JC_CHENGFANG spans=(\d+) posts=(\d+) triangles=(\d+) invalid=(\d+) '
                       r'sections=(\d+) collision=(\d+) cast=(\d+)',log)==
            ([] if old else [('3','6','8960','0',sections,'0','1')]),'bearing geometry or clearance')


def sky(log,old):
    surface(log,False)
    require('-JinCiCourt' in log and ('-JinCiOldGateSky' in log)==old and
            log.count('JC_COURT_SKY active=1 ')==int(not old) and 'JC_COURT_SKY active=0' not in log and 'JC_GATE_SKY active=' not in log,
            'court sky control')


def first(log,old):
    surface(log,False)
    require('-JinCiCourt' in log and '-JinCiOldGateSky' in log and
            ('-JinCiOldChuguang' in log)==old and 'JC_COURT_SKY active=' not in log and
            'JC_GATE_SKY active=' not in log,'court start control')
    print('first frame update',re.findall(r'JC_CHUGUANG meshes=.+',log)[:1])


def bearing(log,old):
    prior=turn(log,False)
    rows=re.findall(r'JC_CHENGFANG_RUN step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) yaw=([-\d.]+) '
                    r'floor=(\d) lock=(-?\d+) target=(-?\d+) visible=(\d) advice=\[(.*?)\]',log)
    require([int(r[0]) for r in rows]==list(range(240)),'bay samples')
    state=np.asarray([r[:-1] for r in rows],float)
    step,x,y,z,yaw,floor,lock,target,visible=state.T
    require(np.isfinite(state).all() and floor[10:].all() and np.all(abs(z[10:]-992.)<2.) and
            (x==-700.).all() and (y==3500.).all() and (visible[10:]==int(not old)).all(),'bay footing')
    require(np.array_equal(lock,np.where((step>=205)&(step<225),0,-1)) and
            abs(yaw[218]+7.2)<1. and all(not row[-1] for row in rows[205:]),'acquire and release')
    for start,end,angle,side in ((118,144,-92,'右'),(152,171,-7,''),(181,205,74,'左')):
        for i in range(start,end):
            require(yaw[i]==angle and target[i]==0,'bearing or selection drift')
            tip=rows[i][-1]
            if old or not side:
                require('按 F 锁定东卫' in tip and 'Ctrl' in tip,'centre or legacy hint')
            else:
                require(tip==f'东卫在{side}侧    ·    按 F 锁定','wrong camera side')
    print('bay',*(rows[i][-1] for i in (138,164,197)),lock[218],lock[236])
    return np.concatenate((prior,state[:,[0,1,2,3,4,5,6]]))


def keys(base):
    approach(base,check_wall=surface,extra=bearing)


def views(base):
    keys(base)
    for name,mask in pairs(base,extra=EAST+PLANK+COVE+BAY):
        timber=int(mask[80:695,:].sum())
        text=int(mask[685:722,332:948].sum())
        print(name,int(mask.sum()),timber,text)
        if name in BAY[:3]:
            require(timber>10000,'bearing not visible')
        if name in ('Bay_138','Bay_197','Cove_077'):
            require(text>250,'missing direction hint')
        if name in ('Bay_164','Bay_218','Bay_236'):
            require(text<100,'unexpected change at centre or after lock')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','views','timing','sky','first'))
    args=parser.parse_args()
    if args.mode=='first':
        timing(args.base,settled=True,check_surface=first)
    elif args.mode=='sky':
        timing(args.base,settled=True,check_surface=sky)
    elif args.mode=='timing':
        timing(args.base,settled=True,check_surface=surface)
    else:
        (keys if args.mode=='keys' else views)(args.base)
    print('PASS',args.mode)

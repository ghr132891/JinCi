"""Verify the pond below the east gallery and a missed lock followed by a quick retry."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import require
from lvmu_check import PLANK, lock_route, surface as deck
from nanjian_check import pairs
from shenqing_check import keys as approach
from suimo_check import timing
from tuoliang_check import EAST


COVE=[f'Cove_{n:03d}' for n in (30,46,64,77,91,108,134,150,178)]


def surface(log,old):
    deck(log,False)
    require('-JinCiLangyiStudy' in log and ('-JinCiOldLangyi' in log)==old,'wrong edition')
    require(re.findall('JC_LANGYI pair=(\\d)',log)==([] if old else ['1']) and
            'JC_PUZHAO pair=1' in log,'missing water pair')


def turn(log,old):
    approach_run=lock_route(log,False)
    missed='自由视角' if old else '未锁定阵卫'
    require(re.findall(r'JC_LANGYI_PRESS step=(\d+) flash=\[(.*?)\]',log)==
            [('28',missed),('88','自由视角')],'range miss or release')
    rows=re.findall(r'JC_LANGYI_RUN step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) yaw=([-\d.]+) '
                    r'floor=(\d) lock=(-?\d+) target=(-?\d+) lesson=(\d) advice=\[(.*?)\] flash=\[(.*?)\]',log)
    require([int(r[0]) for r in rows]==list(range(190)),'turn samples')
    state=np.asarray([r[:-2] for r in rows],float)
    step,x,y,z,yaw,floor,lock,target,lesson=state.T
    require(np.isfinite(state).all() and floor[10:].all() and np.all(abs(z[10:]-992.)<2.) and
            (x==-700.).all() and (y==3500.).all(),'east walkway footing')
    require(np.allclose(yaw[50:120],np.arange(-145.,-5.,2.)),'view path')
    held=(step>=145)&(step<170)
    require(np.array_equal(lock,np.where(held,0,-1)) and np.array_equal(lesson,step>=146),'lock sequence')
    for i in (30,134):
        require(target[i]==-1 and '面向阵卫' in rows[i][-2] and rows[i][-1]==missed,'miss feedback')
    for i in (120,143):
        require(target[i]==0 and '按 F 锁定东卫' in rows[i][-2],'ready to lock')
    require(all(not r[-2] for r in rows[145:]) and rows[178][-1]=='自由视角','release')
    if not old:
        require(rows[143][-1]==missed and all(not r[-1] for r in rows[145:170]),'stale miss')
    print('cove',rows[30][-2:],rows[143][-2:],rows[150][-1],rows[178][-1])
    return np.concatenate((approach_run,state[:,[0,1,2,3,4,6,8]]))


def keys(base):
    approach(base,check_wall=surface,extra=turn)


def views(base):
    keys(base)
    # These rectangles stay inside the visible pond as the camera pans.
    pond={'Cove_064':(225,350,600,1160),'Cove_077':(218,370,210,820),
          'Cove_091':(218,345,15,590)}
    for name,mask in pairs(base,extra=EAST+PLANK+COVE):
        top,bottom,left,right=pond.get(name,(300,675,0,1280))
        water=int(mask[top:bottom,left:right].sum())
        text=int(mask[139:179,430:850].sum())
        print(name,int(mask.sum()),water,text)
        if name in ('Cove_030','Cove_134','Plank_028'):
            require(text>200,'missing failed lock notice')
        if name in pond:
            require(water>1500 and mask[300:675].sum()>1500,'missing water response')
            require(mask[493:673,705:1170].sum()<500,'deck drift')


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

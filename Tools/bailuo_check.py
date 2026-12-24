"""South cypress beds and transverse camera release at the east and west posts."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import require
from shigu_check import BAY, COVE, EAST, LOAM, PLANK, REED, FOOT, framing as forward, surface as plinth
from nanjian_check import pairs
from shenqing_check import keys as approach
from suimo_check import timing


ROOT=[f'Root_{n:03d}' for n in (30,66,100,116,135,188,203,216)]


def surface(log,old):
    plinth(log,False)
    require('-JinCiBailuoStudy' in log and ('-JinCiOldBailuo' in log)==old,'wrong edition')
    fine='-JinCiQinggenStudy' in log and '-JinCiOldQinggen' not in log
    wall='-JinCiQiangyinStudy' in log and '-JinCiOldQiangyin' not in log
    mesh='SM_Qiangyin_5' if wall else 'SM_Qinggen_5' if fine else 'SM_Bailuo_5'
    require(re.findall(r'JC_BAILUO mesh=(\w+) slots=(\d+) collision=(\d+) cast=(\d+)',log)==
            ([] if old else [(mesh,'5','0','0')]),'wrong south bed, material slots or collision')


def framing(log,old):
    prior=forward(log,False)
    # The two straight walks finish with an unobstructed quarter turn.
    # Validate the changed arm samples separately from the input trace.
    straight=prior[-240:]
    for turn in (142,220):
        arm=straight[turn:turn+4,-1]
        require(285<arm[0]<290 and 408<arm[-1]<410,'turn boom endpoints')
        if old:
            require((arm[1:]==arm[-1]).all(),'legacy boom')
        else:
            require(np.allclose(arm[1:3],arm[0]+np.array([48.,96.]),atol=.02),'quarter turn reach')
    # For forward travel compare the wet state alongside position,
    # support and input. The four eased samples differ by design.
    wet_trace=re.findall(r'JC_SHIGU_RUN step=\d+ .*? wet=([\d.]+)',log)
    require(len(wet_trace)==len(straight),'forward water samples')
    walk=np.column_stack((straight[:,:6],np.asarray(wet_trace,float)))
    reach=np.delete(straight,[143,144,221,222],axis=0)
    rows=re.findall(r'JC_BAILUO_RUN step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) yaw=([-\d.]+) '
                    r'floor=(\d) wet=([\d.]+) pitch=([-\d.]+) arm=([\d.]+) body=([-\d.]+) '
                    r'side=([-\d.]+) height=([-\d.]+)',log)
    require([int(r[0]) for r in rows]==list(range(240)),'strafe samples')
    state=np.asarray(rows,float)
    step,x,y,z,yaw,floor,wet,pitch,arm,body,side,height=state.T
    require(np.isfinite(state).all(),'non-finite viewpoint')
    for a,b,c,d,px,sign in ((100,116,135,160,1380,1),(188,203,216,235,-1610,-1)):
        run=slice(a,c+1)
        require(floor[run].all() and not wet[run].any() and (y[run]==y[a]).all() and
                (abs(z[run]-242.)<1).all() and x[a]==px and 250<(x[c]-x[a])*sign<255,'strafe drift')
        require((yaw[run]==90*sign).all() and yaw[d]==0 and pitch[c]==pitch[d]==-18
                and pitch[a]==-43 and 89<arm[a]<98 and arm[c]>400,'view or input')
        rise=np.diff(pitch[run])
        distance=np.diff(arm[run])
        require(rise.min()>=-.01 and distance.min()>=-.01,'camera reversal')
        if old:
            require(rise.max()>18 and distance.max()>270,'missing original jump')
        else:
            require(rise.max()<=5.51 and distance.max()<=48.01 and -32<pitch[b]<-20 and
                    200<arm[b]<245 and (body[run]>0).all() and
                    np.max(abs(height[run]/body[run]))<.22,'camera release or framing')
        print('root',px,'max pitch step',round(rise.max(),2),'max arm step',round(distance.max(),2),
              'settled',a+int(np.flatnonzero((arm[run]>400)&(pitch[run]==-18))[0]))
    return np.concatenate((prior[:-240],walk,reach,state[:,:7]))


def keys(base):
    approach(base,check_wall=surface,extra=framing)


def views(base):
    keys(base)
    for name,mask in pairs(base,extra=EAST+PLANK+COVE+BAY+REED+LOAM+FOOT+ROOT):
        bed=int(mask[220:775,:].sum())
        print(name,int(mask.sum()),bed)
        if name in ROOT[:2]:
            require(bed>8000,'south bed not visible')
        if name in ('Root_116','Root_203'):
            require(mask.sum()>180000,'missing transverse recovery')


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

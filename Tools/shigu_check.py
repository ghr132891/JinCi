"""South plinth stonework and occlusion response on both sides of the walk."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import require
from genxi_check import BAY, COVE, EAST, LOAM, PLANK, REED, crossing, surface as roots
from nanjian_check import pairs
from shenqing_check import keys as approach
from suimo_check import timing


FOOT=[f'Foot_{n:03d}' for n in (30,66,100,117,135,160,188,235)]


def surface(log,old):
    roots(log,False)
    require('-JinCiShiguStudy' in log and ('-JinCiOldShigu' in log)==old,'wrong edition')
    require(re.findall(r'JC_SHIGU feet=(\d+) triangles=(\d+) invalid=(\d+) collision=(\d+)',log)==
            ([] if old else [('7','23856','0','0')]),'stone geometry, clearance or collision')


def framing(log,old):
    prior=crossing(log,False)
    rows=re.findall(r'JC_SHIGU_RUN step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) yaw=([-\d.]+) '
                    r'floor=(\d) wet=([\d.]+) pitch=([-\d.]+) arm=([\d.]+) body=([-\d.]+) '
                    r'side=([-\d.]+) height=([-\d.]+)',log)
    require([int(r[0]) for r in rows]==list(range(240)),'plinth samples')
    state=np.asarray(rows,float)
    step,x,y,z,yaw,floor,wet,pitch,arm,body,side,height=state.T
    require(np.isfinite(state).all(),'non-finite viewpoint')
    for a,b,c,d,px,sign in ((100,117,135,160,1380,1),(188,204,212,235,-1610,-1)):
        run=slice(a,d+1)
        require(floor[run].all() and not wet[run].any() and (x[run]==px).all() and
                (abs(z[run]-242.)<1).all() and (y[c]-y[a])*sign>165,'footing or path')
        require(yaw[a]==yaw[c]==90*sign and yaw[d]==0 and 89<arm[a]<98 and
                arm[a]<arm[b]<arm[c]<arm[d] and arm[d]>400,'sweep or yaw')
        require(body[a]>0 and abs(side[a]/body[a])<.25 and
                pitch[c]==pitch[d]==-18 and (abs(height[a]/body[a])>.6)==old,'body or release')
        if old:
            require((pitch[run]==-18).all(),'unexpected old pitch')
        else:
            require(abs(height[a]/body[a])<.16 and -44<pitch[a]<pitch[b]<-18 and
                    np.min(np.diff(pitch[a:c+1]))>=-.01,'tilt or recovery')
        print('foot',px,'arm',arm[a],arm[c],arm[d],'pitch',pitch[a],pitch[b],pitch[c],
              'height',round(height[a]/body[a],3))
    return np.concatenate((prior,state[:,[0,1,2,3,4,5,8]]))


def keys(base):
    approach(base,check_wall=surface,extra=framing)


def views(base):
    keys(base)
    for name,mask in pairs(base,extra=EAST+PLANK+COVE+BAY+REED+LOAM+FOOT):
        stone=int(mask[250:770,:].sum())
        print(name,int(mask.sum()),stone)
        if name in FOOT[:2]:
            require(stone>8000,'plinth not visible')
        if name in ('Foot_100','Foot_188'):
            require(mask.sum()>180000,'camera did not reframe')
        if name in ('Reed_138','Loam_188'):
            require(stone>600,'plinth missing on player route')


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

"""Check south-bank cattail collars, dry footing and camera-relative warnings."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import require
from chengfang_check import BAY, COVE, EAST, PLANK, bearing, surface as supports
from nanjian_check import pairs
from shenqing_check import keys as approach
from suimo_check import timing


REED=[f'Reed_{n:03d}' for n in (30,66,102,127,138,188,206,235)]


def surface(log,old):
    supports(log,False)
    require('-JinCiSuiganStudy' in log and ('-JinCiOldSuigan' in log)==old,'wrong edition')
    if '-csvCaptureFrames=530' in log:
        require(log.count('JC_CHUGUANG meshes=')==int(not old),'frame zero callback')
    neck='0.420' if old else '0.910'
    require(re.findall(r'JC_SUIGAN far=(\d) stalks=(\d+) detached=(\d+) neck=([\d.]+)',log)==
            [(lod,'10','0',neck) for lod in '01'],'stem radius, collar position or wind seam')


def retreat(log,old):
    prior=bearing(log,False)
    rows=re.findall(r'JC_SUIGAN_RUN step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) yaw=([-\d.]+) '
                    r'vy=([-\d.]+) floor=(\d) warning=(\d) wet=([\d.]+) hint=\[(.*?)\]',log)
    require([int(r[0]) for r in rows]==list(range(240)),'south samples')
    state=np.asarray([r[:-1] for r in rows],float)
    step,x,y,z,yaw,vy,floor,warning,wet=state.T
    i=step>=119
    require(np.isfinite(state).all() and floor[i].all() and warning[i].all() and not wet[i].any()
            and (x[i]==1360.).all() and (abs(z[i]-242.)<2.).all()
            and y[i].min()>-3301 and y[i].max()<-3000,'dry bank')
    for a,b,c in ((127,138,146),(175,188,197)):
        require(y[b]>y[a]+35 and vy[b]>300 and vy[c]<-100 and y[c+9]<y[c],'approach and retreat')
    for start,end,angle,side,key in ((119,168,-90,'后方','W'),(170,215,0,'右侧','A'),(217,240,90,'前方','S')):
        for j in range(start,end):
            expected=('前方' if old else side)+'深水  ·  '
            expected+=f'按 {key} 远离水边  ·  入水限 3 秒' if not old and vy[j]>=60 else '入水后 3 秒内离开'
            require(yaw[j]==angle and rows[j][-1]==expected,f'wrong bearing or retreat at {j}')
    print('reed',y[i].max(),*(rows[j][-1] for j in (138,188,235)))
    return np.concatenate((prior,state[:,[0,1,2,3,4,5,6]]))


def keys(base):
    approach(base,check_wall=surface,extra=retreat)


def views(base):
    keys(base)
    for name,mask in pairs(base,extra=EAST+PLANK+COVE+BAY+REED):
        blades=int(mask[120:700,:].sum())
        edge=int(mask[570:785,:].sum())
        text=int(mask[605:645,470:810].sum())
        print(name,int(mask.sum()),blades,edge,text)
        if name in REED[:3]:
            require(blades>300,'missing near and middle distance reeds')
        if name in ('Bay_066','Bay_102'):
            require(edge>150,'missing pond silhouettes')
        if name in ('Reed_138','Reed_188'):
            require(text>250,'missing retreat advice')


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

"""Check the south shoreline after opening the crossing, including diagonal retreat."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import require
from suigan_check import BAY, COVE, EAST, PLANK, REED, retreat, surface as stalks
from nanjian_check import pairs
from shenqing_check import keys as approach
from suimo_check import timing


LOAM=[f'Loam_{n:03d}' for n in (30,66,102,127,138,188,206,235)]


def surface(log,old):
    stalks(log,False)
    require('-JinCiGenxiStudy' in log and ('-JinCiOldGenxi' in log)==old,'wrong edition')
    expected=[] if old else [('0','28','3360','0'),('1','28','2128','0')]
    require(re.findall(r'JC_GENXI far=(\d) roots=(\d+) triangles=(\d+) invalid=(\d+)',log)==expected,
            'loam footprint, wind or budget')


def crossing(log,old):
    prior=retreat(log,False)
    rows=re.findall(r'JC_GENXI_RUN step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) yaw=([-\d.]+) '
                    r'vy=([-\d.]+) floor=(\d) warning=(\d) wet=([\d.]+) phase=1 hint=\[(.*?)\]',log)
    require([int(r[0]) for r in rows]==list(range(240)),'south samples')
    state=np.asarray([r[:-1] for r in rows],float)
    step,x,y,z,yaw,vy,floor,warning,wet=state.T
    i=step>=119
    require(np.isfinite(state).all() and floor[i].all() and warning[i].all() and not wet[i].any()
            and (abs(x[i]+1740.)<.02).all() and (abs(z[i]-242.)<2.).all()
            and y[i].min()>-3301 and y[i].max()<-3000,'dry bank')
    for a,b,c in ((127,138,146),(175,188,197)):
        require(y[b]>y[a]+35 and vy[b]>300 and vy[c]<-100 and y[c+9]<y[c],'approach and retreat')
    for start,end,angle,side,key in ((119,168,180,'左侧','D'),(170,215,-135,'左后方','W+D'),(217,240,83,'前方','S')):
        for j in range(start,end):
            expected=('前方' if old else side)+'深水  ·  '
            expected+=f'按 {key} 远离水边  ·  入水限 3 秒' if not old and vy[j]>=60 else '入水后 3 秒内离开'
            require(yaw[j]==angle and rows[j][-1]==expected,f'wrong bearing or retreat at {j}')
    print('loam',y[i].max(),*(rows[j][-1] for j in (138,188,235)))
    return np.concatenate((prior,state[:,[0,1,2,3,4,5,6]]))


def keys(base):
    approach(base,check_wall=surface,extra=crossing)


def views(base):
    keys(base)
    for name,mask in pairs(base,extra=EAST+PLANK+COVE+BAY+REED+LOAM):
        blades=int(mask[120:700,:].sum())
        edge=int(mask[570:785,:].sum())
        text=int(mask[605:645,470:810].sum())
        print(name,int(mask.sum()),blades,edge,text)
        if name in LOAM[:3] or name in REED[:3]:
            require(blades>300,'missing near and middle distance reeds')
        if name=='Reed_030':
            require(mask[470:720,280:970].sum()>1500,'missing feet at the original camera')
        if name in ('Bay_066','Bay_102'):
            require(edge>150,'missing pond silhouettes')
        if name in ('Loam_138','Loam_188'):
            require(text>250,'missing retreat advice')
        if name in ('Reed_138','Reed_188','Loam_138','Loam_188'):
            # Gold glyphs must fit inside the ink strip, even for W+D.
            with Image.open(base/'after/keys/Saved/Guiting'/(name+'.png')) as image:
                panel=np.asarray(image.convert('RGB'),int)[605:649,410:870]
            r,g,b=panel.transpose(2,0,1)
            glyph=(r>145)&(g>100)&(r-b>46)
            _,x=np.where(glyph)
            require(len(x)>450 and x.min()>30 and x.max()<430,'retreat text overflow')
            require((panel[:,24:32].mean(axis=2)<80).mean()>.9 and
                    (panel[:,428:436].mean(axis=2)<80).mean()>.9,'narrow advice panel')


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

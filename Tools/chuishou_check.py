"""Rafter entry through the south chime, retreat and re-entry with A/W/E/S/D."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import require
from guilian_check import read, timing


def inspect(base,name,*,sight=False):
    log=read(base,name,True)
    updated=name not in ('before','Base01','Base04')
    new=sight or updated
    require(('-JinCiOldChuishou' in log)!=new,'edition')
    runs=2 if name in ('keys','before','after') else 1
    require(log.count('JC_RAFTERS ready=1')==runs,'gallery not ready')
    marker='JC_CHUISHOU pairs=3 triangles=15552 invalid=0 collision=0'
    require(log.count('JC_CHUISHOU pairs=')==log.count(marker)==(runs if new else 0),'mesh or collision')
    if sight:
        require(('-JinCiOldLingxi' in log)!=updated,'wing edition')
        require(log.count('JC_LINGXI slots=6 wings=2')==(runs if updated else 0),'wing materials')
    require('JC_SAVE ' not in log and 'JC_LOFT_FALL' not in log,'archive write or fall')
    return log


def route(base,name,*,sight=False):
    log=inspect(base,name,sight=sight)
    require('JC_CHUISHOU_END frames=480 gallery=1' in log and
            re.findall(r'JC_KNOT id=(\d+) mask=(\d+)',log)==[('2','4')],'duplicate or missed knot')
    samples=re.findall(r'JC_CHUISHOU_RUN i=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) '
                       r'floor=(\d) gallery=(\d) mask=(\d) hold=([.\d]+) active=(-?\d+) rain=([.\d]+) '
                       r'life=(\d+) goal=\[(.*?)\] prompt=\[(.*?)\]',log)
    data=np.array([s[:-2] for s in samples],float)
    require(data.shape==(480,11) and np.isfinite(data).all(),'missing or bad data')
    i,x,y,z,floor,loft,mask,hold,active,rain,hp=data.T
    require(np.array_equal(i,np.arange(480)) and np.all(floor[:440]) and np.all(floor[470:]) and
            np.array_equal(loft,(i<440)|(i>=462)) and np.allclose(z[:440],4692.15,atol=1),'landing')
    require(np.allclose([x[87],y[87],x[161],y[161],x[435],y[435]],
                        [1800,3076.55,2753.45,3076.55,1800,3950],atol=1.),'movement')
    require(np.array_equal(mask,4*((i>=226)&(i<440))) and np.all(hp==np.where(i<195,100,85)),
            'damage or knot restoration')
    require(hold[170]>.25 and hold[176]==0 and hold[194]>.3 and hold[195]==0 and
            abs(hold[225]-.767)<.002 and not hold[226:].any(),'cancel, damage, recovery or repeat')
    for j,prompt in ((8,'撤回平台'),(161,'站定长按 E'),(213,'站定长按 E'),(435,'三索复位'),(479,'撤回平台')):
        require(prompt in samples[j][-1],f'missing interaction {j}')
    drops=re.findall(r'JC_CHUISHOU_DROP mask=(\d) red=(\d) green=(\d) scale=([.\d]+)',log)
    if name=='before' and not sight:
        require(not drops and '沿回廊解开三索' in samples[8][-2],'legacy')
    else:
        for j,goal in ((8,'D 北索  ·  A 南索'),(18,'A 北索  ·  D 南索'),(66,'南索转角  ·  按 A'),
                       (87,'南索 11.0 m  ·  按 W'),(161,'站稳长按 E 0.8 秒'),(198,'等身形站稳'),
                       (226,'南索已解'),(435,'北索转角  ·  按 D'),(479,'D 北索  ·  A 南索')):
            require(goal in samples[j][-2],f'wrong direction or state {j}')
        require(drops and all((r,g)==('7','0') for m,r,g,s in drops if m=='0'),'silk reset')
        silk=np.array([[float(r),float(g),float(s)] for m,r,g,s in drops if m=='4'])
        require(len(silk)>=210 and np.all(silk[:3,:2]==[7,0]) and
                np.all(silk[-180:]==[3,4,1]) and drops[-1][:3]==('0','7','0'),'recoil or restoration')
        stretch=silk[silk[:,1]==4,2]
        require(np.all(np.diff(stretch)>=0.) and np.count_nonzero(stretch<1.)>=17,'cloth did not unroll')
    print(name,'PASS turn, short hold, damage reset, 1 release, repeat, retreat and return')
    return data


def views(base):
    old,new=[route(base,name) for name in ('before','after')]
    require(np.allclose(old,new,atol=.1,rtol=0.),'gameplay changed between captures')
    folders=[base/name/'Saved/Guilian' for name in ('before','after')]
    for folder in folders:
        require(sorted(p.name for p in folder.glob('Guilian_*.png'))==
                [f'Guilian_{i:04d}.png' for i in range(480)],'incomplete capture')

    def frame(folder,i):
        with Image.open(folder/f'Guilian_{i:04d}.png') as p:
            require(p.size==(1280,800),'resolution')
            return np.asarray(p.convert('RGB'),np.int16)[150:668]

    for i in (7,87,148,161,225,237,251,268,293,303,385,476):
        a,b=[frame(folder,i) for folder in folders]
        diff=abs(a-b).max(axis=2)>12
        center=b[:,360:830]
        silk=(center[:,:,1]>center[:,:,0]+21)&(center[:,:,2]>center[:,:,0]+12)&diff[:,360:830]
        print(i,'scene',diff.sum(),'changed cyan',silk.sum())
        if i in (148,161,225):
            require(diff.sum()>3000 and silk.sum()<1200,'closed pennant or early release')
        if i in (251,268,293,303):
            require(silk.sum()>9000,'sash missing')
        if i==476:
            require(silk.sum()<1200,'stale sash after re-entry')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=['views','keys','timing'])
    args=parser.parse_args()
    if args.mode=='keys':
        route(args.base,'keys')
    elif args.mode=='views':
        views(args.base)
    else:
        for name in ('Base01','New02','New03','Base04'):
            inspect(args.base,name)
        timing(args.base,keep_lotus=True,point='silk')

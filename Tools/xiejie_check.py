"""Compare the palace stair on both legs of one uninterrupted keyboard walk."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import require
from guilian_check import archive, read, timing


def inspect(base,name):
    log=read(base,name,True)
    active=name not in ('before','Base01','Base04')
    require(('-JinCiOldXiejie' in log)!=active,'wrong stair edition')
    require('JC_YINDENG lamps=2 arches=2' in log and 'JC_LANLIAN tris=' in log,
            'old lamps or bridge caps missing')
    sections=re.findall(r'JC_XIEJIE fronds=(\d+) tris=(\d+) invalid=0 collision=0 shadow=0',log)
    require(log.count('JC_XIEJIE fronds=')==len(sections)==int(active),'stair component')
    if active:
        fronds,tris=map(int,sections[0])
        require(fronds>=60 and 30000<=tris<=56000,'fern density or geometry budget')
    return log


def run(base,name):
    log=inspect(base,name)
    require('JC_XIEJIE_END frames=450 rest=0' in log and 'JC_SAVE ' not in log,'save or end state')
    require(('-JinCiXiejieKeys' in log)==(name=='keys'),'incorrect rendering mode')
    events=re.findall(r'JC_XIEJIE_RUN i=(\d+) x=([-.\d]+) y=([-.\d]+) z=([-.\d]+) '
                      r'floor=(\d) depth=(\d) goal=\[(.*?)\]',log)
    require(len(events)==450,'missing samples')
    data=np.asarray([row[:-1] for row in events],float)
    require(np.isfinite(data).all() and np.array_equal(data[:,0],np.arange(450)),'incomplete route')
    _,x,y,z,floor,depth=data.T
    require(np.max(abs(x))<1. and np.all(floor==1),'drift or lost ground')
    require(np.all(np.diff(y[:180])<=0.) and np.all(np.diff(y[180:])>=0.)
            and np.allclose(y[[0,165,340]],[-470.,-3263.45,-470.],atol=2.)
            and np.allclose(z[[0,165,340]],[92.15,-607.85,92.15],atol=1.),'W/S round trip')
    require(np.array_equal(depth,y< -2950.) and np.sum(abs(np.diff(depth)))==2,'B1 transition')
    for i,row in enumerate(events):
        goal='过桥入殿    /    桥心可选支路'
        if depth[i]:
            goal='依壁画转动四尊兽首'
        elif y[i]<-620. and name!='before':
            goal='沿铜楔下水宫  ·  按 W' if i<180 else '上阶回桥心  ·  按 S'
        require(row[-1]==goal,f'{name} frame {i} unexpected objective {row[-1]}')
    print(name,'PASS continuous descent, B1 objective, return, no journal writes')
    return data


def views(base):
    old,new=[run(base,name) for name in ('before','after')]
    require(np.allclose(old,new,atol=.1,rtol=0),'stair collision changed')
    folders=[base/name/'Saved/Guilian' for name in ('before','after')]
    for folder in folders:
        require(sorted(p.name for p in folder.glob('Guilian_*.png'))==
                [f'Guilian_{i:04d}.png' for i in range(450)],'incomplete capture')

    def frame(folder,i):
        with Image.open(folder/f'Guilian_{i:04d}.png') as image:
            require(image.size==(1280,800),'capture size')
            return np.asarray(image.convert('RGB'),dtype=np.int16)

    for i in (20,50,80,115,165,220,265,305,377,406,439):
        change=abs(frame(folders[1],i)-frame(folders[0],i)).max(axis=2)>12
        scene=change[145:705].sum()
        hud=change[58:90,920:1240].sum()
        print(i,'changed scene and goal pixels',scene,hud)
        if i in (50,80,265,377,406,439):
            require(scene>3000,'missing step relief')
        if i<360:
            require(hud<40 if i==165 else hud>180,'objective visibility')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=['views','keys','archive','timing'])
    args=parser.parse_args()
    if args.mode=='keys':
        run(args.base,'keys')
    elif args.mode=='views':
        views(args.base)
    elif args.mode=='archive':
        for name in ('Write','Resume'):
            inspect(args.base,name)
        archive(args.base)
    else:
        for name in ('Base01','New02','New03','Base04'):
            inspect(args.base,name)
        timing(args.base,keep_lotus=True,point='descent')

"""North arm, lift, upper platform, optional rubbing and loft entry."""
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
    require(('-JinCiOldLinglan' in log)!=active,'wrong upper deck edition')
    for token in ('JC_LINGLAN_GROVE visible=SM_Linglan shade=SM_LinglanShade',
                  'JC_BAIXI tile=2_1 tips=M_BaixiTips shade=SM_LinglanShade collision=0 old=0',
                  'JC_LINGLAN tris=36992 invalid=0 collision=0 shadow=0'):
        require(log.count(token)==int(active),token)
    require(log.count('JC_BAIXI tile=2_1 ')==1 and 'JC_XIEJIE fronds=90' in log
            and 'JC_LANLIAN tris=57088' in log,'companion assets')
    return log


def run(base,name):
    log=inspect(base,name)
    require('JC_LINGLAN_END frames=450 gallery=1' in log and 'JC_SAVE ' not in log,'journal or arrival')
    require(log.count('JC_FENGSUI_USE upper=1 seconds=2.65 signs=2')==1 and
            log.count('JC_RAFTERS ready=1')==1,'vent and loft must activate once')
    events=re.findall(r'JC_LINGLAN_RUN i=(\d+) x=([-.\d]+) y=([-.\d]+) z=([-.\d]+) '
                      r'floor=(\d) gust=(\d) gallery=(\d) goal=\[(.*?)\] prompt=\[(.*?)\]',log)
    require(len(events)==450,'truncated route')
    data=np.asarray([r[:-2] for r in events],float)
    step,x,y,z,floor,gust,loft=data.T
    require(np.isfinite(data).all() and np.array_equal(step,np.arange(450)),'route order')
    require(np.all(floor[:99]) and np.all(gust[100:178]) and not np.any(gust[181:]) and
            np.all(floor[182:376]) and np.all(floor[400:]),'lost footing')
    require(abs(y[94]-2083.)<2 and np.allclose(data[184,1:4],(2210.,2351.,1492.),atol=2.)
            and abs(x[264]-3363.)<2. and np.array_equal(loft,step>=376),'unexpected landing')
    for i,text in ((94,'乘风登上三层'),(203,'拓印  ·  上层风铃'),(264,'入梁廊'),(420,'撤回平台')):
        require(text in events[i][-1],f'missing prompt {i}')
    if name=='before':
        require('莲心' in events[20][-2] and '按 S' in events[20][-2],'return control')
    else:
        for row in events[16:82]:
            require('北风眼' in row[-2] and '按 W' in row[-2],'wrong northward cue')
        for i,text in ((94,'北风眼  ·  乘风'),(110,'乘风登高梁'),(184,'梁廊入口 13.0 m'),
                       (232,'梁廊入口 6.2 m'),(264,'梁廊入口  ·  寻三索'),(420,'沿回廊解开三索')):
            require(text in events[i][-2],f'wrong objective {i}')
    print(name,'PASS W/E north vent, landing, rubbing prompt, W/E gallery, no journal writes')
    return data


def views(base):
    old,new=[run(base,name) for name in ('before','after')]
    require(np.allclose(old,new,atol=.1,rtol=0),'different flight or collision')
    folders=[base/name/'Saved/Guilian' for name in ('before','after')]
    for folder in folders:
        require(sorted(p.name for p in folder.glob('Guilian_*.png'))==
                [f'Guilian_{i:04d}.png' for i in range(450)],'incomplete capture')

    def frame(folder,i):
        with Image.open(folder/f'Guilian_{i:04d}.png') as image:
            require(image.size==(1280,800),'resolution')
            return np.asarray(image.convert('RGB'),dtype=np.int16)
    for i in (20,65,135,190,232,252,316,340,420):
        delta=abs(frame(folders[1],i)-frame(folders[0],i)).max(axis=2)>12
        scene=delta[145:705].sum()
        hud=delta[58:90,920:1240].sum()
        print(i,'scene and goal pixels',scene,hud)
        if i in (135,190,232,252,316,340):
            require(scene>5000,'missing tree or lattice change')
        if i in (20,65,190,232):
            require(hud>100,'missing route objective')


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
        timing(args.base,keep_lotus=True,point='upper')

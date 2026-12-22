"""Follow the keyboard route from the gallery to the chime and back."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import require
from guilian_check import read, timing


def inspect(base,name):
    log=read(base,name,True)
    active=name in ('keys','after','New02','New03')
    visible='SM_Taibai' if active else 'SM_Linglan'
    require(('-JinCiOldTaibai' in log)!=active and log.count('JC_LINGLAN_GROVE ')==1 and
            f'JC_LINGLAN_GROVE visible={visible} shade=SM_LinglanShade' in log,'terrace edition')
    require(log.count('JC_BAIXI tile=2_1 tips=M_BaixiTips shade=SM_LinglanShade collision=0 old=0')==1,
            'leaf material, shadow or collision')
    return log


def route(base,name):
    log=inspect(base,name)
    require('JC_CHUISHOU_END frames=330 gallery=1' in log and 'JC_SAVE ' not in log and
            log.count('JC_RAFTERS ready=1')==2,'gallery return or journal')
    require(re.findall(r'JC_RUBBING id=5 count=(\d+) new=(\d)',log)==[('1','1'),('1','0')],
            'missing or duplicate page')
    events=re.findall(r'JC_TAIBAI_RUN i=(\d+) x=([-.\d]+) y=([-.\d]+) z=([-.\d]+) '
                      r'floor=(\d) gallery=(\d) known=(\d) goal=\[(.*?)\] prompt=\[(.*?)\]',log)
    require(len(events)==330,'incomplete trace')
    data=np.array([e[:-2] for e in events],float)
    i,x,y,z,floor,gallery,known=data.T
    require(np.isfinite(data).all() and np.array_equal(i,np.arange(330)) and
            np.array_equal(gallery,(i<6)|(i>=262)) and np.array_equal(known,i>=149),'state transitions')
    deck=slice(20,262)
    require(np.all(floor[deck]) and np.allclose(y[deck],2330.,atol=1.) and
            np.allclose(z[deck],1492.,atol=1.) and abs(x[148]-2470)<115 and
            abs(x[250]-x[30])<10,'deck path')
    for frame,prompt in ((1,'撤回平台'),(31,'入梁廊'),(148,'拓印  ·  上层风铃'),
                         (162,'回看  ·  上层风铃'),(255,'入梁廊'),(308,'撤回平台')):
        require(prompt in events[frame][-1],f'prompt at {frame}')
    if name!='before':
        for frame,goal in ((12,'已回木台'),(24,'按 S'),(77,'按 W'),(148,'可拓印'),(255,'梁廊入口')):
            require(goal in events[frame][-2],f'goal at {frame}')
        require(not any('补拓' in e[-2] for e in events[149:]),'stale page cue')
    print(name,'entry / desk / return X',x[30],x[148],x[250],'collected once')
    return data


def views(base):
    a,b=[route(base,name) for name in ('before','after')]
    require(np.allclose(a,b,rtol=0,atol=.1),'route mismatch')
    folders=[base/name/'Saved/Guilian' for name in ('before','after')]
    for folder in folders:
        require(len(list(folder.glob('Guilian_*.png')))==330,'missing frames')
    for frame in (19,24,40,56,65,78,118,148,194,216,242,259,320):
        images=[np.asarray(Image.open(f/f'Guilian_{frame:04}.png').convert('RGB'),dtype=np.int16)
                for f in folders]
        require(all(im.shape==(800,1280,3) for im in images),'capture size')
        delta=np.abs(images[0]-images[1]).max(axis=2)
        pixels=np.count_nonzero(delta[100:520,680:]>12)
        print(frame,'upper right changed pixels',pixels)
        if frame==24:
            require(pixels>3000,'no visible variation on return')
        if frame==320:
            require(delta[150:560].mean()<2,'unexpected change inside gallery')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=['views','keys','timing'])
    args=parser.parse_args()
    if args.mode=='timing':
        for name in ('Base01','New02','New03','Base04'):
            inspect(args.base,name)
        timing(args.base,keep_lotus=True,point='upper')
    elif args.mode=='keys':
        route(args.base,'keys')
    else:
        views(args.base)

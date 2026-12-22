"""Follow the keyboard route from the gallery to the chime and back."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import require
from guilian_check import read, timing


def inspect(base,name,ridge=False):
    log=read(base,name,True)
    active=name in ('keys','recover','after','New02','New03')
    if ridge:
        require(('-JinCiOldLingcui' in log)!=active and '-JinCiOldTaibai' not in log,'ridge edition')
        expected=['SM_Cengbai_Ridge_E0','SM_Lingcui_Ridge_E1' if active else 'SM_Cengbai_Ridge_E1']
        rows=re.findall(r'JC_DONGBAI mesh=(\w+) tips=M_BaixiTips shadow=0 collision=0',log)
        require(sorted(rows)==expected and log.count('JC_DONGBAI mesh=')==2,'ridge meshes')
        crown='SM_LingcuiSprays' if active else 'SM_QinianSprays'
        require(log.count(f'JC_CYPRESS_CROWN mesh={crown} twig=M_QinianTwig spray=M_QinianSpray collision=0')==1,
                'eave crown or materials')
        active=True
    visible='SM_Taibai' if active else 'SM_Linglan'
    require(('-JinCiOldTaibai' in log)!=active and log.count('JC_LINGLAN_GROVE ')==1 and
            f'JC_LINGLAN_GROVE visible={visible} shade=SM_LinglanShade' in log,'terrace edition')
    require(log.count('JC_BAIXI tile=2_1 tips=M_BaixiTips shade=SM_LinglanShade collision=0 old=0')==1,
            'leaf material, shadow or collision')
    return log


def route(base,name,ridge=False):
    log=inspect(base,name,ridge)
    extra=80 if name=='recover' else 0
    require(f'JC_CHUISHOU_END frames={330+extra} gallery=1' in log and 'JC_SAVE ' not in log and
            log.count('JC_RAFTERS ready=1')==2,'gallery return or journal')
    require(re.findall(r'JC_RUBBING id=5 count=(\d+) new=(\d)',log)==[('1','1'),('1','0')],
            'missing or duplicate page')
    events=re.findall(r'JC_TAIBAI_RUN i=(\d+) x=([-.\d]+) y=([-.\d]+) z=([-.\d]+) '
                      r'floor=(\d) gallery=(\d) known=(\d) goal=\[(.*?)\] prompt=\[(.*?)\]',log)
    require(len(events)==330+extra,'incomplete trace')
    data=np.array([e[:-2] for e in events],float)
    i,x,y,z,floor,gallery,known=data.T
    require(np.isfinite(data).all() and np.array_equal(i,np.arange(330+extra)) and
            np.array_equal(gallery,(i<6)|(i>=262+extra)) and np.array_equal(known,i>=149+extra),'state transitions')
    deck=slice(20,262+extra)
    require(np.all(floor[deck]) and np.allclose(y[deck],2330.,atol=1.) and
            np.allclose(z[deck],1492.,atol=1.) and abs(x[148+extra]-2470)<115 and
            abs(x[250+extra]-x[30])<(140 if extra else 10),'deck path')
    for frame,prompt in ((1,'撤回平台'),(31,'入梁廊'),(148,'拓印  ·  上层风铃'),
                         (162,'回看  ·  上层风铃'),(255,'入梁廊'),(308,'撤回平台')):
        if frame>=148: frame+=extra
        require(prompt in events[frame][-1],f'prompt at {frame}')
    if ridge or name!='before':
        for frame,goal in ((12,'已回木台'),(24,'按 S'),(77,'按 W'),(148,'可拓印'),(255,'梁廊入口')):
            if frame>=148: frame+=extra
            require(goal in events[frame][-2],f'goal at {frame}')
        require(not any('补拓' in e[-2] for e in events[149+extra:]),'stale page cue')
    if ridge:
        require(('按住 Ctrl' in events[121][-2])==(name!='before'),'slowdown cue')
        if extra:
            require(x[162]<2180 and '按 S' in events[162][-2],'missed return instruction')
            require('按住 Ctrl' in events[175][-2] and '按住 Ctrl' not in events[186][-2]
                    and np.allclose(np.diff(x[185:202]),8.,atol=.2),'slow key or cue')
    print(name,'entry / desk / return X',x[30],x[148+extra],x[250+extra],'collected once')
    return data


def views(base,ridge=False):
    a,b=[route(base,name,ridge) for name in ('before','after')]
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
        if ridge and frame in (24,56,216):
            x=320 if frame==56 else 640
            colors=[im[170:410,x:x+320] for im in images]
            def bright(im):
                r,g,b=im.transpose(2,0,1)
                return np.count_nonzero((g>130)&(g>r)&(g>1.6*b))
            before,after=map(bright,colors)
            print('bright green',before,after,'mean green',*[round(im[:,:,1].mean(),1) for im in colors])
            require(before>4000 and after<before*.88,'bright foliage still merges')
            require(colors[1][:,:,1].mean()>colors[0][:,:,1].mean()*.64,'lost midtones')
        if frame==320:
            require(delta[150:560].mean()<2,'unexpected change inside gallery')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=['views','keys','timing'])
    parser.add_argument('--lingcui',action='store_true')
    args=parser.parse_args()
    if args.mode=='timing':
        for name in ('Base01','New02','New03','Base04'):
            inspect(args.base,name,args.lingcui)
        timing(args.base,keep_lotus=True,point='upper')
    elif args.mode=='keys':
        route(args.base,'keys',args.lingcui)
        if args.lingcui: route(args.base,'recover',True)
    else:
        views(args.base,args.lingcui)

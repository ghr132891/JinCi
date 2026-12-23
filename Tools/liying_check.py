"""Paired bridge landing, exposed stones, stair steering and timing checks."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image
from check_playtest import require
from linying_check import check as winch
from tingguang_check import FRAMES, path, measure
from zhuji_check import inspect


def geometry(log,old):
    require(('-JinCiOldLiying' in log)==old and log.count('JC_LISHENG q=')==4,'edition')
    crowns=re.findall(r'JC_LIYING_STONE q=(\d+) near=(\d+) far=(\d+) invalid=(\d+)',log)
    require(crowns==([] if old else [(str(i),'55','55','0') for i in range(4)]),'stone crown drift')
    require(log.count('JC_LIYING q=')==(0 if old else 8),'missing stone sector')


def keys(base):
    data={}
    headless='-nullrhi' in (base/'before.log').read_text(errors='replace')
    for name in ('before','after','back','left','right'):
        log=(base/f'{name}.log').read_text(errors='replace')
        old=name=='before'
        geometry(log,old)
        require(inspect(log,True)==(105948 if old else 106748),'bed geometry')
        data[name]=path(base,name,gravel='liying',headless=headless)
        turn=name in ('left','right')
        require(('-JinCiLiyingTurn' in log)==turn,'mouse route')
        cues={int(k):g for k,g in re.findall(r'JC_TINGGEN_RUN shot=2 step=(\d+) active=4 known=1 goal=\[(.*?)\]',log)}
        if turn:
            tip=('鼠标左转' if name=='left' else '鼠标右转')+'  ·  对准白阶'
            require(all(cues[i]==tip for i in range(61,65)),'wrong mouse direction')
            x,y,z=data[name][210:276,2:5].T
            require(np.max(abs(x-1450.))<205. and np.all(np.diff(y)>0.) and
                    np.min(np.diff(z))>=-1.,'lost stair')
            print(tip,'max offset cm',round(float(np.max(abs(x-1450.))),2))
        for i in (48,58,67,85,105,119):
            require(cues[i].startswith('上白阶') and cues[i].endswith('按 W'),'cue recovery')
    require(np.allclose(data['before'],data['after'],rtol=0,atol=.1),'route drift')


def images(base,folder,prefix,frames):
    for side in ('before','after'):
        root=base/side/folder
        require({p.name for p in root.glob('*.png')}=={f'{prefix}_{i:04d}.png' for i in frames},'frame set')
    for i in frames:
        pair=[]
        for side in ('before','after'):
            with Image.open(base/side/folder/f'{prefix}_{i:04d}.png') as im:
                require(im.size==(1280,800) and np.asarray(im.convert('L')).std()>8,'invalid capture')
                pair.append(np.asarray(im.convert('RGB'),np.int16))
        diff=abs(pair[1]-pair[0])
        changed=int((diff[130:720].max(axis=2)>12).sum())
        print(i,'mean',round(float(diff.mean()),4),'changed',changed)
        require(diff.mean()<3.,'unexpected overall drift')
        yield changed


def views(base):
    keys(base)
    counts=dict(zip(FRAMES,images(base,'Saved/Nizong','Nizong',FRAMES)))
    require(min(counts[i] for i in (132,147,163,179))>80,'no curved leaves')


def ranges(base):
    results=[]
    for side in ('before','after'):
        paths,log=winch(base/side,'keys',piers=True)
        geometry(log,side=='before')
        events=re.findall(r'JC_LINYING_RANGE shot=(\d+) step=(\d+) visible=(\d+) far=(\d+)',log)
        results.append((paths,events))
    (a,old),(b,new)=results
    require(len(old)==386 and old==new and len(a)==len(b)==14,'LOD drift')
    for x,y in zip(a,b):
        require(np.allclose(x[:,1:],y[:,1:],atol=.05,rtol=0),'winch route drift')
    print(len(new),'matched visibility and LOD samples')


def landing(base):
    ranges(base)
    frames=range(41,51)
    for side in ('before','after'):
        log=(base/side/'keys.log').read_text(errors='replace')
        require('-JinCiLiyingStudy' in log and '-nullrhi' not in log,'render required')
    list(images(base,'keys/Saved/Guiting','Landing',frames))


def timing(base):
    cameras=[measure(base,n,gravel='liying') for n in ('Base01','New02','New03','Base04')]
    require(np.allclose(cameras,cameras[0],atol=1,rtol=0),'view drift')


if __name__=='__main__':
    actions={'keys':keys,'views':views,'ranges':ranges,'landing':landing,'timing':timing}
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=actions)
    args=parser.parse_args()
    actions[args.mode](args.base)
    print('PASS',args.mode)

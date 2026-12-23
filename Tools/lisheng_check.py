"""Compare exposed gravel, mouse alignment and the whole bridge route."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image
from check_playtest import require
from tingguang_check import FRAMES, path, measure
from zhuji_check import inspect


def keys(base):
    results={}
    for name in ('before','after','back','left','right'):
        log=(base/f'{name}.log').read_text(errors='replace')
        headless='-nullrhi' in (base/'before.log').read_text(errors='replace')
        results[name]=path(base,name,gravel=True,headless=headless)
        require(re.findall(r'JC_LISHENG q=(\d+)',log)==([] if name=='before' else list('0123')),'detail selection')
        require(inspect(log,True)==(105588 if name=='before' else 105948),'bed geometry')
    require(np.allclose(results['before'],results['after'],rtol=0,atol=.1),'route drift')
    for name in ('back','left','right'):
        require(np.allclose(results[name][180:],results['after'][180:],rtol=0,atol=.1),'rubbing drift')


def views(base):
    keys(base)
    counts=[]
    for name in ('before','after'):
        folder=base/name/'Saved/Nizong'
        require({p.name for p in folder.glob('*.png')}=={f'Nizong_{i:04d}.png' for i in FRAMES},'capture set')
    for i in FRAMES:
        pair=[]
        for name in ('before','after'):
            with Image.open(base/name/'Saved/Nizong'/f'Nizong_{i:04d}.png') as im:
                require(im.size==(1280,800) and np.asarray(im.convert('L')).std()>8,'invalid capture')
                pair.append(np.asarray(im.convert('RGB'),dtype=np.int16))
        diff=np.abs(pair[1]-pair[0])
        changed=int((diff[130:720].max(axis=2)>12).sum())
        print(i,'mean',round(float(diff.mean()),4),'changed',changed)
        require(diff.mean()<3.,'unexpected overall change')
        if 120<i<180:
            counts.append(changed)
    require(min(counts)>1200,'missing gravel detail')


def ranges(base):
    from linying_check import check
    series=[]
    for name in ('before','after'):
        paths,log=check(base/name,'keys',piers=True)
        require(('-JinCiOldLisheng' in log)==(name=='before') and
                ('JC_LISHENG q=' in log)==(name=='after'),'range selection')
        lod=re.findall(r'JC_LINYING_RANGE shot=(\d+) step=(\d+) visible=(\d+) far=(\d+)',log)
        series.append((paths,lod))
    (a,lod_a),(b,lod_b)=series
    require(len(lod_a)==len(lod_b)==386 and len(a)==len(b)==14,'incomplete sweep')
    require([row[:3] for row in lod_a]==[row[:3] for row in lod_b],'visibility or sampling drift')
    # The nearest point of the mesh bounds changes with the rock profile.
    # Accept only an isolated intermediate count within an existing transition.
    shifts=0
    for i,(old,new) in enumerate(zip(lod_a,lod_b)):
        if old==new:
            continue
        require(0<i<len(lod_a)-1 and old[0]==lod_a[i-1][0]==lod_a[i+1][0] and
                lod_a[i-1]==lod_b[i-1] and lod_a[i+1]==lod_b[i+1],'persistent shift')
        lo,hi=sorted((int(lod_a[i-1][3]),int(lod_a[i+1][3])))
        require(lo<=int(old[3])<=hi and lo<=int(new[3])<=hi and
                abs(int(old[3])-int(new[3]))==1,'new LOD oscillation')
        print('intermediate count',old,'to',new)
        shifts+=1
    require(shifts<=1,'multiple changes in transition timing')
    for x,y in zip(a,b):
        require(np.allclose(x[:,1:],y[:,1:],atol=.05,rtol=0),'winch route drift')
    print(len(lod_b),'matched visibility samples, differing far counts',shifts)


def timing(base):
    cameras=[measure(base,n,gravel=True) for n in ('Base01','New02','New03','Base04')]
    require(np.allclose(cameras,cameras[0],atol=1,rtol=0),'view drift')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('views','keys','timing','ranges'))
    args=parser.parse_args()
    {'views':views,'keys':keys,'timing':timing,'ranges':ranges}[args.mode](args.base)
    print('PASS',args.mode)

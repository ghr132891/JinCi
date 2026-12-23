"""Check the seven north cypresses, locked seal attempts and both bell routes."""
from pathlib import Path
import argparse
import re

import numpy as np
from PIL import Image

from check_playtest import require
from liangcai_check import check as pavilion
from zhusheng_check import RUN, timings


def check(base,name,timed=False,*,tingzhen=True,shushao=False):
    paths,text=pavilion(base,name,timed,tingzhen=tingzhen,keep_beams=True)
    new=name in ('keys','after') or name.startswith('New')
    require('-JinCiZhongbaiStudy' in text and ('-JinCiOldZhongbai' in text)!=new,'grove switch')
    mesh='Shushao' if shushao else 'Zhongbai'
    require(text.count(f'JC_ZHONGBAI mesh=SM_{mesh}_1_1 tips=M_BaixiTips cast=0 collision=0')==int(new)
            and text.count('JC_BAIXI tile=1_1 tips=M_BaixiTips shade=SM_BaixiShade_1_1 collision=0 old=0')==1
            and text.count('JC_LANGBAI mesh=SM_Langbai_')==2,'north tree, shade or south trees')
    if timed:
        return paths,text
    rows=re.findall(r'JC_ZHONGBAI_RUN step=(\d+) lock=(-?\d+) range=([-.\d]+) gap=(-?\d+) '
                    r'breath=([\d.]+) motion=(\d+) aim=(-?\d+)',text)
    require([int(row[0]) for row in rows]==list(range(30,180)),'missing seal events')
    step,lock,dist,gap,breath,motion,aim=np.array(rows,float).T
    states=paths[6]
    require(np.array_equal(lock,states[:,16]) and (states[:,15]==100).all(),'lock or health mismatch')
    require((lock[:8]==-1).all() and (lock[8:102]==lock[8]).all() and lock[8] in (0,1)
            and lock[-1]==-1,'lost or sticky F lock')
    target=int(lock[8])
    require((states[:,14-target]==100).all(),'other seal damaged')
    for d,g in zip(dist,gap):
        require(g==(-1 if not new or d<0 or d>850 else max(0,np.ceil((d-460)/10))),'wrong distance hint')
    require(dist[18]>700 and 320<dist[88]<460,'out / in range clicks')
    require(breath[18]==(100 if new else 88) and motion[18]==(0 if new else 3) and aim[18]==-1,
            'first click spent breath or triggered a swing')
    require(motion[88]==3 and aim[88]==target and breath[88]==88,'valid cast lost')
    require((states[:89,13+target]==100).all() and (states[95:,13+target]==75).all(),'wrong impact')
    notes=[row[-1] for row in RUN.findall(text) if row[1]=='6']
    require(('气力保留' in notes[18])==new and not any('气力保留' in s for s in notes[60:]),'stale feedback')
    print(name,'lock',target,'distance',dist[18],dist[88],'breath',breath[18],breath[88],
          'mist',states[-1,13:15],'unlock',step[np.flatnonzero((step>130)&(lock<0))[0]])
    return paths,text


def views(base):
    old,new=[check(base,name)[0] for name in ('before','after')]
    for a,b in zip(old,new):
        require(np.allclose(a[:,1:],b[:,1:],atol=.05,rtol=0),'changed camera, route or combat')
    for name in ('before','after'):
        files=(base/name/'Saved/Zhusheng').glob('Zhusheng_*.png')
        require(sorted(f.name for f in files)==[f'Zhusheng_{n:04d}.png' for n in range(600)],'frame sequence')

    def frame(name,n):
        with Image.open(base/name/'Saved/Zhusheng'/f'Zhusheng_{n:04d}.png') as im:
            require(im.size==(1280,800),'study size')
            return np.asarray(im.convert('RGB'),dtype=np.int16)

    for n in (20,56,82,540,561):
        mask=np.abs(frame('after',n)-frame('before',n)).max(axis=2)>12
        print(n,'changed pixels upper / lower',mask[:400].sum(),mask[400:].sum())
        if n==56:
            require(mask[:400].sum()>1000,'no change behind bell')
        if n in (540,561):
            require(mask[680:720,330:950].sum()>150,'missing lock HUD')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path)
    p.add_argument('mode',choices=['views','keys','timing'])
    args=p.parse_args()
    if args.mode=='timing':
        timings(args.base,tingzhen=True,sample_route=check)
    elif args.mode=='keys':
        check(args.base,'keys')
    else:
        views(args.base)

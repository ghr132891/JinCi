"""Check panorama residency, the opening reflection and safe deck retreat in UE."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image
from check_playtest import require
from guiting_check import RUN, timings
from luochao_check import sample


def frame(base,name,index):
    file=base/name/'Saved/Guiting'/f'Guiting_{index:04d}.png'
    with Image.open(file) as im:
        require(im.size==(1280,800),'unexpected resolution')
        return np.asarray(im.convert('RGB'),np.int16)


def changed(a,b):
    return int((np.abs(a-b).max(axis=2)>12).sum())


def maps(text,name,new):
    levels={int(i):tuple(map(int,mips)) for i,*mips in re.findall(
        r'JC_CHENGBO step=(\d+) hall=(\d+) spring=(\d+) shore=(\d+) stone=(\d+) leaf=(\d+)',text)}
    require(all(i in levels for i in range(61)),'missing texture readings')
    requested={s:(int(n),int(b)) for s,n,b in re.findall(
        r'JC_CHENGBO_MAP name=(\w+) max=(\d+) bytes=(\d+)',text)}
    require('-JinCiChengboStudy' in text and ('-JinCiOldChengbo' in text)!=new,'version')
    if new:
        shore = ('T_PuzhaoShore' if 'JC_PUZHAO pair=1' in text else
                 'T_TingzhaoShore' if 'JC_TINGZHAO pair=1' in text else 'T_TaitingShore')
        names=['T_Court','T_Spring_N',shore,'T_YiheContact']
        require(set(requested)==set(names),'unexpected map list')
        targets=[requested[s][0] for s in names]
        require(all(t>7 for t in targets),'missing high resolution textures')
        require(all([levels[i][k] for k in (0,1,2,4)]==targets for i in range(30,61)),
                'late or evicted panorama, normal, shoreline or leaf map')
        if 275 in levels:
            dry=text.split('JC_CHENGBO step=160 ',1)[1].split('JC_CHENGBO step=275 ',1)[0]
            require('JC_CHENGBO_MAP' not in dry,'renewing after drain')
        print(name,'full texture bytes',sum(b for n,b in requested.values()))
    else:
        require(not requested,'preload in reference')
    print(name,'mips at steps 0, 30, 60',levels[0],levels[30],levels[60])


def run(base,name,timed=False):
    paths,text=sample(base,name,timed,keep_dial=True)
    new=name in ('after','keys') or name.startswith('New')
    if name!='keys':
        maps(text,name,new)
    if not timed:
        held=paths[2][:,12].astype(bool)
        goals=[row[-2] for row in RUN.findall(text) if row[1]=='2']
        require(held.any() and not held[-1],'bridge still held')
        for active,goal in zip(held,goals):
            if active:
                require('离桥即收' in goal and ('按 S 先回北台' in goal)==new,'north retreat')
            else:
                require('离桥即收' not in goal,'stale exit hint')
    return paths,text


def opening(base):
    for s in ('before','after','repeat'):
        log=(base/f'{s}.log').read_text(errors='replace')
        require('LogExit: Exiting.' in log and not re.search(
                'JC_FAIL|: Error:|Ensure condition failed|JC_SAVE |JC_LOAD ',log),'opening failure')
        maps(log,s,s!='before')
    for i in (0,2,4,5,8,12):
        a,b,c=[frame(base,s,i) for s in ('before','after','repeat')]
        count=changed(b,c)
        print('frame',i,'old vs new',changed(a,b),'two new runs',count)
        require(count<6000,'large variation between new captures')


def views(base):
    old,new=[run(base,s)[0] for s in ('before','after')]
    for a,b in zip(old,new):
        require(np.allclose(a[:,1:],b[:,1:],atol=.05,rtol=0),'route mismatch')
    for s in ('before','after'):
        require(sorted(p.name for p in (base/s/'Saved/Guiting').glob('Guiting_*.png'))==
                [f'Guiting_{i:04d}.png' for i in range(460)],'missing images')
    for i in (1,8,56,126,245,376,458):
        a,b=[frame(base,s,i) for s in ('before','after')]
        print('frame',i,'changed',changed(a,b))
        if i==245:
            require(changed(a[:110,905:],b[:110,905:])>300,'retreat cue missing')
            require(changed(a[110:],b[110:])<3000,'unexpected deck change')
        if i in (56,376,458):
            require(changed(a,b)<3000,'camera or lighting drift')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path)
    p.add_argument('mode',choices=('opening','keys','views','timing'))
    args=p.parse_args()
    if args.mode=='timing':
        timings(args.base,run)
    elif args.mode=='keys':
        run(args.base,'keys')
    elif args.mode=='opening':
        opening(args.base)
    else:
        views(args.base)
    print('PASS',args.mode)

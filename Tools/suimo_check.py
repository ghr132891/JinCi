"""South bank whitewater and timber bridge edge recovery at the north winch."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import require
from linying_check import check
from luochao_check import sample
from shijue_check import BANK, FLIGHT, RAIL, plants, rail
from yuyin_check import read_capture_file


DECK=[f'Deck_{side}_{i:03d}' for side in (0,1) for i in (102,110,130,151,187)]
FROTH=['Froth_062','Froth_067','Froth_081']


def surface(log,old):
    reeds=plants(log,False)
    count=24960 if old else 29440
    require('-JinCiSuimoStudy' in log and ('-JinCiOldSuimo' in log)==old,'edition')
    require(f'water={count} reeds={reeds} invalid=0 collision=0/0/0/0' in log,'foam geometry')


def deck(log,side,old):
    events=re.findall(rf'JC_SUIMO_RUN side={side} step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) '
                      r'vx=([-\d.]+) floor=(\d) phase=(\d) held=(\d) goal=\[(.*?)\]',log)
    require([int(e[0]) for e in events]==list(range(30,190)),'edge sample count')
    state=np.array([r[:-1] for r in events],float)
    step,x,y,z,vx,floor,phase,held=state.T
    def goal(i):
        return events[i-30][-1]
    require(np.isfinite(state).all() and floor.all() and np.min(z)>970. and
            np.max(abs(x-300))<255. and y.min()>2500.,'lost footing')
    require(np.array_equal(phase,np.where(step<36,1,np.where(step<142,2,3))) and
            np.array_equal(held,(step>=142)&(y<3035.)),'retained bridge')
    key='A' if side else 'D'
    cues=[i for i in range(36,142) if '回中' in goal(i)]
    if old:
        require(not cues,'baseline edge prompt')
    else:
        # 11 ticks of lateral input threaten the margin, then braking
        # stops the pawn inside it. The stationary frame must clear the alert.
        offset=(x-300)*(1 if side else -1)
        velocity=vx*(1 if side else -1)
        predicted=step[(offset>62)&(velocity>=-35)&((offset>=190)|(offset+.25*velocity>=220))]
        require(cues==predicted.tolist() and 102 in cues and 110 not in cues and
                140<offset[80]<190 and abs(vx[80])<1,'inward cue span')
        require(all(re.fullmatch(r'退水 \d+%  ·  '+key+' 回中',goal(i)) for i in cues),'wrong direction')
    require('S 回北台' in goal(130) and '先回北台' in goal(151) and y[-1]>3035.,'return')
    print('side',side,'min/max',x.min(),x.max(),'cues',cues,'return',x[-1],y[-1])
    return state


def keys(base):
    series=[]
    for name in ('before','after'):
        paths,log=check(base/name,'keys',piers=True)
        old=name=='before'
        surface(log,old)
        paths.extend(rail(log,i,False) for i in (0,1))
        paths.extend(deck(log,i,old) for i in (0,1))
        series.append(paths)
    a,b=series
    require(len(a)==len(b)==18,'missing route')
    for x,y in zip(a,b):
        require(np.allclose(x[:,1:],y[:,1:],atol=.05,rtol=0),'changed path')


def views(base):
    keys(base)
    folders=[base/n/'keys/Saved/Guiting' for n in ('before','after')]
    names=BANK+FLIGHT+RAIL+FROTH+DECK
    for folder in folders:
        require({p.stem for p in folder.glob('*.png')}==set(names),'shot list')
    for name in names:
        pair=[]
        for folder in folders:
            with Image.open(folder/(name+'.png')) as im:
                require(im.size==(1280,800) and np.asarray(im.convert('L')).std()>8,'capture')
                pair.append(np.asarray(im.convert('RGB'),dtype=np.int16))
        mask=np.abs(pair[1]-pair[0]).max(axis=2)>12
        total=int(mask.sum())
        hud=int(mask[58:87,915:1210].sum())
        print(name,total,hud)
        if name in DECK:
            title=int(mask[31:54,994:1150].sum())
            require((title>50)==name.endswith(('_102','_110','_130')),'tide title')
            require((hud>110)==name.endswith('_102'),'deck cue')
        if name in FROTH:
            require(total>100 and mask[:290].sum()<100,'waterline')
        if name in ('Bank_1_032','Bank_1_147'):
            require(total<100,'fixed high or low water changed')


def timing(base,*,settled=False,check_surface=surface):
    ref=None
    names=('Base01','New02','New03','Base04') if settled else (
        'Base01','New02','NewWait03','BaseWait04','BaseWait05','NewWait06','New07','Base08')
    for name in names:
        paths,log=sample(base,name,True,keep_dial=True)
        check_surface(log,name.startswith('Base'))
        wait=settled or 'Wait' in name
        require('Tracing Screenshot' not in log and 'bAllowAsynchronousShaderCompiling=False' not in log,
                'profiling setup')
        require(re.findall(r'JC_SUIMO_WAIT frame=(\d+) phase=(\d+)',log)==
                ([('21','1'),('260','1')] if wait else []),'high water delay')
        files=list((base/name/'Saved/Profiling/CSV').glob('Profile*.csv'))
        require(len(files)==1 and 'Writing CSV to file : '+str(files[0].resolve()) in log,'local CSV')
        delay=240 if wait else 0
        cols,rows=read_capture_file(files[0],290+delay)
        path=paths[0]
        require(np.array_equal(path[:,0],path[:,2]+1+delay),'frame alignment')
        eyes=np.array([[float(rows[int(i)][cols.index('View/Pos'+a)]) for a in 'XYZ'] for i in path[:,0]])
        if ref is None:
            ref=path,eyes
        require(np.allclose(ref[0][:,1:],path[:,1:],atol=.05,rtol=0) and
                np.allclose(ref[1],eyes,atol=.25,rtol=0),'movement or camera drift')
        for label,start,end in [('wait',21,21+delay),('drain',31+delay,145+delay),
                                ('return',145+delay,281+delay)]:
            if start==end:
                continue
            def values(k):
                return np.array([float(row[cols.index(k)]) for row in rows[start:end]])
            t,g=values('FrameTime'),values('GPUTime')
            require(np.isfinite(t).all() and np.isfinite(g).all() and min(t.min(),g.min())>0,'invalid samples')
            i=int(np.argmax(t))+start
            print(name,label,'frame',i,'median p95 peak over80 gpu95',
                  *np.percentile(t,[50,95,100]).round(3),int((t>80).sum()),round(np.percentile(g,95),3))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('views','keys','timing'))
    args=parser.parse_args()
    {'keys':keys,'views':views,'timing':timing}[args.mode](args.base)
    print('PASS',args.mode)

"""Same-route leaf coverage, foot anchoring, wind-only control and steady GPU cost."""
import argparse
import re
from pathlib import Path
import numpy as np
from PIL import Image
from check_playtest import inspect_channels,require

RUN=re.compile(r'\[\s*(\d+)\]LogTemp: Display: JC_XINGLU_RUN shot=(\d) step=(\d+) '
               r'x=([-.\d]+) y=([-.\d]+) z=([.\d]+) slow=(\d) ground=(\d) '
               r'eye=([-.\d]+),([-.\d]+),([-.\d]+) hint=(.*?) goal=([^\r\n]*)')
KICK=re.compile(r'\[\s*(\d+)\]LogTemp: Display: JC_XINGLU_KICK foot=(\d) x=([-.\d]+) '
                r'y=([-.\d]+) gap=([.\d]+) power=([.\d]+) hint=(\d)')


def route(base,name,timed=False):
    new=name!='before' and not name.startswith('Base')
    text=(base/f'{name}.log').read_text(errors='replace')
    require('LogExit: Exiting.' in text and '-JinCiXingluStudy' in text and
            not re.search('JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material',text),name)
    require(('-JinCiOldXinglu' in text)!=new and ('-JinCiStillXinglu' in text)==(name=='still') and
            ('-JinCiXingluTiming' in text)==(timed or name=='keys'),'variant mismatch')
    require('JC_SAVE ' not in text and 'JC_LOAD ' not in text and 'JC_TINGWA_STEP' not in text,'unrelated state')
    inspect_channels(name,text,chengli=True,piaoxing=True,huilan=True,shequ=True)
    require('JC_TINGQIU leaves=266 triangles=19152 material=M_TingqiuFan shadow=1 collision=0' in text,
            'listening tiles changed')
    stamp='JC_XINGLU leaves=427 triangles=30744 material=M_TingqiuFan shadow=1 collision=0'
    require(text.count('JC_XINGLU leaves=')==text.count(stamp)==int(new),'fan mesh')
    events=RUN.findall(text)
    hits=KICK.findall(text)
    require(len(hits)==text.count('JC_XINGLU_KICK '),'invalid foot')
    runs=[]
    counts=[]
    for shot in range(2 if timed else 6):
        end=111 if timed and shot==1 else 120
        rows=[r for r in events if int(r[1])==shot and int(r[2])<end]
        require([int(r[2]) for r in rows]==list(range(30,end)),f'missing steps {shot}')
        data=np.array([r[:-2] for r in rows],float)
        runs.append(data)
        frame,_,step,x,y,z,slow,ground,*eye=data.T
        require(np.isfinite(data).all() and np.ptp(y)<.05,'trajectory')
        quiet=shot in (1,5)
        require(np.all(slow[:80]==quiet) and (x[-1]-x[0])*(-1 if shot==5 else 1)>
                (1440 if shot==4 else 385),'stuck on road')
        if shot==3:
            require(max(z)>3800 and not ground[30] and ground[-1],'Space jump')
        if shot==4:
            require(min(z)<3660 and text.count('JC_YUSHI_STEP ')==4 and
                    any('已过第一渠' in r[-1] for r in rows) and 'A 去第二渠' in rows[-1][-1],
                    'canal landing or direction changed')
        kicks=[h for h in hits if frame[0]<=int(h[0])<=frame[-1]]
        counts.append(len(kicks))
        expected=[3,8,4,0,2,8][shot] if new else 0
        require(len(kicks)==expected,f'contacts {shot}: {len(kicks)}')
        if not expected:
            require(all(r[-2]=='-' for r in rows),'unexpected leaf message')
        for n,(stamp,foot,u,v,gap,power,hint) in enumerate(kicks):
            i=int(stamp)-int(frame[0])
            require(ground[i] and abs(z[i]-3692)<5 and np.hypot(float(u)-x[i],float(v)-y[i])<40.1 and
                    float(gap)<58 and foot in ('0','1'),'kick missed planted foot')
            require(float(power)==(.21 if quiet else 1.) and int(hint)==(min(3,2+n) if quiet else 1),
                    'wrong kick strength')
            label=('再轻踏一步' if not n else '听瓦碑') if quiet else 'Ctrl'
            require(label in rows[i+1][-2],'step response')
    require(sum(counts)==len(hits),'unexpected contacts')
    if not timed:
        require('JC_XINGLU_END frames=540 pages=0 closed=1' in text,'journal')
        print(name,'planted contacts',counts)
    return runs,text


def timing(base):
    from yuyin_check import read_capture
    anchor=None
    print('GPU median / P95 (ms), central route then edge close-up')
    for name in ('Base01','New02','New03','Base04'):
        runs,text=route(base,name,True)
        require('Tracing Screenshot' not in text,'screenshot during timing')
        cols,rows=read_capture(text,user_dir=base/name,expected_frames=236)
        positions=[]
        stats=[]
        for take in runs:
            sample=[rows[int(i)] for i in take[10:70,0]]
            positions.extend([[float(r[cols.index('View/Pos'+axis)]) for axis in 'XYZ'] for r in sample])
            gpu=np.array([float(r[cols.index('GPUTime')]) for r in sample])
            require(np.isfinite(gpu).all() and np.min(gpu)>0,'GPU counters')
            stats.extend((np.median(gpu),np.sort(gpu)[56]))
        if anchor is None:
            anchor=positions
        require(np.allclose(anchor,positions,atol=.25,rtol=0),'camera mismatch')
        print(name,*(round(float(x),3) for x in stats))


def views(base):
    names=('before','after','still')
    runs=[route(base,name)[0] for name in names]
    for ref,new,wind in zip(*runs):
        for alt in (new,wind):
            require(np.allclose(ref,alt,atol=.05,rtol=0),'player or camera changed')
    for name in names:
        root=base/name/'Saved/Xinglu'
        require(sorted(p.name for p in root.glob('Xinglu_*.png'))==
                [f'Xinglu_{i:04d}.png' for i in range(270)],'incomplete run')
    def frame(name,i):
        with Image.open(base/name/'Saved/Xinglu'/f'Xinglu_{i:04d}.png') as im:
            require(im.size==(960,600),'resolution')
            return np.asarray(im.convert('RGB'),np.int16)[105:504,46:914]
    for shot in range(6):
        changes=[]
        for j in range(0,45,3):
            bare,after,wind=[frame(name,shot*45+j) for name in names]
            changes.append([np.count_nonzero(abs(after-alt).max(axis=2)>16) for alt in (bare,wind)])
        fans,motion=np.array(changes).T
        print('shot',shot,'peak coverage / motion',max(fans),max(motion))
        require(max(fans)>(24000 if shot in (1,2) else 820),'missing fans')
        require(motion[0]<100,'kick appeared before contact')
        if shot==3:
            require(max(motion)<100,'dry jump moved fans')
        else:
            require(max(motion)>(3000 if shot in (1,2) else 60),'missing kick')
        if shot==1:
            quiet=max(motion)
        if shot==2:
            require(max(motion)>quiet*1.5 and motion[-1]<.05*max(motion),'regular footfall or decay')
    print('PASS six routes, 540 steps and 270 matched triplets')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path)
    p.add_argument('mode',choices=('views','keys','timing'))
    a=p.parse_args()
    if a.mode=='keys':
        route(a.base,'keys')
        print('PASS walk, Ctrl, jump, canal exit and reverse')
    else:
        (views if a.mode=='views' else timing)(a.base)

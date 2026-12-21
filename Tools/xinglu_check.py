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


IMPACT=re.compile(r'\[\s*(\d+)\]LogTemp: Display: JC_LUODI_CONTACT moved=(\d+) prior=(\d+) back=(-?\d)')
SETTLED=re.compile(r'\[\s*(\d+)\]LogTemp: Display: JC_LUODI_SETTLED moved=(\d+) far=([.\d]+) height=([.\d]+)')


def landing(text,events,hits,active,timed):
    contacts=IMPACT.findall(text)
    rest=SETTLED.findall(text)
    require([a[0] for a in contacts]==[a[0] for a in hits],'missing impact')
    if not active:
        require(not rest and all(r[1:]==('0','0','0') for r in contacts),'old pose retained')
        return
    require(all(0<int(moved)<=427 and int(prior)<=int(moved) for _,moved,prior,_ in contacts),'bad leaf count')
    require(rest and all(float(z)==0. and float(d)<=28. for _,_,d,z in rest),'floating or lost leaf')
    require(all(back=='0' for frame,_,_,back in contacts if int(frame)<816),'false return message')
    if timed:
        return
    returning=[r for r in contacts if r[-1]=='-1']
    require(returning and int(returning[0][2])>=2,'return needs two previously displaced leaves')
    require(any('踏回旧叶迹' in r[-2] and '第一渠' in r[-2] for r in events if int(r[1])==6),'return hint')
    def end(shot):
        marks=[(int(n),float(d)) for f,n,d,z in rest if (int(f)-1)//120==shot]
        require(bool(marks),'did not settle')
        return marks[-1]
    light,regular=end(1),end(2)
    require(0<light[1]<regular[1]*.4 and regular[0]>20,'light steps too strong')
    require(not any(360<int(f)<=480 for f,*_ in rest),'jump moved fans')
    require(any(790<int(f)<816 and int(n)>30 for f,n,_,_ in rest),'outbound steps failed to settle')
    require(int(rest[-1][0])>850 and int(rest[-1][1])>30,'no return trail')
    print('moved >1 cm / max shift cm',light,regular,(int(rest[-1][1]),float(rest[-1][2])))


def route(base,name,timed=False,luodi=False):
    new=name!='before' and not name.startswith('Base')
    active=new and luodi
    new=new or luodi
    text=(base/f'{name}.log').read_text(errors='replace')
    require('LogExit: Exiting.' in text and '-JinCiXingluStudy' in text and
            not re.search('JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material',text),name)
    require(('-JinCiOldXinglu' in text)!=new and ('-JinCiStillXinglu' in text)==(name=='still') and
            ('-JinCiXingluTiming' in text)==(timed or name=='keys'),'variant mismatch')
    require(('-JinCiLuodiStudy' in text)==luodi and
            (not luodi or ('-JinCiOldLuodi' in text)!=active),'wrong landing mode')
    require('JC_SAVE ' not in text and 'JC_LOAD ' not in text and 'JC_TINGWA_STEP' not in text,'unrelated state')
    inspect_channels(name,text,chengli=True,piaoxing=True,huilan=True,shequ=True)
    require('JC_TINGQIU leaves=266 triangles=19152 material=M_TingqiuFan shadow=1 collision=0' in text,
            'listening tiles changed')
    stamp='JC_XINGLU leaves=427 triangles=30744 material=M_TingqiuFan shadow=1 collision=0'
    if active:
        stamp=stamp.replace('M_TingqiuFan','M_LuodiFan')
    require(text.count('JC_XINGLU leaves=')==text.count(stamp)==int(new),'fan mesh')
    events=RUN.findall(text)
    hits=KICK.findall(text)
    require(len(hits)==text.count('JC_XINGLU_KICK '),'invalid foot')
    if luodi:
        landing(text,events,hits,active,timed)
    runs=[]
    counts=[]
    for shot in range(2 if timed else 7 if luodi else 6):
        end=111 if timed and shot==1 else 180 if shot==6 else 120
        rows=[r for r in events if int(r[1])==shot and int(r[2])<end]
        require([int(r[2]) for r in rows]==list(range(30,end)),f'missing steps {shot}')
        data=np.array([r[:-2] for r in rows],float)
        runs.append(data)
        frame,_,step,x,y,z,slow,ground,*eye=data.T
        require(np.isfinite(data).all() and np.ptp(y)<.05,'trajectory')
        quiet=shot in (1,5)
        require(np.all(slow[:80]==quiet),'pace')
        if shot==6:
            require(np.ptp(x)>830 and abs(x[-1]-x[0])<3 and ground.all(),'failed to retrace')
            require(all(('踏回旧叶迹' in r[-2])==active for r in rows[101:111]),'return direction')
        else:
            require((x[-1]-x[0])*(-1 if shot==5 else 1)>(1440 if shot==4 else 385),'stuck on road')
        if shot==3:
            require(max(z)>3800 and not ground[30] and ground[-1],'Space jump')
        if shot==4:
            require(min(z)<3660 and text.count('JC_YUSHI_STEP ')==4 and
                    any('已过第一渠' in r[-1] for r in rows) and 'A 去第二渠' in rows[-1][-1],
                    'canal landing or direction changed')
        kicks=[h for h in hits if frame[0]<=int(h[0])<=frame[-1]]
        counts.append(len(kicks))
        expected=[3,8,4,0,2,8,13][shot] if new else 0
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
            if active and shot==6 and i>=65:
                label='踏回旧叶迹'
            require(label in rows[i+1][-2],'step response')
    require(sum(counts)==len(hits),'unexpected contacts')
    if not timed:
        require(f'JC_XINGLU_END frames={690 if luodi else 540} pages=0 closed=1' in text,'journal')
        print(name,'planted contacts',counts)
    return runs,text


def timing(base,luodi=False):
    from yuyin_check import read_capture
    anchor=None
    print('GPU median / P95 (ms), central route then edge close-up')
    for name in ('Base01','New02','New03','Base04'):
        runs,text=route(base,name,True,luodi)
        require('Tracing Screenshot' not in text,'screenshot during timing')
        cols,rows=read_capture(text,user_dir=base/name,expected_frames=236)
        positions=[]
        stats=[]
        thread=[]
        for take in runs:
            sample=[rows[int(i)] for i in take[10:70,0]]
            positions.extend([[float(r[cols.index('View/Pos'+axis)]) for axis in 'XYZ'] for r in sample])
            gpu=np.array([float(r[cols.index('GPUTime')]) for r in sample])
            require(np.isfinite(gpu).all() and np.min(gpu)>0,'GPU counters')
            stats.extend((np.median(gpu),np.sort(gpu)[56]))
            if luodi:
                cpu=np.array([float(r[cols.index('GameThreadTime')]) for r in sample])
                require(np.isfinite(cpu).all() and np.min(cpu)>0,'game thread counters')
                thread.extend((np.median(cpu),np.sort(cpu)[56]))
        if anchor is None:
            anchor=positions
        require(np.allclose(anchor,positions,atol=.25,rtol=0),'camera mismatch')
        print(name,*(round(float(x),3) for x in stats))
        if luodi:
            print('  game thread',*(round(float(x),3) for x in thread))


def views(base,luodi=False):
    names=('before','after') if luodi else ('before','after','still')
    runs=[route(base,name,luodi=luodi)[0] for name in names]
    for ref,*variants in zip(*runs):
        for alt in variants:
            require(np.allclose(ref,alt,atol=.05,rtol=0),'player or camera changed')
    for name in names:
        root=base/name/'Saved/Xinglu'
        require(sorted(p.name for p in root.glob('Xinglu_*.png'))==
                [f'Xinglu_{i:04d}.png' for i in range(345 if luodi else 270)],'incomplete run')
    def frame(name,i):
        with Image.open(base/name/'Saved/Xinglu'/f'Xinglu_{i:04d}.png') as im:
            require(im.size==(960,600),'resolution')
            return np.asarray(im.convert('RGB'),np.int16)[105:504,46:914]
    if luodi:
        for shot in range(7):
            changes=[]
            for j in range(0,75 if shot==6 else 45,3):
                a,b=[frame(name,shot*45+j) for name in names]
                changes.append(int(np.count_nonzero(abs(a-b).max(axis=2)>16)))
            # Wait out the first camera cut. Count only the ground below the
            # journal and above the changing keyboard prompts.
            print('shot',shot,'peak / final',max(changes[3:]),changes[-1])
            if shot==3:
                require(max(changes[3:])<100,'jump changed the settled leaves')
            elif shot in (1,2):
                require(changes[0]<2500 and min(changes[-4:])>10000,'no lasting change')
            elif shot==6:
                require(max(changes[:3])<100 and min(changes[-4:])>450,'return erased the trail')
            else:
                require(max(changes[3:])>75,'missing road contact')
        print('PASS seven routes, 690 steps and 345 matched pairs')
        return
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
    p.add_argument('--luodi',action='store_true',help='Check settling and a continuous retrace')
    a=p.parse_args()
    if a.mode=='keys':
        route(a.base,'keys',luodi=a.luodi)
        print('PASS walk, Ctrl, jump, canal exit and reverse')
    else:
        (views if a.mode=='views' else timing)(a.base,a.luodi)

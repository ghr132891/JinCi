"""Match canal inputs, contact depths, live material response, crossing tips and GPU captures."""
from pathlib import Path
import argparse
import re
import numpy as np
from PIL import Image
from check_playtest import inspect_channels,require

RUN=re.compile(r'\[\s*(\d+)\]LogTemp: Display: JC_SHEQU_RUN shot=(\d) step=(\d+) '
               r'x=([-.\d]+) y=([-.\d]+) z=([.\d]+) slow=(\d) ground=(\d) wet=(\d) live=(\d) '
               r'exit=(-?\d) eye=([-.\d]+),([-.\d]+),([-.\d]+) tip=([^\r\n]*)')
HIT=re.compile(r'\[\s*(\d+)\]LogTemp: Display: JC_SHEQU_STEP channel=(\d) slot=(\d) '
               r'x=([-.\d]+) y=([-.\d]+) z=([.\d]+) power=([.\d]+) sound=([.\d]+)')
BOOT=re.compile(r'\[\s*(\d+)\]LogTemp: Display: JC_SHEQU_BOOT channel=(\d) foot=(\d) '
                r'x=([-.\d]+) y=([-.\d]+) depth=([.\d]+)')
DROP=re.compile(r'\[\s*(\d+)\]LogTemp: Display: JC_LVBO_STEP channel=(\d) slot=(\d) foot=(\d) '
                r'x=([-.\d]+) y=([-.\d]+) power=([.\d]+) sound=([.\d]+)')


PRINT=re.compile(r'JC_YUSHI_STEP frame=(\d+) id=(\d) foot=(\d) x=([-.\d]+) y=([-.\d]+) '
                 r'lo=([-.\d]+) hi=([-.\d]+) water=([.\d]+)')


def prints(text,new,timed):
    marks=PRINT.findall(text)
    require(len(marks)==text.count('JC_YUSHI_STEP '),'unreadable wet mark')
    require('JC_SHIYIN material=M_ShiyinStep collision=0' in text and
            'JC_SHIYIN_STEP ' not in text,'unexpected pond stair marks')
    if not timed:
        require('JC_YUSHI_END active=0 visible=0' in text,'marks left after drying')
    if not new:
        require(not marks,'wet road in original capture')
        return
    events=RUN.findall(text)
    boots=BOOT.findall(text)
    counts=[0]*7
    previous={}
    for f,slot,foot,x,y,lo,hi,water in marks:
        stamp=int(f)
        shot=6 if stamp>=840 else min(stamp//120,5)
        counts[shot]+=1
        x,y,lo,hi,water=map(float,(x,y,lo,hi,water))
        current=[r for r in events if int(r[0])==stamp]
        require(len(current)==1 and current[0][7:9]==('1','0') and
                np.hypot(float(current[0][3])-x,float(current[0][4])-y)<40.1,'floating shoe')
        require(int(slot)<6 and abs(y)<=440 and -21<=lo<0<hi<=21 and .12<=water<=1,'mark limits')
        channel=min(range(3),key=lambda k:abs(x+27900-1500*k))
        dx=x+27900-1500*channel
        require(dx+lo>=145.98 or dx+hi<=-145.98,'print on canal cap')
        contacts=[r for r in boots if r[1:3]==(str(channel),foot) and
                  0<=stamp-int(r[0])<65 and float(r[5])>=.16 and abs(float(r[3]))<107]
        require(contacts,'dry foot stamped')
        key=(shot,channel,foot)
        require(water<previous.get(key,1.01),'foot did not dry')
        previous[key]=water
    require(counts==([3,1,0,0,0,0,0] if timed else [3,1,0,1,2,10,2]),str(counts))
    if not timed:
        tips={(int(r[1]),int(r[2])):r[-1] for r in events}
        require('渠尺' in tips[0,114] and '渠尺' in tips[1,114],'ruler prompt masked')
        for shot,step,msg in [(2,114,'W 去第三渠  ·  S 回第二渠'),(3,114,'W 去第三渠  ·  S 回第二渠'),
                              (5,114,'A 去第二渠  ·  D 回第一渠'),(5,187,'A 去第三渠  ·  D 回第二渠'),
                              (6,114,'W 去第二渠  ·  S 回第一渠')]:
            require(tips[shot,step]==msg,'bank goal')
        print('printed steps',counts,'dry jump and bank directions passed')


def route(base,name,timed=False,lvbo=False,yushi=False):
    new=name.startswith('New') or name in ('after','keys')
    posed=lvbo and (new or yushi)
    text=(base/f'{name}.log').read_text(errors='replace')
    require('LogExit: Exiting.' in text and '-JinCiShequStudy' in text and
            not re.search('JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material',text),name)
    require(('-JinCiLvboStudy' in text)==lvbo and ('-JinCiOldShequ' in text)==(not new and not lvbo) and
            (not lvbo or ('-JinCiOldLvbo' in text)!=posed) and ('-JinCiShequTiming' in text)==(timed or name=='keys'),
            'wrong edition')
    require(('-JinCiYushiStudy' in text)==yushi and
            (not yushi or ('-JinCiOldYushi' in text)!=new),'wrong road variant')
    if yushi:
        prints(text,new,timed)
    require('JC_SAVE ' not in text and 'JC_LOAD ' not in text,'journey access')
    inspect_channels(name,text,chengli=True,piaoxing=True,huilan=True,shequ=new or lvbo)
    events=RUN.findall(text)
    impacts=(DROP if posed else HIT).findall(text)
    boots=BOOT.findall(text)
    require(len(impacts)==text.count('JC_SHEQU_STEP ')+text.count('JC_LVBO_STEP ') and
            len(boots)==text.count('JC_SHEQU_BOOT '),
            'invalid contact record')
    result=[]
    for shot in range(2 if timed else (7 if lvbo else 6)):
        end=111 if timed and shot==1 else 240 if shot==5 else 120
        rows=[r for r in events if int(r[1])==shot and int(r[2])<end]
        require([int(r[2]) for r in rows]==list(range(30,end)),f'missing frames {shot}')
        data=np.array([r[:-1] for r in rows],float)
        require(np.isfinite(data).all(),'nonfinite event')
        result.append(data)
        frame,_,step,x,y,z,slow,ground,wet,live,exit_dir,_,_,_=data.T
        quiet=shot in (1,4)
        require(np.all(slow[:80]==quiet) and np.ptp(y)<.05 and bool(ground[-1]),'movement')
        if shot==6:
            require(max(x)>-26420 and x[-1]<x[0] and not exit_dir.any(),'false crossing on retreat')
            require(any('已退回原岸' in r[-1] for r in rows)==posed,'retreat cue')
        else:
            require((x[-1]-x[0])*(-1 if shot==4 else 1)>(3800 if shot==5 else 460),'stuck on slope')
        if shot==2:
            require(max(z)>3800 and not ground[26] and min(z)>3688,'Space did not clear water')
        else:
            require(min(z)<3658,'did not enter trough')
        hits=[r for r in impacts if frame[0]<=int(r[0])<=frame[-1]]
        lines=[r for r in boots if frame[0]<=int(r[0])<=frame[-1]]
        if not new and not lvbo:
            require(not hits and not lines and not data[:,8:11].any(),'baseline contains wake')
            continue
        if shot!=6:
            require(exit_dir[-1]==(-1 if shot==4 else 1),'bank transition')
        count=[2,4,0,2,4,7,1][shot] if posed else [3,4,0,3,4,9,3][shot]
        require(len(hits)==count,f'impact count {shot}: {len(hits)}')
        if shot==2:
            require(any('跃过第二渠' in r[-1] for r in rows)==posed,'jump cue')
            require(not live.any() and not wet.any() and not lines,'dry jump splashed')
            continue
        require({int(r[2]) for r in lines}=={0,1} and all(0<float(r[-1])<=1 for r in lines),
                'pose intersection')
        require(np.all(z[wet==1]<3684.) and np.any(wet) and not wet[-1],'sole depth')
        if shot<4:
            require(not live[-1],'residual wake')
        if shot==4:
            require(np.ptp(x[35:46])<.01 and not any(frame[35]<=int(r[0])<=frame[45] for r in hits),
                    'stationary foot generated repeated impacts')
        forward,back=('A','D') if shot==5 else ('S','W') if shot==4 else ('W','S')
        require(all(f'{forward} 去水镜台' in rows[i][-1] and f'{back} 回山门' in rows[i][-1]
                    for i in np.flatnonzero(wet)),'bank controls')
        if shot==5:
            sequence=[0,0,1,1,1,2,2] if posed else [0]*3+[1]*3+[2]*3
            require([int(r[1]) for r in hits]==sequence,'continuous route order')
            for word in ('已过第一渠','已过第二渠','三渠尽头'):
                require(any(word in r[-1] for r in rows),'missing bank cue')
        if posed:
            previous={}
            for stamp,channel,slot,foot,u,v,power,sound in hits:
                i=int(stamp)-int(frame[0])
                contact=[b for b in lines if b[:3]==(stamp,channel,foot)]
                require(len(contact)==1 and contact[0][3:5]==(u,v),'wave missed boot')
                depth=float(contact[0][5])
                require(depth>=.16 and wet[i] and live[i+1] and abs(float(u))<107,'dry or late ripple')
                gain=(.49 if quiet else 1.)*(.66+.34*depth)*(.74 if previous.get(channel)==foot else 1.)
                require(abs(float(power)-gain)<.003 and
                        abs(float(sound)-gain*(.17/.49 if quiet else .42))<.002,'depth or sound gain')
                previous[channel]=foot
            continue
        for hit in hits:
            stamp,index,slot,u,v,h,power,sound=map(float,hit)
            i=int(stamp-frame[0])
            require(wet[i] and live[i] and abs(x[i]-(-27900+1500*index)-u)<.03 and
                    abs(abs(y[i]-v)-9)<.03 and abs(z[i]-90-h)<.03 and h<3594.,'impact location')
            require(slot in (0,1,2) and (power,sound)==((.49,.17) if quiet else (1.,.42)),'gain')
    if not timed:
        require(f'JC_SHEQU_END frames={750 if lvbo else 660} pages=0 closed=1' in text,'journal')
        expected=(20 if posed else 26) if lvbo else (23 if new else 0)
        require(len(impacts)==expected,'unexpected impact')
        if lvbo:
            offsets=[]
            for stamp,channel,slot,foot_or_x,u,v,power,sound in impacts:
                x,y=(u,v) if posed else (foot_or_x,u)
                distances=[np.hypot(float(x)-float(b[3]),float(y)-float(b[4]))
                           for b in boots if b[:2]==(stamp,channel)]
                if distances:
                    offsets.append(min(distances))
            require(len(offsets)==(20 if posed else 19),'unexpected number of wet steps')
            print(name,'wave events',expected,'without boot',expected-len(offsets),
                  'nearest contact median / max cm',round(float(np.median(offsets)),3),
                  round(float(max(offsets)),3))
    return result,text


def views(base,lvbo=False,yushi=False):
    runs=[route(base,name,lvbo=lvbo,yushi=yushi)[0] for name in ('before','after')]
    for a,b in zip(*runs):
        cols=list(range(1,8))+[11,12,13]
        if lvbo:
            cols.extend([8,10])
        require(np.allclose(a[:,cols],b[:,cols],atol=.05,rtol=0),'route diverged')
    for name in ('before','after'):
        root=base/name/'Saved/Shequ'
        require(sorted(p.name for p in root.glob('Shequ_*.png'))==
                [f'Shequ_{i:04d}.png' for i in range(375 if lvbo else 660)],'incomplete run')
    def frame(name,i):
        with Image.open(base/name/'Saved/Shequ'/f'Shequ_{i:04d}.png') as im:
            require(im.size==((960,600) if lvbo else (1280,800)),'resolution')
            return np.asarray(im.convert('RGB'),np.int16)
    def pixels(i):
        diff=abs(frame('before',i)-frame('after',i)).max(axis=2)
        if yushi:
            return int(np.count_nonzero(diff[174:540,120:840]>9))
        crop=diff[174:504,120:840] if lvbo else diff[230:674,160:1120]
        return int(np.count_nonzero(crop>16))
    if yushi:
        # Check the ground only. Exclude bank directions in the upper right.
        for shot,threshold in enumerate((70,900,None,600,80,120,75)):
            start=shot*45 if shot!=6 else 330
            samples=[pixels(start+i) for i in range(0,105 if shot==5 else 45,3)]
            print('shot',shot,'peak',max(samples))
            require(max(samples[:5])<40,'previous prints reached new take')
            if shot==2:
                require(max(samples)<40,'dry jump left a wet mark')
            elif shot==5:
                for a,b in ((6,13),(19,26),(32,35)):
                    require(sum(n>threshold for n in samples[a:b])>=2,'missing avenue tracks')
            else:
                require(max(samples)>threshold,'no visible road marks')
        print('PASS 750 steps, 375 matching views, dry jump and three bank exits')
        return
    if lvbo:
        for shot in (0,1,2,3,4,6):
            start=shot*45 if shot!=6 else 330
            active=[pixels(start+i) for i in range(5,34)]
            print('shot',shot,'peak',max(active),'tail',pixels(start+44))
            if shot==2:
                require(max(active)<120,'dry jump splashed')
            else:
                require(sum(n>250 for n in active)>=2,'no visible boot wake')
            require(pixels(start+44)<120,'wake did not fade')
        for offset in (0,75,150):
            require(max(pixels(225+(offset+i)//2) for i in range(26,45,4))>350,'canal wake')
        print('PASS 750 steps, 375 image pairs, seven routes')
        return
    # Exclude the changing hint bars. Require visible wakes in each wet
    # crossing, no such effect on the jump and no persistent material seam.
    for shot,threshold in enumerate((350,9000,0,18000,1000)):
        samples=[pixels(shot*90+i) for i in range(4,90,4)]
        print('shot',shot,'peak',max(samples),'final',samples[-1])
        require(max(samples[:2]+samples[-2:])<120,'idle surface changed')
        if shot==2:
            require(max(samples)<120,'visible wake in dry jump')
        else:
            require(sum(n>threshold for n in samples)>=2,'missing visible wake')
    peaks=[]
    for offset in (0,75,150):
        samples=[pixels(450+offset+i) for i in range(20,57,4)]
        peaks.append(max(samples))
        require(samples[0]<120 and sum(n>750 for n in samples)>=3,'continuous wade')
    print('continuous peaks',peaks)
    print('PASS matched camera, 660 pairs, three channels and dry jump')


def timings(base,lvbo=False,yushi=False):
    from yuyin_check import read_capture
    anchor=None
    print('GPU median / P95 (ms), walk then slow wade')
    for name in ('Base01','New02','New03','Base04'):
        runs,text=route(base,name,True,lvbo,yushi)
        require('Tracing Screenshot' not in text,'capturing during profiling')
        cols,rows=read_capture(text,user_dir=base/name,expected_frames=236)
        positions=[]
        stats=[]
        split=[]
        for shot,take in enumerate(runs):
            sample=[rows[int(i)] for i in take[10:70,0]]
            positions.extend([[float(r[cols.index('View/Pos'+axis)]) for axis in 'XYZ'] for r in sample])
            gpu=np.array([float(r[cols.index('GPUTime')]) for r in sample])
            require(np.isfinite(gpu).all() and np.min(gpu)>0,'GPU counters')
            stats.extend((np.median(gpu),np.sort(gpu)[56]))
            if yushi:
                # Pose logs frames 66 and 205, one past the zero-based step.
                cut=(65,84)[shot]-40
                if name.startswith('New'):
                    require(f'JC_YUSHI_STEP frame={int(take[10+cut,0])} ' in text,'missing first stamp')
                split.extend((np.median(gpu[:cut]),np.median(gpu[cut:])))
        if anchor is None:
            anchor=positions
        require(np.allclose(anchor,positions,atol=.25,rtol=0),'camera mismatch')
        print(name,*(round(float(x),3) for x in stats))
        if yushi:
            print('  medians before / after first mark',*(round(float(x),3) for x in split))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path)
    p.add_argument('mode',choices=('views','keys','timing'))
    p.add_argument('--lvbo',action='store_true',help='Compare boot positions, dry leap and same-bank retreat')
    p.add_argument('--yushi',action='store_true',help='Check marks and guidance on dry paving')
    a=p.parse_args()
    a.lvbo |= a.yushi
    if a.mode=='keys':
        route(a.base,'keys',lvbo=a.lvbo,yushi=a.yushi)
        print('PASS walk, jump, pause, '+('retreat, ' if a.lvbo else '')+'and three continuous crossings')
    else:
        (views if a.mode=='views' else timings)(a.base,a.lvbo,a.yushi)

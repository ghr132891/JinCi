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


def route(base,name,timed=False):
    new=name.startswith('New') or name in ('after','keys')
    text=(base/f'{name}.log').read_text(errors='replace')
    require('LogExit: Exiting.' in text and '-JinCiShequStudy' in text and
            not re.search('JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material',text),name)
    require(('-JinCiOldShequ' in text)!=new and ('-JinCiShequTiming' in text)==(timed or name=='keys'),
            'wrong edition')
    require('JC_SAVE ' not in text and 'JC_LOAD ' not in text,'journey access')
    inspect_channels(name,text,chengli=True,piaoxing=True,huilan=True,shequ=new)
    events=RUN.findall(text)
    impacts=HIT.findall(text)
    boots=BOOT.findall(text)
    require(len(impacts)==text.count('JC_SHEQU_STEP ') and len(boots)==text.count('JC_SHEQU_BOOT '),
            'invalid contact record')
    result=[]
    for shot in range(2 if timed else 6):
        end=111 if timed and shot==1 else 240 if shot==5 else 120
        rows=[r for r in events if int(r[1])==shot and int(r[2])<end]
        require([int(r[2]) for r in rows]==list(range(30,end)),f'missing frames {shot}')
        data=np.array([r[:-1] for r in rows],float)
        require(np.isfinite(data).all(),'nonfinite event')
        result.append(data)
        frame,_,step,x,y,z,slow,ground,wet,live,exit_dir,_,_,_=data.T
        quiet=shot in (1,4)
        require(np.all(slow[:80]==quiet) and np.ptp(y)<.05 and bool(ground[-1]),'movement')
        require((x[-1]-x[0])*(-1 if shot==4 else 1)>(3800 if shot==5 else 460),'stuck on slope')
        if shot==2:
            require(max(z)>3800 and not ground[26] and min(z)>3688,'Space did not clear water')
        else:
            require(min(z)<3658,'did not enter trough')
        hits=[r for r in impacts if frame[0]<=int(r[0])<=frame[-1]]
        lines=[r for r in boots if frame[0]<=int(r[0])<=frame[-1]]
        if not new:
            require(not hits and not lines and not data[:,8:11].any(),'baseline contains wake')
            continue
        require(exit_dir[-1]==(-1 if shot==4 else 1),'bank transition')
        require(len(hits)==[3,4,0,3,4,9][shot],f'impact count {shot}')
        if shot==2:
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
            require([int(r[1]) for r in hits]==[0]*3+[1]*3+[2]*3,'continuous route order')
            for word in ('已过第一渠','已过第二渠','三渠尽头'):
                require(any(word in r[-1] for r in rows),'missing bank cue')
        for hit in hits:
            stamp,index,slot,u,v,h,power,sound=map(float,hit)
            i=int(stamp-frame[0])
            require(wet[i] and live[i] and abs(x[i]-(-27900+1500*index)-u)<.03 and
                    abs(abs(y[i]-v)-9)<.03 and abs(z[i]-90-h)<.03 and h<3594.,'impact location')
            require(slot in (0,1,2) and (power,sound)==((.49,.17) if quiet else (1.,.42)),'gain')
    if not timed:
        require('JC_SHEQU_END frames=660 pages=0 closed=1' in text,'journal')
        require(len(impacts)==(23 if new else 0),'unexpected impact')
    return result,text


def views(base):
    runs=[route(base,name)[0] for name in ('before','after')]
    for a,b in zip(*runs):
        cols=list(range(1,8))+[11,12,13]
        require(np.allclose(a[:,cols],b[:,cols],atol=.05,rtol=0),'route diverged')
    for name in ('before','after'):
        root=base/name/'Saved/Shequ'
        require(sorted(p.name for p in root.glob('Shequ_*.png'))==
                [f'Shequ_{i:04d}.png' for i in range(660)],'incomplete run')
    def frame(name,i):
        with Image.open(base/name/'Saved/Shequ'/f'Shequ_{i:04d}.png') as im:
            require(im.size==(1280,800),'resolution')
            return np.asarray(im.convert('RGB'),np.int16)
    def pixels(i):
        diff=abs(frame('before',i)-frame('after',i)).max(axis=2)
        return int(np.count_nonzero(diff[230:674,160:1120]>16))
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


def timings(base):
    from yuyin_check import read_capture
    anchor=None
    print('GPU median / P95 (ms), walk then slow wade')
    for name in ('Base01','New02','New03','Base04'):
        runs,text=route(base,name,True)
        require('Tracing Screenshot' not in text,'capturing during profiling')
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


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path)
    p.add_argument('mode',choices=('views','keys','timing'))
    a=p.parse_args()
    if a.mode=='keys':
        route(a.base,'keys')
        print('PASS walk, jump, pause, retreat and three continuous crossings')
    else:
        (views if a.mode=='views' else timings)(a.base)

"""Verify muted listening practice, matched routes, loaded leaves and Metal timing."""
from pathlib import Path
import argparse
import re
import numpy as np
from PIL import Image
from check_playtest import require

EVENT=re.compile(r'\[\s*(\d+)\]LogTemp: Display: JC_TINGQIU_RUN shot=(\d+) step=(\d+) '
                 r'x=([-.\d]+) y=([-.\d]+) z=([-.\d]+) ctrl=(\d) n=(\d+) amp=([.\d]+) hint=([^\r\n]*)')


def route(base,name,timed=False):
    new=name.startswith('New') or name in ('after','keys')
    text=(base/f'{name}.log').read_text(errors='replace')
    require('LogExit: Exiting.' in text and '-JinCiTingqiuStudy' in text and
            not re.search('JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material',text),name)
    expected='JC_TINGQIU leaves=266 triangles=19152 material=M_TingqiuFan shadow=1 collision=0'
    require((expected in text)==new and ('-JinCiOldTingqiu' in text)!=new and
            ('-JinCiTingqiuTiming' in text)==(timed or name=='keys'),'leaf component or edition')
    require('JC_SAVE ' not in text and 'JC_LOAD ' not in text,'journey access')
    steps=re.findall(r'JC_TINGWA_STEP cell=(\d+) quiet=(\d) gain=([.\d]+) pitch=([.\d]+)',text)
    expected=[(str(cell),str(i%2),'0.16' if i%2 else '0.78',f'{.908+(cell-5)*.052:.3f}')
              for i in range(4) for cell in range(5,10)]
    require(steps==expected,'different tile or audio events')
    events=EVENT.findall(text)
    result=[]
    for shot in range(4):
        rows=[r for r in events if int(r[1])==shot]
        end=111 if timed and shot==3 else 120
        require([int(r[2]) for r in rows[:end-30]]==list(range(30,end)),'missing frames')
        data=np.array([r[:-1] for r in rows[:end-30]],float)
        result.append(data)
        require(np.isfinite(data).all() and np.max(abs(data[:,4]-5869.))<.1 and
                np.max(abs(data[:,5]-3692.15))<.5,'left tile approach')
        require(data[0,3]<-16300 and data[-1,3]>-15890 and
                np.all(data[6:36,6]==shot%2),'movement keys')
        if new:
            peak=max(data[:,8])
            require(abs(peak-(.16/.78 if shot%2 else 1.))<.01,'foot impulse')
            require(not data[:10,8].any() and not data[-3:,8].any(),'residual step')
            if shot%2:
                require([int(n) for i,n in enumerate(data[:,7]) if i==0 or n!=data[i-1,7]]==[0,1,2,3,0],
                        'quiet streak or leaving tile')
                for n in (1,2,3):
                    require(any(f'{n} / 3' in r[-1] for r in rows),'missing visible practice step')
            else:
                require(not data[:,7].any() and any('脚步声响亮' in r[-1] for r in rows),'fast walk')
        else:
            require(not data[:,7:].any(),'practice leaked into baseline')
    if not timed:
        require(f'JC_TINGQIU_END frames=360 clue=1 learned={int(new)} closed=1' in text,'journal')
    return result,text


def views(base):
    runs=[route(base,name)[0] for name in ('before','after')]
    for a,b in zip(*runs):
        require(np.allclose(a[:,1:7],b[:,1:7],atol=.05,rtol=0),'route diverged')
    for name in ('before','after'):
        root=base/name/'Saved/Tingqiu'
        require(sorted(p.name for p in root.glob('Tingqiu_*.png'))==
                [f'Tingqiu_{i:04d}.png' for i in range(360)],'incomplete run')
    def frame(name,i):
        with Image.open(base/name/'Saved/Tingqiu'/f'Tingqiu_{i:04d}.png') as im:
            require(im.size==(1280,800),'resolution')
            return np.asarray(im.convert('RGB'),np.int16)
    for shot in range(4):
        changed=[]
        for i in range(5,59,3):
            index=shot*90+i
            diff=abs(frame('after',index)-frame('before',index)).max(axis=2)
            changed.append(np.count_nonzero(diff[198:670,90:1190]>18))
        print('shot',shot,'median changed pixels outside HUD',np.median(changed))
        require(np.median(changed)>(800 if shot>=2 else 110),'missing visible leaf bed')
    # Track a sunlit fan just outside the boot path, with no HUD in either
    # shot. A material event alone does not prove displacement on screen.
    def centre(i):
        r,g,b=frame('after',i)[351:460,380:488].transpose(2,0,1)
        y,x=np.nonzero((r>166)&(g>105)&(r-b>78))
        require(len(x)>300,'fan not found')
        return np.array([x.mean(),y.mean()])
    def travel(start,steps,finish):
        origin=centre(start)
        require(np.linalg.norm(centre(finish)-origin)<2.,'fan did not settle')
        return max(np.linalg.norm(centre(i)-origin) for i in steps)
    normal=travel(180,range(203,210),250)
    slow=travel(270,range(306,315),350)
    require(1.<slow<normal*.5 and normal>12.,'quiet step did not reduce leaf movement')
    print('Fan centre displacement, px',round(normal,2),round(slow,2))
    print('PASS matching routes, loud and quiet footsteps, practice and journal')


def timings(base):
    from yuyin_check import read_capture
    anchor=None
    print('GPU median / P95 (ms), regular and quiet, player then close')
    for name in ('Base01','New02','New03','Base04'):
        runs,text=route(base,name,True)
        require('Tracing Screenshot' not in text,'capturing during profiling')
        cols,rows=read_capture(text,user_dir=base/name,expected_frames=476)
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
        print('PASS twenty touches, lesson and Tab open/close')
    else:
        (views if a.mode=='views' else timings)(a.base)

"""Check gate and pavilion approaches, trunk collisions and camera reversals."""
from pathlib import Path
import argparse
import re
import numpy as np
from PIL import Image
from check_playtest import inspect_chixi, require
from quanbai_check import beds

EVENT=(r'\[\s*(\d+)\]LogTemp: Display: JC_%s_RUN shot=(\d) step=(\d+) '
                 r'x=([-.\d]+) y=([-.\d]+) z=([.\d]+) eye=([-.\d]+),([-.\d]+),([-.\d]+)')


def route(base,name,timed=False,study='Menbai'):
    toulin=study=='Toulin'
    mature=study=='Rangbai'
    north=study=='Tingbai' or mature
    new=name.startswith('New') or name in ('after','keys')
    text=(base/f'{name}.log').read_text(errors='replace')
    require('LogExit: Exiting.' in text and f'-JinCi{study}Study' in text and
            not re.search('JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material',text),name)
    require((f'-JinCiOld{study}' in text)!=new and (f'-JinCi{study}Timing' in text)==(timed or name=='keys'),
            'wrong edition')
    if toulin:
        bindings=re.findall(r'JC_TOULIN beds=[^\r\n]+',text)
        require(bindings==(['JC_TOULIN beds=4 base=M_ToulinBark'] if new else []),'bark binding')
    guarded=toulin or north or new
    pavilion=mature or (north and new)
    if north:
        require(f'JC_TOULIN beds={5 if pavilion else 4} base=M_ToulinBark' in text,'sight material')
    if mature:
        require(('JC_RANGBAI_RIND bound=1 slot=0' in text)==new and
                ('JC_RANGBAI trees=2 guards=8 camera=0' in text)==new,'mature trunk binding')
        window=re.findall(r'JC_RANGBAI_WINDOW shot=(\d+) step=(\d+) tree=(-?\d+) branches=(\d)',text)
    require(('JC_TINGBAI trees=2 guards=8 camera=0' in text)==pavilion,'north guards')
    require('JC_SAVE ' not in text and 'JC_LOAD ' not in text,'journey access')
    require('JC_QUANBAI trees=2 guards=8 camera=0' in text,'south trees')
    require(('JC_MENBAI trees=4 guards=16 camera=0' in text)==guarded,'gate guards')
    faces=2106156 if pavilion else (2093682 if guarded else 2068734)
    faces+=inspect_chixi(name,text)
    require(f'JC_GARDEN_ZONE zone=walk batches=40 triangles={faces} ready=1' in text,
            'garden geometry')
    if not timed:
        require(f'JC_{study.upper()}_END frames=540 pages=0 closed=1' in text,'route not finished')
        require('JC_QUANBAI_SIGHT bound=1' in text,'sight material')
        extra=2*int(guarded)+int(pavilion)
        require(f'JC_SHUYING bark={200408+7994*extra} invalid=0' in text,'bark')
        near=179200+4480*extra
        totals=f'verts={near*3//4} far={near//2} near={near} bytes={120*near}'
        require(f'JC_YUANCUI_CHECK beds=10 {totals}' in text and
                not re.search(r'JC_YUANCUI_CHECK .+invalid=[1-9]',text),'sprays and LOD')
        require(len(beds(text))==40,'patch count')
    result=[]
    events=re.findall(EVENT % study.upper(),text)
    count=2 if timed and not mature else 6
    for shot in range(count):
        stop=111 if timed and shot==count-1 else 120
        rows=[r for r in events if int(r[1])==shot and int(r[2])<stop]
        require([int(r[2]) for r in rows]==list(range(30,stop)),f'missing frames {shot}')
        data=np.array(rows,float)
        result.append(data)
        require(np.isfinite(data).all(),'nonfinite event')
        frame,_,step,x,y,z,ex,ey,ez=data.T
        require(np.max(abs(z-92.15))<1.5,'lost footing')
        if mature:
            entries=np.array([r for r in window if int(r[0])==shot and int(r[1])<stop],int)
            require(len(entries)==len(rows) and np.array_equal(entries[:,1],step),'missing window event')
            bark,branches=entries[:,2:].T
            if not new or shot<2:
                require(np.all(bark==-1),'unnecessary material swap')
            else:
                tree=16+shot%2
                require(set(bark)=={-1,tree} and np.all(bark[-5:]==-1),'wrong trunk or stale mask')
                if shot>=4:
                    require(np.all(bark[:10]==tree) and bark[51]==tree,'missing torso reveal')
            if shot==0:
                print(name,'approach active branch frames',int(branches.sum()))
                require(not branches.any() if new else branches.sum()>30,'approach bounds')
            if shot==1:
                require(not branches.any(),'inspection camera did not clear')
        if toulin or (north and shot>=4):
            sign=-1 if toulin and shot in (2,3,4) else 1
            require(np.max(abs(y*sign-(254 if mature else 175)))<1 and abs(x[0]*sign-38)<1 and
                    min(sign*x)<-90 and abs(x[-1]-x[0])<1,'D/A sidestep and return')
            require((ey[-1]-ey[0])*sign>740,'missing camera reversal')
            continue
        if shot==0:
            require(y[-1]-y[0]>1050 and y[-1]<-260,'wrong approach')
        if shot==1:
            require(np.ptp(ey)<.1 and abs(ey[0]-(4419 if north else 1259))<.1,'inspection camera')
        if shot<2:
            continue
        require(f'JC_{study.upper()}_SWEEP tree={shot-2} hits={4 if new else 0}' in text,'trunk probe')
        gap=np.hypot(x,y)
        require((min(gap)>(80 if mature else 35) if new else min(gap)<12),'walk through trunk')
        require(y[-1]*(-1 if not north and shot<4 else 1)>185 and abs(x[-1])>62,'cannot get past tree')
        print(name,shot-2,'min/final radius cm',round(float(min(gap)),2),round(float(gap[-1]),2))
    return result,text


def frame_reader(base,study):
    for name in ('before','after'):
        root=base/name/'Saved'/study
        require(sorted(p.name for p in root.glob(f'{study}_*.png'))==
                [f'{study}_{i:04d}.png' for i in range(540)],'incomplete run')
    def frame(name,i):
        with Image.open(base/name/'Saved'/study/f'{study}_{i:04d}.png') as im:
            require(im.size==(1280,800),'resolution')
            return np.asarray(im.convert('RGB'),np.int16)
    return frame


def sight_views(frame,old,new,start_shot=0):
    for shot in range(start_shot,len(old)):
        a,b=old[shot],new[shot]
        require(np.allclose(a[:,1:],b[:,1:],atol=.05,rtol=0),'player or camera drift')
        def torso(offset):
            i=shot*90+offset
            diff=abs(frame('before',i)-frame('after',i)).max(axis=2)
            # The redesigned north boughs remain visible past the shoulders
            # after the turn. Compare only the opaque coat in these two takes.
            if start_shot==4:
                return int(np.count_nonzero(diff[470:568,469:524]>14))
            return int(np.count_nonzero(diff[425:602,443:549]>14))
        start,back,clear=[np.median([torso(i) for i in window])
                          for window in ((4,7,10),(49,51,53),(85,87,89))]
        print(shot,'torso pixels at start, return, reversed:',int(start),int(back),int(clear))
        require(min(start,back)>900 and clear<(75 if start_shot==4 else 250),
                'missing sight opening or persistent clipping')


def views(base,study):
    old,first=route(base,'before',study=study)
    new,second=route(base,'after',study=study)
    frame=frame_reader(base,study)
    changed=[i for i,(a,b) in enumerate(zip(beds(first),beds(second))) if a!=b]
    if study=='Toulin':
        require(not changed,'geometry changed')
        sight_views(frame,old,new)
        print('PASS six paired sidesteps, camera reversal and all 40 mesh batches')
        return
    mature=study=='Rangbai'
    north=study=='Tingbai' or mature
    expected=[] if mature else ([30,31] if north else [2,3,14,15])
    require(changed==expected,f'unexpected changed patches {changed}')
    for shot,(a,b) in enumerate(zip(old,new)):
        end=90 if shot<2 else 24
        require(np.allclose(a[:end,1:],b[:end,1:],atol=.05,rtol=0),'camera mismatch before trunk')
    for shot in (0,1):
        changes=[]
        # Compare every frame where the bounds test actually disables a
        # formerly active shader. Before that the two runs have identical
        # visibility settings, but independent temporal histories at startup.
        if mature and shot==0:
            states=re.findall(r'JC_RANGBAI_WINDOW shot=0 step=(\d+) tree=-1 branches=(\d)',first)
            active={int(step)-30 for step,enabled in states if enabled=='1'}
            require(active==set(range(41,90)),'unexpected approach interval')
        for i in (range(5,90) if mature and shot==0 else range(5,90,6)):
            idx=shot*90+i
            a,b=[frame(name,idx) for name in ('before','after')]
            diff=abs(a-b).max(axis=2)
            if mature and shot==0 and i not in active:
                # This is a whole-frame check, including camera motion blur.
                # Report drift over 64 levels as a fraction of the full image.
                drift=np.mean(diff>64)
                require(diff.mean()<5 and drift<.001,'startup drift')
                continue
            changes.append(int(np.count_nonzero(diff[126:645,190:1100]>16)))
        print(shot,'median changed pixels',np.median(changes))
        if mature:
            print(shot,'max changed pixels',max(changes),'samples',len(changes))
            require(max(changes)<500,'broad phase changed visible canopy')
        else:
            require(np.median(changes)>(3500 if shot==0 else 40000),'unchanged canopy')
    if north:
        sight_views(frame,old,new,4)

    print('PASS paired approach, visible canopy, trunk sweeps, detours and bed isolation')


def timings(base,study):
    from yuyin_check import read_capture
    anchor=None
    print('GPU median / P95 (ms),','ginkgo then cypress' if study=='Toulin' else 'approach then low boughs')
    mature=study=='Rangbai'
    if mature:
        print('followed by west and east camera sweeps')
    for name in ('Base01','New02','New03','Base04'):
        runs,text=route(base,name,True,study)
        require('Tracing Screenshot' not in text,'capturing during profiling')
        cols,rows=read_capture(text,user_dir=base/name,expected_frames=716 if mature else 236)
        positions=[]
        stats=[]
        for shot,take in enumerate(runs):
            if mature and shot in (2,3):
                continue  # the collision and control routes diverge
            sample=[rows[int(i)] for i in take[10:70,0]]
            positions.extend([[float(r[cols.index('View/Pos'+axis)]) for axis in 'XYZ'] for r in sample])
            gpu=np.array([float(r[cols.index('GPUTime')]) for r in sample])
            require(np.isfinite(gpu).all() and np.min(gpu)>0,'GPU counters')
            stats.extend((np.median(gpu),np.sort(gpu)[56]))
        if anchor is None:
            anchor=positions
        require(np.allclose(anchor,positions,atol=.25,rtol=0),'camera mismatch')
        print(name,*(round(float(x),3) for x in stats))
        if mature:
            take=runs[0]
            interval=take[(take[:,2]>=71) & (take[:,2]<=119),0]
            require(len(interval)==49,'bounds interval')
            report=[]
            for counter in ('GPUTime','Exclusive/GameThread/TickActors'):
                values=np.array([float(rows[int(i)][cols.index(counter)]) for i in interval])
                require(np.isfinite(values).all() and np.min(values)>0,counter)
                report.extend((np.median(values),np.sort(values)[46]))
            print('Steps 71-119, GPU and TickActors median / P95',*(round(float(v),3) for v in report))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path)
    p.add_argument('mode',choices=('views','keys','timing'))
    group=p.add_mutually_exclusive_group()
    group.add_argument('--toulin',action='store_true',help='Six camera occlusion routes')
    group.add_argument('--tingbai',action='store_true',help='North pavilion, ginkgo and cypress')
    group.add_argument('--rangbai',action='store_true',help='Mature cypresses beside the north pond')
    a=p.parse_args()
    study='Rangbai' if a.rangbai else 'Toulin' if a.toulin else 'Tingbai' if a.tingbai else 'Menbai'
    if a.mode=='keys':
        route(a.base,'keys',study=study)
        print('PASS',study,'movement and camera')
    elif a.mode=='timing':
        timings(a.base,study)
    else:
        views(a.base,study)

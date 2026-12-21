"""Check gate and pavilion approaches, trunk collisions and camera reversals."""
from pathlib import Path
import argparse
import re
import numpy as np
from PIL import Image
from check_playtest import require
from quanbai_check import beds

EVENT=(r'\[\s*(\d+)\]LogTemp: Display: JC_%s_RUN shot=(\d) step=(\d+) '
                 r'x=([-.\d]+) y=([-.\d]+) z=([.\d]+) eye=([-.\d]+),([-.\d]+),([-.\d]+)')


def route(base,name,timed=False,study='Menbai'):
    toulin=study=='Toulin'
    north=study=='Tingbai'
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
    pavilion=north and new
    if north:
        require(f'JC_TOULIN beds={5 if new else 4} base=M_ToulinBark' in text,'sight material')
    require(('JC_TINGBAI trees=2 guards=8 camera=0' in text)==pavilion,'north guards')
    require('JC_SAVE ' not in text and 'JC_LOAD ' not in text,'journey access')
    require('JC_QUANBAI trees=2 guards=8 camera=0' in text,'south trees')
    require(('JC_MENBAI trees=4 guards=16 camera=0' in text)==guarded,'gate guards')
    faces=2106156 if pavilion else (2093682 if guarded else 2068734)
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
    for shot in range(2 if timed else 6):
        stop=111 if timed and shot==1 else 120
        rows=[r for r in events if int(r[1])==shot and int(r[2])<stop]
        require([int(r[2]) for r in rows]==list(range(30,stop)),f'missing frames {shot}')
        data=np.array(rows,float)
        result.append(data)
        require(np.isfinite(data).all(),'nonfinite event')
        frame,_,step,x,y,z,ex,ey,ez=data.T
        require(np.max(abs(z-92.15))<1.5,'lost footing')
        if toulin or (north and shot>=4):
            sign=-1 if toulin and shot in (2,3,4) else 1
            require(np.max(abs(y*sign-175))<1 and abs(x[0]*sign-38)<1 and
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
        require((min(gap)>35 if new else min(gap)<12),'walk through trunk')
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
    north=study=='Tingbai'
    require(changed==([30,31] if north else [2,3,14,15]),f'unexpected changed patches {changed}')
    for shot,(a,b) in enumerate(zip(old,new)):
        end=90 if shot<2 else 24
        require(np.allclose(a[:end,1:],b[:end,1:],atol=.05,rtol=0),'camera mismatch before trunk')
    for shot in (0,1):
        changes=[]
        for i in range(5,90,6):
            idx=shot*90+i
            a,b=[frame(name,idx) for name in ('before','after')]
            diff=abs(a-b).max(axis=2)
            changes.append(int(np.count_nonzero(diff[126:645,190:1100]>16)))
        print(shot,'median changed pixels',np.median(changes))
        require(np.median(changes)>(3500 if shot==0 else 40000),'unchanged canopy')
    if north:
        sight_views(frame,old,new,4)

    print('PASS paired approach, visible canopy, trunk sweeps, detours and bed isolation')


def timings(base,study):
    from yuyin_check import read_capture
    anchor=None
    print('GPU median / P95 (ms),','ginkgo then cypress' if study=='Toulin' else 'approach then low boughs')
    for name in ('Base01','New02','New03','Base04'):
        runs,text=route(base,name,True,study)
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
    group=p.add_mutually_exclusive_group()
    group.add_argument('--toulin',action='store_true',help='Six camera occlusion routes')
    group.add_argument('--tingbai',action='store_true',help='North pavilion, ginkgo and cypress')
    a=p.parse_args()
    study='Toulin' if a.toulin else 'Tingbai' if a.tingbai else 'Menbai'
    if a.mode=='keys':
        route(a.base,'keys',study=study)
        print('PASS',study,'movement and camera')
    elif a.mode=='timing':
        timings(a.base,study)
    else:
        views(a.base,study)

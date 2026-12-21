"""Check the west/east stairs, wet timeout, matched views and active GPU cost."""
from pathlib import Path
import argparse
import re
import numpy as np
from PIL import Image
from check_playtest import require

EVENT=re.compile(r'\[\s*(\d+)\]LogTemp: Display: JC_FEIMO_RUN shot=(\d+) step=(\d+) '
                 r'x=([-.\d]+) y=([-.\d]+) z=([-.\d]+) wet=([.\d]+) shallow=(\d) mask=(\d+) hint=([^\r\n]*)')


FILM=re.compile(r'\[\s*(\d+)\]LogTemp: Display: JC_FENSHUI_RUN edge=(\d) depth=([.\d]+) '
                r'speed=([.\d]+) crests=(\d+) eye=([-.\d]+),([-.\d]+),([-.\d]+)')


def route(base,name,timed=False,fenshui=False):
    new=name.startswith('New') or name in ('after','keys')
    film=fenshui and new
    new=new or fenshui
    text=(base/f'{name}.log').read_text(errors='replace')
    require('LogExit: Exiting.' in text and '-JinCiFeimoStudy' in text and
            not re.search('JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material',text),name)
    require(('JC_FEIMO material=M_FeimoSplash collision=0' in text)==new and
            ('-JinCiOldFeimo' in text)!=new and ('-JinCiFeimoTiming' in text)==(timed or name=='keys'),name)
    require('JC_SAVE ' not in text and 'JC_LOAD ' not in text,'journey access')
    require('JC_TABO slot=0 warning=0 wet=1 tide=125.00' in text,'surface impact missing')
    events=EVENT.findall(text)
    if fenshui:
        require('-JinCiFenshuiStudy' in text and ('-JinCiOldFenshui' in text)!=film and
                ('JC_FENSHUI material=M_FenshuiEdge collision=0' in text)==film,'wrong contact material')
        # The log frame may advance between adjacent UE_LOG calls during a render flush.
        samples=FILM.findall(text)
        require(len(samples)==len(events)>0 and all(abs(int(a[0])-int(b[0]))<=1
                for a,b in zip(events,samples)),'unmatched waterline frames')
        traces={(a[1],a[2]):b[1:] for a,b in zip(events,samples)}
        require(len(traces)==len(events),'duplicate steps')
    result=[]
    for shot in range(2 if timed else 6 if fenshui else 5):
        rows=[r for r in events if int(r[1])==shot]
        end=(147 if shot==4 else 111 if timed and shot==1 else 171 if shot==3 else 120)
        require([int(r[2]) for r in rows[:end-30]]==list(range(30,end)),'missing simulation steps')
        data=np.array([r[:-1] for r in rows[:end-30]],float)
        if fenshui:
            state=np.array([traces[(r[1],r[2])] for r in rows[:end-30]],float)
            data=np.column_stack((data,state[:,4:]))
            live=((data[:,6]>0) | (data[:,7]>0)) & film
            require(np.array_equal(live,state[:,0]) and np.array_equal(live,state[:,1]>0),
                    'missing or stale waterline')
            require(not state[~live,:4].any(),'stale crests')
            if film:
                require(state[33,2]>.8 and state[33,3]==5,'missing trailing waves')
                if shot in (3,4):
                    require(not state[77:111,2:4].any(),'idle waves did not settle')
            for r in rows:
                if '返阶' not in r[-1]:
                    continue
                m=re.search(r'返阶  (\d+\.\d) m$',r[-1])
                require(bool(m)==film,'wrong distance variant')
                if m:
                    delta=float(m[1])*100.-(3000.-abs(float(r[3])))
                    require(-.01<=delta<=10.01,'wrong distance to shallow water')
        result.append(data)
        require(np.isfinite(data).all() and np.max(abs(data[:,4]))<.1,'not on centre line')
        wet=data[:,6]>0
        require(not wet[0] and wet[33] and data[23,7]==1 and data[33,7]==0,'tread/immersion order')
        mask=data[:,8].astype(int)
        if new:
            require(not mask[:19].any() and mask[23] and mask[33]&1,'impact or phantom splash')
            key='D' if shot==5 else 'W' if shot==2 else 'S'
            require(all(f'按住 {key} 返阶' in rows[i][-1] for i in range(30,58)),'wrong movement key')
        else:
            require(not mask.any() and not any('返阶' in r[-1] for r in rows),'old effect leaked')
        if shot<3 or shot==5:
            require(.94<max(data[:,6])<1.4 and not wet[62:].any() and data[63,7]==1
                    and abs(data[-1,3])>3250 and data[-1,5]>200,'missed the return stair')
        elif shot==4:
            require(data[110,6]>2.6 and data[110,3]>-3000 and not wet[111:].any()
                    and data[111,3]<-4000 and not mask[111:].any(),'R did not reset the clock')
        else:
            require(np.isclose(data[117,6],3.) and data[117,3]>-3000 and not wet[118:].any()
                    and not mask[89:].any() and data[118,3]<-4000,'wrong timeout or residual spray')
            if new:
                require('R 返回安全处' in rows[110][-1],'unreachable stair suggestion')
    if not timed:
        require(f'JC_FEIMO_END frames={480 if fenshui else 270} timeout=1 rescue=1' in text,'incomplete test')
    return result,text


def views(base,fenshui=False):
    runs=[route(base,name,fenshui=fenshui)[0] for name in ('before','after')]
    for a,b in zip(*runs):
        require(np.allclose(a[:,1:8],b[:,1:8],atol=.05,rtol=0),'route diverged')
        if fenshui:
            require(np.allclose(a[:,8:],b[:,8:],atol=.05,rtol=0),'spray or camera mismatch')
    def frame(name,i):
        root=base/name/'Saved/Feimo'
        with Image.open(root/f'Feimo_{i:04d}.png') as im:
            require(im.size==(1280,800),'resolution')
            return np.asarray(im.convert('RGB'),np.int16)
    for name in ('before','after'):
        files=(base/name/'Saved/Feimo').glob('Feimo_*.png')
        require(sorted(p.name for p in files)==[f'Feimo_{i:04d}.png' for i in range(240 if fenshui else 270)],'incomplete run')
    def changed(i):
        diff=abs(frame('after',i)-frame('before',i)).max(axis=2)
        # Exclude the countdown, gauge, location and status from the visual comparison.
        return np.count_nonzero(diff[183:597,140:1110]>18)
    if fenshui:
        for label,start,phase in [('west',0,16),('close',45,16),('east',90,16),
                                  ('idle',135,53),('side',195,16)]:
            dry=np.median([changed(start+i) for i in range(4,9)])
            moving=np.median([changed(start+i) for i in range(phase,phase+6)])
            print(label,'changed px dry / contact',dry,moving)
            require(moving>dry+60,'waterline not visible')
        print('PASS matching paths, cameras, stair distances, rescue, timeout and side view')
        return
    for shot in range(3):
        dry=[changed(shot*90+i) for i in range(8,17,2)]
        impact=[changed(shot*90+i) for i in range(31,43)]
        print(('west','close','east')[shot],'changed px dry / impact',np.median(dry),np.median(impact))
        require(np.median(impact)>np.median(dry)+60,'spray not visible')
    print('PASS identical paths, both exits and timeout')


def timings(base,fenshui=False):
    from yuyin_check import read_capture
    anchor=None
    print('Active ms (GPU median / GPU P95 / TickActors median) west, close')
    for name in ('Base01','New02','New03','Base04'):
        runs,text=route(base,name,True,fenshui)
        require('Tracing Screenshot' not in text,'capturing during profiling')
        cols,rows=read_capture(text,user_dir=base/name,expected_frames=236)
        positions=[]
        stats=[]
        for take in runs:
            sample=[rows[int(i)] for i in take[23:75,0]]
            positions.extend([[float(r[cols.index('View/Pos'+axis)]) for axis in 'XYZ'] for r in sample])
            gpu=np.array([float(r[cols.index('GPUTime')]) for r in sample])
            require(np.isfinite(gpu).all() and np.min(gpu)>0,'GPU counters')
            tick=np.array([float(r[cols.index('Exclusive/GameThread/TickActors')]) for r in sample])
            require(np.isfinite(tick).all() and np.min(tick)>0,'actor tick counters')
            stats.extend((np.median(gpu),np.sort(gpu)[49],np.median(tick)))
        if anchor is None:
            anchor=positions
        require(np.allclose(anchor,positions,atol=.25,rtol=0),'camera mismatch')
        print(name,*(round(float(x),3) for x in stats))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path)
    p.add_argument('mode',choices=('views','keys','timing'))
    p.add_argument('--fenshui',action='store_true')
    a=p.parse_args()
    if a.mode=='keys':
        route(a.base,'keys',fenshui=a.fenshui)
        print('PASS both stairways and deep water timeout')
    else:
        (views if a.mode=='views' else timings)(a.base,a.fenshui)

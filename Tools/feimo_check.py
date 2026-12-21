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


BRAKE=re.compile(r'JC_ZHAOJIE_RUN step=(\d+) quiet=(\d) speed=([.\d]+) drain=([.\d]+) shown=(\d)')


def stair_run(text,rows,data,enabled):
    extra=np.array(BRAKE.findall(text),float)
    require(extra.shape==(240,5) and np.array_equal(data[:,2],extra[:,0]),'wrong stair sample count')
    _,quiet,speed,drain,shown=extra.T
    require(not data[:,6].any() and data[60,7]==1 and not data[90:,7].any() and
            -3160<data[60,3]<-3050 and data[110,3]<-3500,'unsafe brake or retreat')
    require(quiet[32] and speed[32]==240. and not speed[56:68].any() and
            not quiet[74] and speed[84]>400.,'Ctrl, stop or release failed')
    require(np.all(shown[:121]==2) and set(shown)=={0,2} and np.all(np.diff(shown)<=0)
            and not shown[156:].any() and not drain[:121].any() and
            np.all(np.diff(drain)>=0) and drain[-1]==3.5,'incorrect stair withdrawal')
    hints=[r[-1] for r in rows]
    require(not any('深水' in h for h in hints[120:]),'stale warning after withdrawal')
    if enabled:
        require('Ctrl 缓行' in hints[8] and '限 3 秒' in hints[32] and '1.1 m' in hints[60],
                'missing early warning or depth threshold')
        require('浅水折返' in hints[73] and '已回到岸上' in hints[84] and
                not any('已离开深水' in h or '计时解除' in h for h in hints),'false deep exit')
    else:
        require(not hints[8] and '已离开深水' in hints[73],'incorrect control route')
    return np.column_stack((data,extra[:,1:]))


def route(base,name,timed=False,fenshui=False,zhaojie=False):
    new=name.startswith('New') or name in ('after','keys')
    stairs=zhaojie and new
    fenshui=fenshui or zhaojie
    film=fenshui and (new or zhaojie)
    new=new or fenshui
    text=(base/f'{name}.log').read_text(errors='replace')
    require('LogExit: Exiting.' in text and '-JinCiFeimoStudy' in text and
            not re.search('JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material',text),name)
    require(('JC_FEIMO material=M_FeimoSplash collision=0' in text)==new and
            ('-JinCiOldFeimo' in text)!=new and ('-JinCiFeimoTiming' in text)==(timed or name=='keys'),name)
    require('JC_SAVE ' not in text and 'JC_LOAD ' not in text,'journey access')
    require('JC_TABO slot=0 warning=0 wet=1 tide=125.00' in text,'surface impact missing')
    if zhaojie:
        material='M_HuitanSteps_Zhaojie' if stairs else 'M_HuitanSteps'
        require('-JinCiZhaojieStudy' in text and ('-JinCiOldZhaojie' in text)!=stairs and
                f'JC_HUITAN material={material} pool=M_YingboPool wake=M_YingboWake' in text and
                f'JC_YUANJIE far=0 material=MID_{material}_' in text,'wrong stair asset')
        for side in ('-', ''):
            require(f'JC_TABO_STAIR x={side}3125.0 half=125.0 width=840.0 collision=0' in text,'stair mesh')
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
    for shot in range(2 if timed else 7 if zhaojie else 6 if fenshui else 5):
        rows=[r for r in events if int(r[1])==shot]
        end=(270 if shot==6 else 147 if shot==4 else 111 if timed and shot==1 else 171 if shot==3 else 120)
        require([int(r[2]) for r in rows[:end-30]]==list(range(30,end)),'missing simulation steps')
        data=np.array([r[:-1] for r in rows[:end-30]],float)
        if fenshui:
            state=np.array([traces[(r[1],r[2])] for r in rows[:end-30]],float)
            data=np.column_stack((data,state[:,4:]))
            live=((data[:,6]>0) | (data[:,7]>0)) & film
            require(np.array_equal(live,state[:,0]) and np.array_equal(live,state[:,1]>0),
                    'missing or stale waterline')
            require(not state[~live,:4].any(),'stale crests')
            if film and shot!=6:
                require(state[33,2]>.8 and state[33,3]==5,'missing trailing waves')
                if shot in (3,4):
                    require(not state[77:111,2:4].any(),'idle waves did not settle')
            for r in rows:
                if zhaojie and '前方深水' in r[-1]:
                    m=re.search(r'前方深水 (<?\d+\.\d) m',r[-1])
                    require(bool(m)==stairs,'approach distance missing or leaked')
                    if m:
                        require('限 3 秒' in r[-1],'three second warning dropped')
                        gap=abs(float(r[3]))-3000.
                        shown=m[1]
                        require((shown=='<0.1' and 0<=gap<10.) or (not shown.startswith('<') and
                                -.01<=gap-float(shown)*100.<10.01),'unsafe approach distance')
                if '返阶' not in r[-1]:
                    continue
                m=re.search(r'返阶  (\d+\.\d) m$',r[-1])
                require(bool(m)==film,'wrong distance variant')
                if m:
                    delta=float(m[1])*100.-(3000.-abs(float(r[3])))
                    require(-.01<=delta<=10.01,'wrong distance to shallow water')
        if shot==6:
            result.append(stair_run(text,rows,data,stairs))
            continue
        if stairs:
            require('Ctrl 缓行' in rows[7][-1] and '限 3 秒' in rows[23][-1],'late approach')
            if shot in (0,1,2,5):
                require('已离开深水' in rows[64][-1],'lost actual deep exit')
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
        require(f'JC_FEIMO_END frames={720 if zhaojie else 480 if fenshui else 270} timeout=1 rescue=1' in text,'incomplete test')
    return result,text


def views(base,fenshui=False,zhaojie=False):
    runs=[route(base,name,fenshui=fenshui,zhaojie=zhaojie)[0] for name in ('before','after')]
    for a,b in zip(*runs):
        require(np.allclose(a[:,1:8],b[:,1:8],atol=.05,rtol=0),'route diverged')
        if fenshui or zhaojie:
            require(np.allclose(a[:,8:],b[:,8:],atol=.05,rtol=0),'spray or camera mismatch')
    def frame(name,i):
        root=base/name/'Saved/Feimo'
        with Image.open(root/f'Feimo_{i:04d}.png') as im:
            require(im.size==(1280,800),'resolution')
            return np.asarray(im.convert('RGB'),np.int16)
    for name in ('before','after'):
        files=(base/name/'Saved/Feimo').glob('Feimo_*.png')
        require(sorted(p.name for p in files)==[f'Feimo_{i:04d}.png' for i in range(360 if zhaojie else 240 if fenshui else 270)],'incomplete run')
    def changed(i):
        diff=abs(frame('after',i)-frame('before',i)).max(axis=2)
        # Exclude the countdown, gauge, location and status from the visual comparison.
        return np.count_nonzero(diff[183:597,140:1110]>18)
    if zhaojie:
        for label,start in [('west',4),('close',61),('east',114),('side',211),('brake',254),
                            ('drain',300),('exposed',338)]:
            delta=np.median([changed(start+i) for i in range(6)])
            print(label,'changed px',delta)
            require(delta<60 if label=='exposed' else delta>60,'stair visibility '+label)
        # Screen-space contrast on the fixed side-view strip. Report both
        # overall falloff across treads and local detail, without grading art.
        for name in ('before','after'):
            levels=[]
            for i in range(211,217):
                with Image.open(base/name/'Saved/Feimo'/f'Feimo_{i:04d}.png') as im:
                    grey=np.asarray(im.convert('L'),float)[376:510,694:842]
                lo,hi=np.percentile(grey.mean(axis=0),[10,90])
                levels.append([grey.mean(),hi-lo,abs(grey[:,8:]-grey[:,:-8]).mean()])
            print(name,'grey mean, column span, local delta',np.round(np.median(levels,axis=0),2))
        print('PASS paired stair approaches, Ctrl, stop, return, emergency rescue and drain')
        return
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


def timings(base,fenshui=False,zhaojie=False):
    from yuyin_check import read_capture
    anchor=None
    print('Active ms (GPU median / GPU P95 / TickActors median) west, close')
    for name in ('Base01','New02','New03','Base04'):
        runs,text=route(base,name,True,fenshui,zhaojie)
        require('Tracing Screenshot' not in text,'capturing during profiling')
        cols,rows=read_capture(text,user_dir=base/name,expected_frames=236)
        positions=[]
        stats=[]
        for take in runs:
            # For the stairs include the approach and emergence, when submerged
            # treads cover the most pixels. Retain the original spray interval.
            window=take[6:80] if zhaojie else take[23:75]
            sample=[rows[int(i)] for i in window[:,0]]
            positions.extend([[float(r[cols.index('View/Pos'+axis)]) for axis in 'XYZ'] for r in sample])
            gpu=np.array([float(r[cols.index('GPUTime')]) for r in sample])
            require(np.isfinite(gpu).all() and np.min(gpu)>0,'GPU counters')
            tick=np.array([float(r[cols.index('Exclusive/GameThread/TickActors')]) for r in sample])
            require(np.isfinite(tick).all() and np.min(tick)>0,'actor tick counters')
            stats.extend((np.median(gpu),np.sort(gpu)[int(np.ceil(.95*len(gpu)))-1],np.median(tick)))
        if anchor is None:
            anchor=positions
        require(np.allclose(anchor,positions,atol=.25,rtol=0),'camera mismatch')
        print(name,*(round(float(x),3) for x in stats))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path)
    p.add_argument('mode',choices=('views','keys','timing'))
    mode=p.add_mutually_exclusive_group()
    mode.add_argument('--fenshui',action='store_true')
    mode.add_argument('--zhaojie',action='store_true')
    a=p.parse_args()
    if a.mode=='keys':
        route(a.base,'keys',fenshui=a.fenshui,zhaojie=a.zhaojie)
        print('PASS both stairways and deep water timeout' + (', Ctrl and drain' if a.zhaojie else ''))
    else:
        (views if a.mode=='views' else timings)(a.base,a.fenshui,a.zhaojie)

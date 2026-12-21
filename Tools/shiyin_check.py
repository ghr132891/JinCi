"""Check real movement, shoe anchors, return messages and paired pond cameras."""
from pathlib import Path
import argparse
import re
import numpy as np
from PIL import Image
from check_playtest import require

RUN=re.compile(r'\[\s*(\d+)\]LogTemp: Display: JC_SHIYIN_RUN shot=(\d+) step=(\d+) '
               r'x=([-.\d]+) y=([-.\d]+) z=([.\d]+) wet=([.\d]+) shallow=(\d) film=(\d) '
               r'eye=([-.\d]+),([-.\d]+),([-.\d]+) hint=([^\r\n]*)')
STAMP=re.compile(r'JC_SHIYIN_STEP frame=(\d+) id=(\d) foot=(\d) x=([-.\d]+) y=([-.\d]+) '
                 r'z=([.\d]+) lo=([-.\d]+) hi=([.\d]+) water=([.\d]+)')


def route(base,name,timed=False):
    new=name.startswith('New') or name in ('after','keys')
    text=(base/f'{name}.log').read_text(errors='replace')
    require('LogExit: Exiting.' in text and '-JinCiShiyinStudy' in text and not re.search(
        'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|JC_SAVE |JC_LOAD ',text),name)
    require(('-JinCiOldShiyin' in text)!=new and ('-JinCiShiyinTiming' in text)==(timed or name=='keys'),'edition')
    require(('JC_SHIYIN material=M_ShiyinStep collision=0' in text)==new and
            'JC_FEIMO material=M_FeimoSplash collision=0' in text,'missing finish')
    if not timed:
        require('JC_SHIYIN_END frames=600 water=0.00 film=0' in text,'wet after timeout')
    events=RUN.findall(text)
    marks=STAMP.findall(text)
    result=[]
    counts=[]
    for k in range(2 if timed else 4):
        end=171 if timed and k==1 else 281 if k==3 else 180
        rows=[r for r in events if int(r[1])==k and int(r[2])<end]
        require([int(r[2]) for r in rows]==list(range(30,end)),f'missing frames {k}')
        data=np.array([r[:-1] for r in rows],float)
        require(np.isfinite(data).all(),'invalid transform')
        result.append(data)
        _,_,step,x,y,z,wet,shallow,film,*_=data.T
        require(np.array_equal(step[wet>0],np.arange(58,92)) and shallow[62]==1 and max(abs(x))>3300,
                'tread or immersion order')
        key='W' if k==2 else 'S'
        require('前方深水' in rows[15][-1] and f'按住 {key} 返阶' in rows[40][-1],'inward warning')
        group=np.array([m for m in marks if 180*k<int(m[0])<=180*(k+1)],float)
        counts.append(len(group))
        if not new:
            require(not film.any() and not marks and '前方深水' in rows[62][-1],'baseline')
            continue
        require('已离开深水' in rows[62][-1] and '已上岸' in rows[90 if k==1 else 79][-1],'exit message')
        require(len(group)>=2 and not film[:70].any() and film[105],'foot contact')
        frame,slot,foot,mx,my,mz,lo,hi,strength=group.T
        side=1 if k==2 else -1
        require(np.allclose(slot,np.arange(len(group))%6) and min(mz)>125 and max(mz)<=411 and
                min(side*mx)>3000 and max(abs(my))<=392 and min(lo)>=-21 and max(hi)<=21 and
                np.all(hi>lo) and np.all(np.diff(strength)<0),'dry stone coverage')
        if k==0:
            require(len(group)>6 and set(foot)=={0,1} and max(lo)>-21 and min(hi)<21,
                    'missing left/right contacts, tread clipping or ring reuse')
        if k==3:
            require('已上岸' in rows[100][-1] and '前方深水' in rows[102][-1]
                    and film[102] and not film[-10:].any(),'turn back or fade')
    print(name,'prints',counts)
    return result,text


def frame(base,side,i):
    with Image.open(base/side/'Saved/Shiyin'/f'Shiyin_{i:04d}.png') as im:
        require(im.size==(1280,800),'resolution')
        return np.asarray(im.convert('RGB'),np.int16)


def views(base):
    old,_=route(base,'before')
    new,_=route(base,'after')
    for a,b in zip(old,new):
        require(np.allclose(np.delete(a,8,axis=1),np.delete(b,8,axis=1),atol=.05,rtol=0),'movement or camera drift')
    for side in ('before','after'):
        require(sorted(p.name for p in (base/side/'Saved/Shiyin').glob('Shiyin_*.png'))==
                [f'Shiyin_{i:04d}.png' for i in range(600)],'incomplete frames')
    def changed(i,ys,xs):
        delta=abs(frame(base,'after',i)[ys,xs]-frame(base,'before',i)[ys,xs])
        return int(np.count_nonzero(delta.max(axis=2)>9))

    # The locked camera sees a full shoe. The east chase camera faces the gate,
    # leaving the actual imprint behind the player, outside the field of view.
    contact=(slice(405,478),slice(578,683))
    prompt=(slice(600,670),slice(430,850))
    for shot in range(4):
        require(changed(shot*150+50,slice(160,600),slice(120,1130))<100,'drift before exit')
    for shot in (0,2,3):
        require(changed(shot*150+80,*prompt)>1000,'exit HUD not visible')
    require(changed(230,*contact)<40,'mark before contact')
    shoe=[changed(i,*contact) for i in (260,269,280,294)]
    require(min(shoe)>600 and changed(110,*contact)>15,'missing close or play view mark')
    print('PASS 600 matched frames, exit HUD and stone contact pixels',shoe)


def timings(base):
    from yuyin_check import read_capture
    anchor=None
    print('Active ms (GPU median / GPU P95 / TickActors median) west, close')
    for name in ('Base01','New02','New03','Base04'):
        runs,text=route(base,name,True)
        require('Tracing Screenshot' not in text,'capturing during profiling')
        cols,rows=read_capture(text,user_dir=base/name,expected_frames=356)
        positions=[]
        stats=[]
        for take in runs:
            sample=[rows[int(i)] for i in take[98:140,0]]
            positions.extend([[float(r[cols.index('View/Pos'+axis)]) for axis in 'XYZ'] for r in sample])
            gpu=np.array([float(r[cols.index('GPUTime')]) for r in sample])
            require(np.isfinite(gpu).all() and np.min(gpu)>0,'GPU counters')
            tick=np.array([float(r[cols.index('Exclusive/GameThread/TickActors')]) for r in sample])
            require(np.isfinite(tick).all() and np.min(tick)>0,'actor tick counters')
            stats.extend((np.median(gpu),np.sort(gpu)[39],np.median(tick)))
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
        print('PASS both stairways, re-entry and drying')
    else:
        (views if a.mode=='views' else timings)(a.base)

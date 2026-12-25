"""Check the timber fascia, input release during a camera turn and the complete crossing."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image

import guosun_check as roof
import lianying_check as pond
import zhenye_check as tips
from check_playtest import require
from yuyin_check import read_capture

SHOTS=(*pond.SHOTS[:3],tuple(sorted((*pond.SHOTS[3],189))),
       tuple(sorted((*pond.SHOTS[4],219))),(30,58,86))


def paths(base,name):
    runs=tips.paths(base,name)
    text=(base/f'{name}.log').read_text(errors='replace')
    require('-JinCiLiangkouStudy' in text,'missing edge study')
    rows=roof.RUN.findall(text)
    old=name=='before'
    for shot,offset,key in (('3',0,'S'),('4',30,'D')):
        cue={int(r[2])-offset:r[-2] for r in rows if r[1]==shot}
        release=f'松开 {key}  ·  停稳再助跑'
        require(all(cue[i]==release for i in range(184,188)) and
                '退回' in cue[183] and '按住 W 助跑' in cue[191],'braking window')
        for i in range(188,191):
            expected=('松开 S  ·  停稳再助跑' if shot=='4' and i>=189 else release)
            require(cue[i]==(expected if old else '正在减速  ·  停稳再助跑'),
                    f'stale release cue {name}/{shot}/{i}')
        if shot=='4':
            require('按住 A 助跑' in cue[196] and '现在按空格跳' in cue[233],'return to strafe')
        print(name,shot,cue[186],cue[189],cue[191])
    close=np.array([[r[2],*(v for xyz in r[3:6] for v in xyz.split(',')),*r[6:11]]
                    for r in rows if r[1]=='5'],float)
    require(np.array_equal(close[:,0],np.arange(30,90)) and np.isfinite(close).all() and
            np.ptp(close[:,6])>190 and np.ptp(close[:,5])>280,'beam inspection pass')
    return [*runs,close]


def views(base):
    a,b=(paths(base,n) for n in ('before','after'))
    require(all(np.allclose(x,y,atol=.06,rtol=0) for x,y in zip(a,b)),'route or camera drift')
    dirs=[base/n/'Saved/Guosun' for n in ('before','after')]
    names=[f'{i}_{n:03}' for i,steps in enumerate(SHOTS) for n in steps]
    for folder in dirs:
        require({f'Xizhen_{k}.png' for k in names}=={p.name for p in folder.glob('*.png')},'missing shot')
    for key in names:
        pair=[]
        for directory in dirs:
            with Image.open(directory/f'Xizhen_{key}.png') as im:
                require(im.size==(1280,800) and np.asarray(im.convert('L')).std()>8,key)
                pair.append(np.asarray(im.convert('RGB'),np.int16))
        mask=abs(pair[0]-pair[1]).max(axis=2)>10
        hud=int(mask[54:93,910:1244].sum())
        right=int(mask[243:585,690:1250].sum())
        print(key,int(mask.sum()),right,hud)
        if key in ('3_189','4_219'):
            require(hud>300,'release advice '+key)
        if key.startswith('5_'):
            require(mask.sum()>5000,'missing beam finish '+key)
        if key in ('4_261','4_267'):
            require(right>350 and mask[300:450,110:600].sum()<180 and hud<80,
                    'missing fascia, changed pond or takeoff prompt '+key)
        if key in ('0_215','0_340','1_148'):
            require(mask.sum()<200,'changed opposite lip, switch or grove '+key)


def timing(base):
    reference=None
    print('GPU median / P95 and actor median (ms): approach, jump, side, beam')
    for name in ('Base01','New02','New03','Base04'):
        _,text=roof.route(base,name,True,langbai=True)
        require('-JinCiLiangkouStudy' in text and 'Tracing Screenshot' not in text,'wrong timing route')
        fields,frames=read_capture(text,user_dir=base/name,expected_frames=1555)
        rows=roof.RUN.findall(text)
        eyes=[]
        results=[]
        for shot,start,stop in ((0,104,176),(0,176,248),(4,210,282),(5,30,78)):
            selected=[r for r in rows if int(r[1])==shot and start<=int(r[2])<stop]
            # A log prefix can wrap at 1000 or advance during the log call.
            # Use the fixed route step and verify each CSV camera against the
            # recorded eye instead of skipping or duplicating a frame.
            require([int(r[2]) for r in selected]==list(range(start,stop)),'missing steps')
            offset={0:0,4:1110,5:1470}[shot]
            ids=[offset+int(r[2])+1 for r in selected]
            def column(key):
                i=fields.index(key)
                values=np.array([float(frames[j][i]) for j in ids])
                require(np.isfinite(values).all(),key)
                return values
            positions=[column('View/Pos'+k) for k in 'XYZ']
            logged=np.array([r[4].split(',') for r in selected],float)
            require(np.allclose(logged,np.array(positions).T,atol=.06,rtol=0),'CSV camera mismatch')
            eyes.extend(positions)
            gpu=column('GPUTime')
            actor=column('Exclusive/GameThread/TickActors')
            require(min(gpu)>0 and min(actor)>0,'timing counters')
            results.extend([np.median(gpu),np.sort(gpu)[int(np.ceil(.95*len(gpu)))-1],np.median(actor)])
        eyes=np.concatenate(eyes)
        if reference is None:
            reference=eyes
        require(np.allclose(eyes,reference,atol=.25,rtol=0),'timing cameras')
        print(name,*(round(float(x),3) for x in results))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('views','keys','timing'))
    args=parser.parse_args()
    if args.mode=='views':
        views(args.base)
    elif args.mode=='keys':
        for n in ('keys','drift'):
            paths(args.base,n)
    else:
        timing(args.base)
    print('PASS',args.mode)

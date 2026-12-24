"""Raised fern fronds and the off-axis walk from the rail to the lotus."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image
from check_playtest import require
from guiting_check import timings
from linying_check import check
from luochao_check import sample
from nanpu_check import BANK,FLIGHT

RAIL=[f'Rail_{side}_{i:03d}' for side in (0,1) for i in (22,45,100,132,146)]


def plants(log,old):
    require(('-JinCiOldShijue' in log)==old and '-JinCiShijueStudy' in log,'edition')
    cushions='-JinCiTingdianStudy' in log and '-JinCiOldTingdian' not in log
    count=44168 if cushions else 43340
    require(f'JC_NANPU far=0 heads=10 tris={count}' in log,'south bank baseline')
    sectors=re.findall(r'JC_LINYING patch=(\d+) far=(\d+) anchors=(\d+) invalid=(\d+) collision=(\d+)',log)
    require(len(sectors)==5 and all(s[-2:]==('0','0') for s in sectors),'roots or collision')
    values=tuple(map(int,sectors[0][:3]))
    roots='-JinCiGenxiStudy' in log and '-JinCiOldGenxi' not in log
    bank=(52076,35628,2764) if roots else (48716,33500,2764)
    if cushions:
        require(roots,'missing Genxi')
        bank=(52904,34674,2764)
    require(values==((43340,29804,1924) if old else bank),'mesh budget or anchors')
    expected=[] if old else [('0','5880','0'),('1','4620','0')]
    require(re.findall(r'JC_SHIJUE far=(\d+) verts=(\d+) invalid=(\d+)',log)==expected,'frond bounds')
    print('shore',*values)
    return values[0]


def rail(log,side,old):
    events=re.findall(rf'JC_SHIJUE_RUN route={side} step=(\d+) p=([-.,\d]+) floor=(\d) rest=(\d) goal=\[(.*?)\]',log)
    require([int(e[0]) for e in events]==list(range(15,150)),'short route')
    state=np.array([[i,*pos.split(','),floor,rest] for i,pos,floor,rest,_ in events],float)
    step,x,y,z,floor,rest=state.T
    def goal(i):
        return events[i-15][-1]
    require(np.isfinite(state).all() and abs(x[0]-(234 if side else -234))<1.,'rail start')
    expected='桥沿  ·  按 '+('A' if side else 'D')+' 回中'
    require(all((goal(i)==expected)!=old for i in range(18,25)),'rail key')
    require(np.max(abs(x[step>=45]))<85. and np.ptp(y[step<48])<1. and
            goal(45).startswith('莲心') and goal(45).endswith('按 W'),'recenter')
    require(np.all(floor[step<137]) and np.min(z)>90. and np.all(np.diff(y[35:100])<0.),
            'stuck or fell')
    require(not rest[step<95].any() and rest[step>=132].all() and x[-1]==y[-1]==0. and
            94<z[-1]<125 and floor[-1],'checkpoint or R')
    print(side,goal(22),'offset',x[30],'checkpoint',step[rest==1][0],'end',x[-1],y[-1],z[-1])
    return state


def keys(base):
    series=[]
    for name in ('before','after'):
        paths,log=check(base/name,'keys',piers=True)
        old=name=='before'
        plants(log,old)
        lod=re.findall(r'JC_LINYING_RANGE shot=(\d+) step=(\d+) visible=(\d+) far=(\d+)',log)
        series.append((paths+[rail(log,i,old) for i in (0,1)],lod))
    (a,lod_a),(b,lod_b)=series
    require(len(lod_a)==386 and lod_a==lod_b and len(a)==len(b)==16,'route or LOD drift')
    for x,y in zip(a,b):
        require(np.allclose(x[:,1:],y[:,1:],atol=.05,rtol=0),'trajectory drift')


def views(base):
    keys(base)
    roots=[base/n/'keys/Saved/Guiting' for n in ('before','after')]
    for root in roots:
        require({p.stem for p in root.glob('*.png')}==set(FLIGHT+BANK+RAIL),'camera set')
    for frame in FLIGHT+BANK+RAIL:
        pair=[]
        for root in roots:
            with Image.open(root/(frame+'.png')) as im:
                require(im.size==(1280,800) and np.asarray(im.convert('L')).std()>8,'invalid capture')
                pair.append(np.asarray(im.convert('RGB'),dtype=np.int16))
        mask=np.abs(pair[0]-pair[1]).max(axis=2)>12
        count=int(mask.sum())
        goal=int(mask[46:99,900:].sum())
        print(frame,'changed',count,'goal',goal)
        if frame.startswith('Bank_1_'):
            require(1200<count<150000,'missing fronds')
        if frame.startswith('Rail_'):
            require((goal>110)==frame.endswith('_022'),'HUD transition')


def benchmark(base,name,timed):
    paths,log=sample(base,name,timed,keep_dial=True)
    require('bAllowAsynchronousShaderCompiling=False' not in log,'expected default shader setup')
    plants(log,name.startswith('Base'))
    # A single render-thread stall can disappear from both GPU percentiles.
    # Record the whole frame and the active shader map count around the peak.
    from yuyin_check import read_capture_file
    files=list((base/name/'Saved/Profiling/CSV').glob('Profile*.csv'))
    require(len(files)==1,'timing capture')
    cols,rows=read_capture_file(files[0],290)
    for label,lo,hi in [('drain',30,144),('approach',144,208),('rest',208,280)]:
        ids=[int(r[0]) for r in paths[0] if lo<=r[2]<hi]
        require(len(ids)==hi-lo and min(ids)>0,'frame coverage')
        times=np.array([float(rows[i][cols.index('FrameTime')]) for i in ids])
        require(np.isfinite(times).all() and times.min()>0,'frame time')
        peak=int(np.argmax(times))
        i=ids[peak]
        print('wall',name,label,'step',lo+peak,'max',round(times[peak],3),
              'over80',int((times>80).sum()),'gpu',rows[i][cols.index('GPUTime')])
        # These counters vary with engine build and platform.
        for k in ('Exclusive/RenderThread/RDG_Execute','Shaders/NumShaderMapsUsedForRendering'):
            if k in cols:
                print(k,rows[i-1][cols.index(k)],rows[i][cols.index(k)])
    return paths,log


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('views','keys','timing'))
    args=parser.parse_args()
    if args.mode=='timing':
        timings(args.base,benchmark,local=True)
    else:
        (keys if args.mode=='keys' else views)(args.base)
    print('PASS',args.mode)

"""Compare the second ford on foot and in flight. Check the route around both lamps."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import inspect_channels, inspect_mohui, require
from shequ_check import RUN
from yuyin_check import read_capture_file

SHOTS = (110,273,283,291,296,312,331,396,401,409,418,434,519,560,600,609,618)


def read(root, name, new=True):
    text = (root/(name+'.log')).read_text(errors='replace')
    require('LogExit: Exiting.' in text and 'LoadMap(/Game/Maps/L_JinCi_Detail)' in text and
            '-UserDir=' in text and ('-JinCiOldYingqu' in text)!=new and
            not re.search(r'JC_FAIL|: Error:|Ensure condition failed|Fatal error:|Failed to compile Material',text),
            name+' launch')
    inspect_mohui(name,text,quchi=True,yingqu=new)
    inspect_channels(name,text,chengli=True,piaoxing=True,huilan=True,shequ=True)
    require('JC_QUTAI beds=96 tufts=132 grains=144 triangles=130176' in text and
            'JC_SAVE ' not in text and 'JC_LOAD ' not in text,name+' plants or save')
    return text


def keys(root):
    traces=[]
    for name in ('before','after'):
        new=name=='after'
        text=read(root,name,new)
        require('-JinCiYingquKeys' in text and 'JC_YINGQU_END routes=9' in text,'incomplete run')
        for i in range(9):
            rows=re.findall(rf'JC_YINGQU_RUN route={i} step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) '
                            r'wet=(\d) exit=(-?\d) pages=(\d) goal=([^\r\n]+)',text)
            require([int(r[0]) for r in rows]==list(range(30,172)),name+' steps')
            require(all(r[6]=='1' for r in rows),name+' rubbing changed')
            if i==6:
                traces.append(rows)
            wet=[abs(float(r[2])) for r in rows if r[4]=='1']
            cues=[r[-1] for r in rows]
            finish=float(rows[-1][1])
            if not new and i<2:
                require(not wet and finish<-27530.,'baseline did not reproduce the obstruction')
                continue
            if not new:
                continue
            require(wet and any(r[5]=='1' for r in rows) and finish>-26280.,'missed ford '+str(i))
            require(any('已过第二渠' in c and '前往第三渠' in c for c in cues), 'next direction')
            guide=[c for c in cues if '回石道去第二渠' in c]
            if i!=6:
                require(guide and ('先绕开石灯' in cues[0])==(i in (2,3)), 'wrong approach')
            starts=sum('回石道去第二渠' in c and (k==0 or c!=cues[k-1]) for k,c in enumerate(cues))
            print('path',i,'max wet |y|',max(wet),'corrections',starts,'exit x',finish)
            require(starts==int(i!=6) and max(wet)<(510. if i in (4,5,7,8) else 45.),'erratic cues or drift')
    require(traces[0]==traces[1],'axis changed')


def route(root,name,new):
    text=read(root,name,new)
    require('-JinCiShequTiming' in text and '-fps=30' in text,'route setup')
    events=RUN.findall(text)
    tracks,frames=[],[]
    for shot in (2,3):
        take=[r for r in events if r[1]==str(shot) and 30<=int(r[2])<=114]
        require([int(r[2]) for r in take]==list(range(30,115)),name+' incomplete walk')
        require(any(r[8]=='1' for r in take)==(shot==3) and take[-1][10]=='1' and
                'W 去第三渠' in take[-1][-1] and 'S 回第二渠' in take[-1][-1],name+' wet or landing')
        if shot==2:
            require(any(r[7]=='0' and abs(float(r[3])+26400)<100 for r in take),name+' jump')
        else:
            require(any(r[8]=='1' and r[9]=='1' for r in take),name+' missing foot wake')
        tracks.extend([[float(v) for v in r[1:-1]] for r in take])
        frames.extend([int(r[0]) for r in take[10:70]])
    return text,np.array(tracks),frames


def views(root):
    pictures=[]
    for name in ('before','after'):
        text,track,_=route(root,name,name=='after')
        if not pictures:
            anchor=track
        else:
            require(np.allclose(track,anchor,atol=.05,rtol=0),'movement or eye changed')
        require('JC_YINGQU_VIEWS count=17' in text,'missing view')
        shots=re.findall(r'Tracing Screenshot "Cut(\d+)" taken with size: 1400 x 850',text)
        require(tuple(map(int,shots))==SHOTS,'missing screenshot')
        group={}
        for i in SHOTS:
            with Image.open(root/name/'Saved/Yingqu'/f'Cut{i}.png') as im:
                require(im.size==(1400,850),name+' resolution')
                group[i]=np.asarray(im.convert('RGB')).mean(axis=2).astype(np.float32)
                require(group[i].std()>8,name+' empty frame')
        pictures.append(group)
    old,new=pictures
    require(abs(old[283][140:390]-new[283][140:390]).mean()<2,'land camera')
    for i in (283,296,409,519,560,609):
        count=int((abs(old[i]-new[i])>8).sum())
        print(i,'pixels changing >8',count)
        require(count>10000,'missing surface change')
    ink=[np.percentile(p[283][436:512,740:910],[5,50]) for p in pictures]
    ripples=[p[519][530:602,250:550].std() for p in pictures]
    print('ink 5th / median',ink,'ripple deviation',ripples)
    require(ink[1][0]>ink[0][0]+5 and ink[1][1]-ink[1][0]>6,'ink lost or opaque')
    require(ripples[1]>ripples[0]*1.2,'flat reflection')


def timing(root):
    anchor=None
    for name in ('Base01','New01','New02','Base02'):
        text,track,frames=route(root,name,'New' in name)
        require('Tracing Screenshot' not in text,'timing with captures')
        csv,=(root/name/'Saved/Profiling/CSV').glob('Profile*.csv')
        columns,data=read_capture_file(csv,477)
        samples=np.array([[float(data[i][columns.index(c)]) for c in
                           ('GPUTime','FrameTime','View/PosX','View/PosY','View/PosZ')] for i in frames])
        require(np.isfinite(samples).all() and samples[:,:2].min()>0,'invalid timing')
        if anchor is None:
            anchor=track,samples[:,2:]
        require(np.allclose(track,anchor[0],atol=.05,rtol=0) and
                np.allclose(samples[:,2:],anchor[1],atol=.25,rtol=0),'different paths')
        print(name,'GPU p50/p95, frame p50/p95',np.percentile(samples[:,:2],[50,95],axis=0).T.round(3).tolist())
        for label,part,indices in zip(('jump','walk'),np.split(samples[:,:2],2),np.split(np.array(frames),2)):
            print(name,label,'GPU/frame p50 p95 max',np.percentile(part,[50,95,100],axis=0).T.round(3).tolist())
            peak=indices[np.argmax(part[:,1])]
            times={c:round(float(data[peak][columns.index(c)]),3)
                   for c in ('GameThreadTime','RenderThreadTime','GPUTime') if c in columns}
            print('slowest frame',peak,times)
            for key in ('GPU/Basepass','GPU/ShadowDepths'):
                if key in columns:
                    print(key,'median',round(float(np.median([float(data[i][columns.index(key)])
                                                            for i in indices])),3))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    p.add_argument('mode',choices=('views','timing','keys'))
    a=p.parse_args()
    {'views':views,'keys':keys,'timing':timing}[a.mode](a.root)
    print('PASS',a.mode)

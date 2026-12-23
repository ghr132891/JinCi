"""A continuous trip from the gate to the stage, including both rubbings."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import inspect_lushi, require
from yuyin_check import read_capture_file

FRAMES = (45,95,125,153,175,188,201,224,259,273,308,334,349,365,391,444,510,552,598,642,656,672,682,701,720,745)
TIMES = ('Cold01','Base01','New01','New02','Base02','Cold02')
RUN = re.compile(r'JC_LUSHI_RUN step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) wet=(\d+) '
                 r'lock=(-?\d+) near=(-?\d+) pages=(\d+) read=(\d+) cue=([^\r\n]+)')


def inspect(folder,name,mode,*,continued=False):
    text=(folder/(name+'.log')).read_text(errors='replace')
    cold=name.startswith('Cold')
    prior=not continued and (name.startswith('Base') or name=='before')
    new=not (cold or prior)
    require('LoadMap(/Game/Maps/L_JinCi_Detail)' in text and '-UserDir=' in text and
            'LogExit: Exiting.' in text and '-JinCiLushiStudy' in text and '-fps=30' in text and
            ('-JinCiOldLushi' in text)==prior and ('-JinCiOldPuze' in text)==cold and
            ('-JinCiLushiFollow' in text)==(name=='Follow') and
            not re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|JC_SAVE |JC_LOAD ',text),
            name+' map, mode or exit')
    inspect_lushi(name,text,new)
    require(text.count('JC_PUZE_FILM warm=1 marks=0 collision=0')==int(not cold) and
            'JC_LUSHI_END pages=2 read=0 wet=0 visible=0' in text,'wet film')
    guide=re.findall(r'JC_LUSHI_SCROLL step=(\d+) guide=(\d)',text)
    require(guide==[(str(step),str(int(new and step in (672,701,745))))
                    for step in (598,672,701,720,745)],'lesson and scroll handoff')
    rows=[row for row in RUN.findall(text) if int(row[0])<=750]
    require([int(row[0]) for row in rows]==list(range(32,751)),'missing input')
    trace=np.array([[float(x) for x in r[:-1]] for r in rows])
    require(np.isfinite(trace).all() and trace[0,1]==-30400 and
            np.max(np.linalg.norm(np.diff(trace[:,1:3],axis=0),axis=1))<21,'route discontinuity')
    wet=trace[:,4].astype(int)
    require([int(m) for m in wet[1:][np.diff(wet)!=0]]==[1,0,2,0,4,0],'ford order')
    require(np.all(trace[:,5]==np.where((trace[:,0]>=585)&(trace[:,0]<611),23,-1)),'lock/unlock')
    require(np.all(trace[:,8]==((trace[:,0]>=713)&(trace[:,0]<729))),'journal')
    received=np.flatnonzero(np.diff(trace[:,7]))+1
    require(len(received)==2 and trace[received,7].tolist()==[1,2] and
            trace[received-1,6].tolist()==[0,1] and received[0]<145 and 630<received[1]<678,'rubbings')
    if new:
        require('按 E 拓下倒字' in rows[received[1]-1][-1] and '沿石道前往献殿' in rows[-1][-1] and
                any('北柱倒字' in r[-1] and '按 W+D' in r[-1] for r in rows),'scroll guidance')
    marks=re.findall(r'JC_YUSHI_STEP frame=(\d+) (id=[^\r\n]+)',text)
    require(len(marks)==12 and [sum(a<int(f)<b for f,_ in marks) for a,b in
            ((189,239),(271,321),(346,396))]==[4,4,4],'wet prints')
    shots=re.findall(r'Tracing Screenshot "Way(\d+)" taken with size: 1400 x 850',text)
    require(tuple(map(int,shots))==(FRAMES if mode=='views' else ()),'screenshots')
    print(name,'pages at',trace[received,0].astype(int).tolist(),'footprints',len(marks),'finish',trace[-1,1:3])
    return trace,marks


def timing(folder,name):
    csv,=(folder/name/'Saved/Profiling/CSV').glob('Profile*.csv')
    cols,rows=read_capture_file(csv,792)
    columns=['FrameTime','GPUTime','View/PosX','View/PosY','View/PosZ']
    data=np.array([[float(row[cols.index(k)]) for k in columns] for row in rows[:751]])
    run=data[32:751,:2]
    require(np.isfinite(data[1:]).all() and np.min(run)>0,'invalid times')
    print(name,'opening 1..31',round(float(data[1:32,0].sum()),2),
          'frame/GPU p50,p95,peak',np.percentile(run,[50,95,100],axis=0).T.round(2).tolist(),
          'bank peaks',[round(float(data[a:b,0].max()),2) for a,b in ((189,220),(271,302),(346,377))],
          'over 32ms',[(int(f),round(float(data[f,0]),1)) for f in np.flatnonzero(run[:,0]>32)+32])
    return data[32:,2:]


def views(folder):
    for frame in FRAMES:
        def load(name):
            with Image.open(folder/name/'Saved/Lushi'/f'Way{frame}.png') as im:
                a=np.asarray(im.convert('RGB'),dtype=np.int16)
                require(a.shape==(850,1400,3) and a.std()>8,'invalid screenshot')
                return a
        before,after=load('before'),load('after')
        delta=abs(after-before).mean(axis=2)
        changed=int((delta[440:730]>8).sum())
        print(frame,'changed paving region',changed,'mean',round(float(delta.mean()),3))
        if frame in (45,95,224,308,391,444,510):
            require(changed>3000,'pavement missing')


def main(root,mode):
    names=TIMES if mode=='timing' else ('before','after','Follow') if mode=='keys' else ('before','after')
    for name in names:
        trace,marks=inspect(root,name,mode)
        if name==names[0]:
            reference,stamps=trace,marks
        end=618 if name=='Follow' else len(trace)
        require(np.allclose(trace[:end],reference[:end],atol=.05,rtol=0) and stamps==marks,'different route')
        if mode=='timing':
            cameras=timing(root,name)
            if name==names[0]:
                anchor=cameras
            require(np.allclose(cameras,anchor,atol=.25,rtol=0),'different camera')
    if mode=='views':
        views(root)
    print('PASS',mode)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    p.add_argument('mode',choices=('keys','views','timing'))
    args=p.parse_args()
    main(args.root,args.mode)

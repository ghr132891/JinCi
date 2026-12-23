"""Continuous gate-to-pond, yard turn and missed-rubbing tests for JinCi."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import inspect_chiwen, inspect_tingjing, require
from lushi_check import RUN as GATE, inspect
from taiyin_check import RUN as EXIT, journey
from yuyin_check import read_capture_file

FRAMES=(1040,1054,1078,1100,1124,1146,1167,1182,1205,1231,1251,1272,1280,1305,1336,1358,1380,1402,1424,1446,1468)
RUN=re.compile(r'JC_TINGJING_RUN step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) yaw=([-\d.]+) '
               r'pages=(\d+) near=(-?\d+) read=(\d+) lock=(-?\d+) cue=([^\r\n]*?) detail=\[([^\r\n]*)\]')
KEYS=('North','South','ReverseNorth','ReverseSouth','Missed')


def passage(root,name,mode):
    text=(root/(name+'.log')).read_text(errors='replace')
    prior=name.startswith('Base') or name=='before'
    missed=name=='Missed'
    require('LoadMap(/Game/Maps/L_JinCi_Detail)' in text and '-UserDir=' in text and
            '-JinCiTingjingStudy' in text and '-fps=30' in text and 'LogExit: Exiting.' in text and
            ('-nullrhi' in text.lower())==(mode=='keys') and
            ('-JinCiOldTingjing' in text)==prior and ('-JinCiTingjingMissed' in text)==missed and
            ('-JinCiTingjingViews' in text)==(mode=='views') and
            'JC_TINGJING_END pages=2 wet=0 read=0 lock=-1' in text and
            not re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|JC_SAVE |JC_LOAD ',text),
            name+' map, mode, shader or exit')
    inspect_tingjing(name,text,active=not prior)
    inspect_chiwen(name,text,grouped=True,shelf=True,tanwen=True,puze=True)
    if missed:
        gate=GATE.findall(text)
        stage=EXIT.findall(text)
        require([int(r[0]) for r in gate+stage]==list(range(32,1020)) and
                [r[7] for r in gate[-30:]]==['1']*30 and all(r[5]=='1' for r in stage),
                'missing or already collected page')
        first=np.array([[float(x) for x in row[:4]] for row in gate+stage])
    else:
        start,_=inspect(root,name,'keys',continued=True)
        stage=journey(text,'route','lane-keys' if mode=='keys' else 'plain',start[-1,1:4],continued=True)
        first=np.concatenate((start[:,:4],stage[:,:4]))
    end=2410 if mode=='keys' and not missed else 1470
    rows=[r for r in RUN.findall(text) if int(r[0])<=end]
    require([int(r[0]) for r in rows]==list(range(1020,end+1)),name+' missing lane steps')
    t=np.array([[float(x) for x in row[:-2]] for row in rows])
    track=np.concatenate((first,t[:,:4]))
    require(np.isfinite(track).all() and track[0,1]==-30400 and
            np.max(np.linalg.norm(np.diff(track[:,1:3],axis=0),axis=1))<21,
            name+' route discontinuity')
    require(np.all(t[:,8]==-1) and np.all(abs(t[:,3]-3692)<3),name+' lock or ground')
    print(name,'finish',t[-1,1:4].tolist(),'pages',t[-1,5])
    if missed:
        recovered=np.flatnonzero(np.diff(t[:,5]))
        require(len(recovered)==1 and t[recovered[0],6]==1 and t[-1,5]==2 and
                np.all(t[:,7]==((t[:,0]>1380)&(t[:,0]<=1400))) and
                any('补拓倒字' in r[-1] for r in rows) and
                t[-1,1]<-19190 and abs(t[-1,2]-550)<180,'missed page or journal')
    else:
        require(np.all(t[:,5]==2) and not np.any(t[:,7]),name+' journal or pages')
        guide=[r for r in rows if -14100<float(r[1])<-10900 and abs(float(r[2]))<510]
        require(guide and all(('过池后可访两院' in r[-2])!=prior for r in guide),
                name+' early side gate hint')
        if mode=='keys':
            north=name.endswith('North')
            back=name.startswith('Reverse')
            key='A' if back==north else 'D'
            label='北院听瓦' if north else '南院试水'
            inward='W' if back else 'S'
            outward='S' if back else 'W'
            require(np.all(abs(t[:,4])==(180 if back else 0)) and
                    all(r[-2].startswith(outward+' 去献殿') for r in guide) and
                    any(key+' '+label in r[-1] and outward+' 去献殿' in r[-1] for r in rows) and
                    all(label+'  ·  按 '+key+' 穿过院门' in r[-2] for r in rows if 1300<=int(r[0])<=1400) and
                    all(label+'  ·  按 '+inward+' 沿池前行' in r[-2] for r in rows if 1600<=int(r[0])<=1780) and
                    abs(t[-1,1]+16100)<140 and abs(t[-1,2]-(5800 if north else -5600))<100,
                    name+' incorrect prompt or doorway')
            if north:
                require('JC_TINGJING_YARD step=2400 tiles=1 cups=0' in text and
                        re.findall(r'JC_TINGWA_STEP cell=(\d+) quiet=1 gain=0.16 ',text)==['4','3'],
                        name+' quiet tiles')
            else:
                require('JC_TINGJING_YARD step=2080 tiles=0 cups=1 busy=0 played=0' in text and
                        'JC_TINGJING_YARD step=2110 tiles=0 cups=1 busy=1' in text and
                        'JC_TINGJING_YARD step=2400 tiles=0 cups=1 busy=0 played=1' in text and
                        'JC_LIANGQUAN_START large=5' in text and 'JC_LIANGQUAN_STOP large=2 small=3' in text,
                        name+' incomplete pour')
        else:
            require(-7990<t[-1,1]<-7700 and abs(t[-1,2])<130 and
                    any('金环' in r[-2] for r in rows),name+' hall approach')
    shots=re.findall(r'Tracing Screenshot "Lane(\d+)" taken with size: 1400 x 850',text)
    require(tuple(map(int,shots))==(FRAMES if mode=='views' else ()),'missing frames')
    cams=re.findall(r'JC_ART_CAMERA eye=[^\r\n]+',text)
    require(len(cams)==(6 if mode=='views' else 0),'close views')
    return track,cams


def frames(root):
    for frame in FRAMES:
        def load(name):
            with Image.open(root/name/'Saved/Tingjing'/f'Lane{frame}.png') as im:
                a=np.asarray(im.convert('RGB'),dtype=np.int16)
                require(a.shape==(850,1400,3) and a.std()>8,'damaged frame')
                return a
        delta=abs(load('after')-load('before')).mean(axis=2)
        changed=int((delta[225:702]>10).sum())
        print(frame,'mid-frame pixels',changed,'mean',round(float(delta.mean()),3))
        if frame>=1358:
            require(changed>4000,'shore vegetation missing')
        if frame in (1040,1078,1100):
            require(changed>400,'lane vegetation missing')


def timing(folder):
    csv,=(folder/'Saved/Profiling/CSV').glob('Profile*.csv')
    cols,rows=read_capture_file(csv,1515)
    data=np.array([[float(row[cols.index(key)]) for key in
                    ['FrameTime','GPUTime','View/PosX','View/PosY','View/PosZ']] for row in rows[1:1471]])
    require(np.isfinite(data).all() and np.min(data[31:,:2])>0,'incorrect timing')
    run=data[1019:1336,:2]
    print(folder.name,'opening',round(float(data[:31,0].sum()),2),
          'pond frame/GPU p50,p95,max',np.percentile(run,[50,95,100],axis=0).T.round(2).tolist(),
          'over 32ms',[(int(i+32),round(float(data[31+i,0]),2)) for i in np.flatnonzero(data[31:,0]>32)])
    return data[31:,2:]


def main(root,mode):
    names={'views':('before','after'),'timing':('Base01','New01','New02','Base02'),'keys':KEYS}[mode]
    for name in names:
        track,cams=passage(root,name,mode)
        if name==names[0]:
            route,closeups=track,cams
        end=620 if name=='Missed' else 986 if mode=='keys' else len(track)
        require(np.allclose(route[:end],track[:end],atol=.05,rtol=0) and closeups==cams,'different route')
        if mode=='timing':
            camera=timing(root/name)
            if name==names[0]:
                anchor=camera
            require(np.allclose(camera,anchor,atol=.25,rtol=0),'different camera')
    if mode=='views':
        frames(root)
    print('PASS',mode)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    p.add_argument('mode',choices=('keys','views','timing'))
    args=p.parse_args()
    main(args.root,args.mode)

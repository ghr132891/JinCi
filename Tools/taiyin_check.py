"""Check the gate-to-pools route, the two stage beds and the return hints."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import inspect_shuyuan, inspect_tingjing, inspect_xianchu, require
from lushi_check import inspect
from yuyin_check import read_capture_file

FRAMES=(757,767,781,798,806,818,835,851,864,886,914,955,1002,1044,1070,1096)
RUN=re.compile(r'JC_TAIYIN_RUN step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) yaw=([-\d.]+) '
               r'pages=(\d+) lock=(-?\d+) read=(\d+) cue=([^\r\n]+)')
BED=re.compile(r'JC_TAIYIN_BED side=(-?1) inside=([\d.]+) lamp=([\d.]+) span=([\d.]+) height=([\d.]+)')


def beds(text,new):
    found=sorted(BED.findall(text))
    require([row[0] for row in found]==(['-1','1'] if new else []),'stage beds')
    for side,inside,lamp,span,height in found:
        # Stay outside the pillar line. Leave a 1.5 m radius around each
        # lamp and fit the bed within the 9.98 m pillar-to-lamp interval.
        require(float(inside)>695 and float(lamp)>150 and 600<float(span)<998 and
                100<float(height)<180,'road clearance or plants on side '+side)
    count=2387504+inspect_shuyuan('stage',text)+inspect_tingjing('stage',text)+inspect_xianchu('stage',text)
    require(f'JC_GARDEN_ZONE zone=walk batches=40 triangles={count} ready=1' in text,'walk budget')


def journey(text,name,mode,first,shuyuan=False,*,continued=False):
    old=name.endswith('Old') or name.startswith('Base') or name=='before'
    if shuyuan:
        require(('-JinCiOldShuyuan' in text)==old and mode!='keys','spring control')
        inspect_shuyuan(name,text,active=not old)
        if not old:
            warm='JC_SHUYUAN_WARM pads=M_LianyaoLeaf queued='
            require(warm in text and 'JC_LIANYAO pads=42 material=M_LianyaoLeaf collision=0' in text
                    and text.index(warm)<text.index('JC_LIANYAO pads='),'late or missing leaf preparation')
        old=False
    require(('-JinCiOldTaiyin' in text)==old and '-JinCiTaiyinStudy' in text and
            ('-JinCiTaiyinViews' in text)==(mode=='views') and
            ('-nullrhi' in text.lower())==(mode in ('keys','lane-keys')) and
            'JC_TAIYIN_END pages=2 read=0 wet=0 visible=0' in text,'wrong route or state')
    beds(text,not old)
    shots=re.findall(r'Tracing Screenshot "Exit(\d+)" taken with size: 1400 x 850',text)
    require(tuple(map(int,shots))==(FRAMES if mode=='views' else ()),'missing shots')
    cameras=re.findall(r'JC_ART_CAMERA eye=[^\r\n]+',text)
    require(len(cameras)==(6 if continued and '-JinCiTingjingViews' in text else 3 if mode=='views' else 0),'close-up cameras')
    rows=[r for r in RUN.findall(text) if int(r[0])<=1019]
    require([int(r[0]) for r in rows]==list(range(751,1020)),'missing step')
    t=np.array([[float(x) for x in r[:-1]] for r in rows])
    require(np.isfinite(t).all() and np.all(t[:,5:]==[2,-1,0]) and
            np.allclose(t[0,1:4],first,atol=.05,rtol=0) and
            np.max(np.linalg.norm(np.diff(t[:,1:4],axis=0),axis=1))<21 and
            np.all(abs(t[:,3]-3692)<2),'path, lock, journal or pages')
    cues=[r[-1] for r in rows]
    turns=sum(a!=b for a,b in zip(cues,cues[1:]))
    stalled=int((np.diff(t[15:259,1])<1).sum())
    print(name,'end',t[-1,1:3],'lateral peak',abs(t[:,2]).max(),'changes',turns,'stalled',stalled)
    if not old:
        require(t[-1,1]>-14855 and max(abs(t[:,2]))<525 and stalled==0 and
                any('石灯之间' in c for c in cues) and '两院' in cues[-1],'pool arrival')
        require(turns<=12,'unstable directions')
        require(any('回到石道中央' in c for c in cues),'no correction')
        for cue,y in zip(cues,t[:,2]):
            if '回到石道中央' in cue:
                require(cue.startswith('W+A ' if y>0 else 'W+D '),'wrong direction')
    else:
        require(not any('回到石道中央' in c for c in cues),'baseline')
    if mode=='keys':
        slant=name.startswith('Slant')
        require(np.all(t[:,4]==(13 if slant else -16)),'yaw')
        if old:
            require(stalled>20 if slant else t[-1,2]<-695,'baseline missed obstruction or drift')
        elif not slant:
            require(any('W+D 回到' in c for c in cues),'south correction')
    return t


def timings(folder):
    path,=(folder/'Saved/Profiling/CSV').glob('Profile*.csv')
    cols,rows=read_capture_file(path,1060)
    data=np.array([[float(row[cols.index(k)]) for k in
                    ['FrameTime','GPUTime','View/PosX','View/PosY','View/PosZ']] for row in rows[1:1020]])
    require(np.isfinite(data).all() and data[31:,:2].min()>0,'timing values')
    run=data[750:,:2]
    print(folder.name,'frames 32..1019 over 32ms',
          [(int(i+32),round(float(data[31+i,0]),2)) for i in np.flatnonzero(data[31:,0]>32)])
    print(folder.name,'opening ms',round(float(data[:31,0].sum()),2),
          'exit frame/GPU p50,p95,peak',np.percentile(run,[50,95,100],axis=0).T.round(2).tolist(),
          'frames >32ms',int((run[:,0]>32).sum()))
    return data[31:,2:]


def compare(root,shuyuan=False):
    for frame in FRAMES:
        def load(name):
            with Image.open(root/name/'Saved/Taiyin'/f'Exit{frame}.png') as im:
                a=np.asarray(im.convert('RGB'),dtype=np.int16)
                require(a.shape==(850,1400,3) and a.std()>8,'invalid screenshot')
                return a
        delta=abs(load('after')-load('before')).mean(axis=2)
        changed=int((delta[200:705]>10).sum())
        print(frame,'changed pixels in mid-frame',changed)
        if shuyuan:
            if frame in (1044,1070):
                require(changed>300,'no moss transition in the near view')
        elif frame in (798,806,1044,1070,1096):
            require(changed>1000,'plants missing')


def main(root,mode,shuyuan=False):
    names={'keys':('SlantOld','Slant','SouthOld','South'),'views':('before','after'),
           'timing':('Base01','New01','New02','Base02')}[mode]
    for name in names:
        start,marks=inspect(root,name,'keys',continued=True)
        text=(root/(name+'.log')).read_text(errors='replace')
        end=journey(text,name,mode,start[-1,1:4],shuyuan)
        if name==names[0]:
            prior,prints,trace=start,marks,end
        require(np.allclose(start,prior,atol=.05,rtol=0) and marks==prints,'different gate route')
        if mode=='views':
            cameras=re.findall(r'JC_ART_CAMERA eye=[^\r\n]+',text)
            if name==names[0]:
                closeups=cameras
            require(cameras==closeups,'different framing')
        if mode!='keys':
            require(np.allclose(end,trace,atol=.05,rtol=0),'different stage route')
        if mode=='timing':
            camera=timings(root/name)
            if name==names[0]:
                anchor=camera
            require(np.allclose(camera,anchor,atol=.25,rtol=0),'different camera')
    if mode=='views':
        compare(root,shuyuan)
    print('PASS',mode)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    p.add_argument('mode',choices=('keys','views','timing'))
    p.add_argument('--shuyuan',action='store_true')
    args=p.parse_args()
    main(args.root,args.mode,args.shuyuan)

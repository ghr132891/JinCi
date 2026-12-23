"""Exercise both window bays, turn away from the pillars and rejoin the entrance."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import inspect_xianchu, inspect_xianhuan, require
from yuyin_check import read_capture_file

FRAMES=tuple(side*160+i for side in range(2) for i in (4,19,32,52,76,88,108,131))
REAR_FRAMES=tuple(side*160+i for side in range(2) for i in (4,19,32,52,76,88,99,108,117,131,137))
ROW=re.compile(r'JC_XIANCHU_RUN i=(\d+) x=([-.\d]+) y=([-.\d]+) z=([-.\d]+) yaw=([-.\d]+) '
               r'walk=(\d) ready=(\d) goal=\[(.*?)\] tip=\[(.*?)\]')


def route(path,name,mode,*,rear=False):
    text=path.read_text(errors='replace')
    active=name!='before' and not name.startswith('Base')
    reverse=name=='reverse'
    views=mode=='views'
    require('LoadMap(/Game/Maps/L_JinCi_Detail)' in text and '-UserDir=' in text and
            '-JinCiXianchuStudy' in text and ('-JinCiXianhuanStudy' in text)==rear and
            ('-JinCiOldXianchu' in text)==(not active and not rear) and
            ('-JinCiXianchuReverse' in text)==reverse and ('-JinCiXianchuViews' in text)==views and
            ('-nullrhi' in text.lower())==(mode=='keys') and ('-csvGpuStats' in text)==(mode=='timing') and
            'JC_XIANCHU_END entered=1' in text and 'LogExit: Exiting.' in text and
            not re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|JC_SAVE |JC_LOAD ',text),
            name+' map, mode, session or transfer')
    if rear:
        inspect_xianhuan(name,text,active=active)
    faces=2403312+inspect_xianchu(name,text,active=active or rear)
    require(f'JC_GARDEN_ZONE zone=walk batches=40 triangles={faces} ready=1' in text and
            'JC_TEMPLE_WALK pieces=4291 supports=136 ready=1' in text and
            'JC_HUANWEN radius=265.0 ' in text,name+' walk or supports')
    shots=re.findall(r'Tracing Screenshot "Foot_(\d+)" taken with size: 1400 x 850',text)
    expected=REAR_FRAMES if rear else FRAMES
    require(tuple(map(int,shots))==(expected if views else ()),'capture sequence')
    rows=ROW.findall(text)
    require(len(rows)==320,'missing steps')
    pose=np.array([row[:-2] for row in rows],float)
    i,x,y,z,yaw,walk,ready=pose.T
    first=np.flatnonzero(np.diff(ready,prepend=0)>0)
    inside=(i<301)&((x+7000.)**2+y*y+(z-3690.)**2<265.**2)
    prompts=[row[-2] for row in rows]
    tips=[row[-1] for row in rows]
    require(np.isfinite(pose).all() and np.array_equal(i,np.arange(320)) and
            np.all(abs(yaw[:301])==(180 if reverse else 0)) and np.array_equal(walk,i<301) and
            np.array_equal(inside,ready) and first.tolist()==([124,284] if rear else [123,283]) and
            np.array_equal(inside,['按 E 入献殿' in g for g in prompts]) and
            np.all(abs(x[301:]+4200.)<.1) and np.all(abs(y[301:])<.1) and 500<z[-1]<506,
            name+' key timing or landing')
    for offset,sign in [(0,-1),(160,1)]:
        window=pose[offset:offset+141,1:3]
        pause=[-6716.55,474.55*sign] if rear else [-7030,748*sign]
        nearest=np.maximum(abs(window-[-6814,482*sign])-49.14,0)
        require(np.max(np.linalg.norm(np.diff(window,axis=0),axis=1))<21 and
                np.allclose(window[[0,52,88]],[[-7450,748*sign],[-6716.55,748*sign],pause],atol=.1,rtol=0)
                and np.min(np.linalg.norm(nearest,axis=1))>35,name+' path or pillar clearance')
        if rear:
            key='A' if (sign>0)!=reverse else 'D'
            for step in range(offset+76,offset+101):
                if active:
                    require(prompts[step]=='沿门绕过内柱  ·  按 '+key and '沿门扇横移' in tips[step],
                            name+' lost guidance behind the post')
                else:
                    require(not tips[step] and '回到朱门前' in prompts[step],name+' expected unguided return')
        elif active:
            out='先退到柱前  ·  按 '+('W' if reverse else 'S')
            cross='绕柱回金环  ·  按 '+('A' if (sign>0)!=reverse else 'D')
            require(all(g==out for g in prompts[offset+52:offset+76]) and
                    all(g==cross for g in prompts[offset+88:offset+112]) and
                    all('朱柱之间' in t for t in tips[offset+52:offset+76]) and
                    all('朱门中央' in t for t in tips[offset+88:offset+112]),name+' wrong key or lower prompt')
        else:
            require(not any('退到柱前' in g or '绕柱回金环' in g for g in prompts),'control prompts')
    print(name,'ready',first.tolist(),'landing',pose[-1,1:4].tolist())
    return pose[:,:4]


def timing(folder):
    csv,=(folder/'Saved/Profiling/CSV').glob('Profile*.csv')
    cols,rows=read_capture_file(csv,375)
    data=np.array([[float(r[cols.index(k)]) for k in
                    ('FrameTime','GPUTime','View/PosX','View/PosY','View/PosZ')] for r in rows])
    require(np.isfinite(data).all() and np.min(data[36:330,:2])>0,'invalid timing')
    window=np.vstack((data[36:171,:2],data[196:331,:2]))
    print(folder.name,'frame/GPU median,p95,peak',np.percentile(window,[50,95,100],axis=0).T.round(2).tolist(),
          'over 32ms',int(np.sum(window[:,0]>32)))
    return data[36:331,2:]


def main(folder,mode,*,rear=False):
    names={'keys':('before','after','reverse'),'views':('before','after'),
           'timing':('Base01','New01','New02','Base02')}[mode]
    for name in names:
        pose=route(folder/(name+'.log'),name,mode,rear=rear)
        if name==names[0]:
            first=pose
        require(np.allclose(first,pose,atol=.1,rtol=0),'path changed')
        if mode=='timing':
            camera=timing(folder/name)
            if name==names[0]:
                anchor=camera
            require(np.allclose(camera,anchor,atol=.25,rtol=0),'camera changed')
    if mode=='views':
        for step in (REAR_FRAMES if rear else FRAMES):
            def frame(name):
                with Image.open(folder/name/'Saved/Xianchu'/f'Foot_{step:03d}.png') as im:
                    a=np.asarray(im.convert('RGB'),dtype=np.int16)
                    require(a.shape==(850,1400,3) and a.std()>8,'broken capture')
                    return a
            diff=abs(frame('before')-frame('after')).mean(axis=2)
            body=int((diff[148:700]>12).sum())
            print(step,'scene',body,'goal',int((diff[48:106,990:]>12).sum()))
            if rear and step%160 in (4,19,32,117,131,137):
                require(body>700,'lattice or hardware missing')
            if not rear and step%160 in (19,32,52,76):
                require(body>700,'window or bases missing')
    print('PASS',mode)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    p.add_argument('mode',choices=['keys','views','timing'])
    p.add_argument('--xianhuan',action='store_true')
    args=p.parse_args()
    main(args.root,args.mode,rear=args.xianhuan)

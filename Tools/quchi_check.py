"""Compare the first ford on the same two traversals and check both save processes."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import inspect_channels, inspect_mohui, require
from shequ_check import RUN
from yuyin_check import read_capture_file

SHOTS = (33,48,54,62,76,110,153,171,191,210,233)


def read(root, name, new=True):
    text = (root/(name+'.log')).read_text(errors='replace')
    require('LogExit: Exiting.' in text and 'LoadMap(/Game/Maps/L_JinCi_Detail)' in text and
            '-UserDir=' in text and ('-JinCiOldQuchi' in text)!=new and
            not re.search(r'JC_FAIL|: Error:|Ensure condition failed|Fatal error:|Failed to compile Material',text),
            name+' launch')
    inspect_mohui(name,text,quchi=new)
    inspect_channels(name,text,chengli=True,piaoxing=True,huilan=True,shequ=True)
    return text


def keys(root):
    cross,write,resume = [read(root,n) for n in ('cross','Write','Resume')]
    require('-JinCiQuchiCross' in cross and 'JC_YINCHI_END routes=6' in cross and
            'JC_SAVE ' not in cross and 'JC_LOAD ' not in cross,'gauge route')
    for i,(side,forward) in enumerate(zip('DWAS','WASD')):
        rows = re.findall(rf'JC_YINCHI_ROUTE run={i} step=(\d+) x=([-\d.]+) y=([-\d.]+) '
                          r'yaw=[-\d.]+ near=(\d) page=(\d) count=(\d) cue=([^\r\n]*)',cross)
        require([int(r[0]) for r in rows]==list(range(32,240)), 'incomplete gauge route')
        require(all(r[4]==r[5] for r in rows) and rows[-1][4]=='1','wrong page')
        tips = [r[-1] for r in rows]
        cues = ['拓下渠尺',f'按 {side} 绕开渠尺',f'按 {forward} 过第一渠',f'{forward} 去水镜台','已过第一渠']
        steps = [next((k for k,t in enumerate(tips) if cue in t),-1) for cue in cues]
        require(steps==sorted(set(steps)) and min(steps)>=0,'missing or misordered prompts '+str(steps))
        path = np.asarray([[float(x),float(y)] for _,x,y,*_ in rows])
        near = path[(path[:,0]>-28152)&(path[:,0]<-28012)]
        require(len(near) and near[:,1].min()>-503 and path[-1,0]>-27780,
                'gauge clearance or incomplete crossing')
        print('route',i,'cues',np.array(steps)+32,'minimum y',near[:,1].min(),'end x',path[-1,0])
    tokens = [set(re.findall(r'-JinCiArchive=([A-Fa-f0-9-]{36})',s)) for s in (write,resume)]
    require(len(tokens[0])==1 and tokens[0]==tokens[1] and 'JC_HANAN_WRITE manual=1 auto=2' in write and
            'JC_HANAN_RESUME manual=1 auto=2 lessons=3 retry=1 canal=1' in resume and
            'JC_SHIXIA_END frames=1660 life=100 pages=2 lessons=3' in resume,'journey restoration')
    rows = re.findall(r'JC_SHIXIA_WALK i=(\d+) x=([-\d.]+).*? goal=\[(.*?)\]',resume)
    require([int(i) for i,x,t in rows]==list(range(1660)),'interrupted return')
    require('S 去水镜台' in rows[1449][2] and '按 W 再过第一渠' in rows[1499][2] and
            float(rows[1499][1])>-27780 and '已回到山门一侧' in rows[1586][2] and
            float(rows[-1][1])<-28020 and '过第一渠' not in rows[-1][2],'wrong first bank after return')
    print('archive',rows[1499],rows[-1])


def route(root,name,new):
    text=read(root,name,new)
    require('-JinCiShequTiming' in text and '-fps=30' in text and
            'JC_SAVE ' not in text and 'JC_LOAD ' not in text,'route setup')
    events=RUN.findall(text)
    tracks,frames=[],[]
    for shot in (0,1):
        take=[r for r in events if r[1]==str(shot) and 30<=int(r[2])<=114]
        require([int(r[2]) for r in take]==list(range(30,115)),name+' incomplete walk')
        require(any(r[8]=='1' and 'W 去水镜台' in r[-1] for r in take)
                and any('已过第一渠' in r[-1] for r in take),name+' wet or landing')
        if new:
            require('W 去第二渠' in take[-1][-1] and 'S 回渠尺' in take[-1][-1],'skip rubbing')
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
        shots=re.findall(r'Tracing Screenshot "Ford(\d+)" taken with size: 1400 x 850',text)
        require(tuple(map(int,shots))==SHOTS,'missing screenshot')
        group={}
        for i in SHOTS:
            with Image.open(root/name/'Saved/Screenshots/MacEditor'/f'Ford{i}.png') as im:
                require(im.size==(1400,850),name+' resolution')
                group[i]=np.asarray(im.convert('RGB')).mean(axis=2).astype(np.float32)
                require(group[i].std()>8,name+' empty frame')
        pictures.append(group)
    old,new=pictures
    require(abs(old[48][120:410]-new[48][120:410]).mean()<2,'land camera')
    for i in (48,62,191):
        print(i,'pixels changing >8',int((abs(old[i]-new[i])>8).sum()))
        require((abs(old[i]-new[i])>8).sum()>10000,'surface missing')
    for x0,x1,y0,y1 in ((620,745,670,725),(320,511,690,763)):
        stats=[np.percentile(p[62][y0:y1,x0:x1],[5,50]) for p in pictures]
        print('ink 5th / median',stats)
        require(stats[1][0]>stats[0][0]+6 and stats[1][1]-stats[1][0]>6,'ink lost or opaque')
    banks=[p[48][565:577,750:1060].mean() for p in pictures]
    ripple=[p[62][603:722,810:1060].std() for p in pictures]
    print('bank mean',banks,'ripple deviation',ripple)
    require(3<banks[1]-banks[0]<18 and ripple[1]>ripple[0]*1.1,'bank or surface detail')


def timing(root):
    anchor=None
    for name in ('Base01','New01','New02','Base02'):
        text,track,frames=route(root,name,'New' in name)
        require('Tracing Screenshot' not in text,'timing with captures')
        csv,=(root/name/'Saved/Profiling/CSV').glob('Profile*.csv')
        columns,data=read_capture_file(csv,237)
        samples=np.array([[float(data[i][columns.index(c)]) for c in
                           ('GPUTime','FrameTime','View/PosX','View/PosY','View/PosZ')] for i in frames])
        require(np.isfinite(samples).all() and samples[:,:2].min()>0,'invalid timing')
        if anchor is None:
            anchor=track,samples[:,2:]
        require(np.allclose(track,anchor[0],atol=.05,rtol=0) and
                np.allclose(samples[:,2:],anchor[1],atol=.25,rtol=0),'different paths')
        print(name,'GPU p50/p95, frame p50/p95',np.percentile(samples[:,:2],[50,95],axis=0).T.round(3).tolist())


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    p.add_argument('mode',choices=('views','timing','keys'))
    a=p.parse_args()
    {'views':views,'keys':keys,'timing':timing}[a.mode](a.root)
    print('PASS',a.mode)

"""West pool material placement, plant contacts, input prompts and frame pacing."""
import argparse
import ast
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import inspect_chiwen, require
from puting_check import read, keys, timing, travel, SHOTS
from yuyin_check import read_capture_file


def roots(text):
    source=ast.parse(Path(__file__).with_name('puze_water.py').read_text())
    expected,=[ast.literal_eval(n.value) for n in source.body if isinstance(n,ast.Assign)
               and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='ROOTS']
    measured={}
    for y,b,i,x,v,h in re.findall(r'JC_PUZE_ROOT y=(-?1020) bank=(-?1) i=(\d+) x=([\d.]+) v=([\d.]+) size=([\d.]+)',text):
        group=measured.setdefault((int(y)//1020,int(b)),[])
        require(len(group)==int(i),'repeated or missing root')
        group.append((float(x),int(b)*(float(v)-305),float(h)))
    require(expected==measured and sum(map(len,measured.values()))==22,'reed root drift')


def check(root,name):
    text=read(root,name,'Puze')
    current=name!='before' and not name.startswith('Base')
    inspect_chiwen(name,text,grouped=True,shelf=True,tanwen=True,puze=current)
    roots(text)
    return text


def guidance(text,current):
    rows=re.findall(r'JC_(?:PUTING|YINGQU)_RUN .*?x=([-\d.]+) y=([-\d.]+) .*?goal=([^\r\n]+)',text)
    cue='沿石道靠近青衣纸偶  ·  '
    measured=0
    for x,y,goal in rows:
        if goal.startswith(cue):
            distance=np.hypot(float(x)+19800,float(y))
            require(distance>=780 and abs(distance-100*float(goal.split()[-2]))<5.1,'distance to paper')
            measured+=1
    require(measured>=80 if current else measured==0,'paper distance missing or on control')
    if 'JC_PUTING_RUN' in text:
        require(text.count('goal=试印中  ·  按 F 解除锁定')==(30 if current else 0),'release prompt')


def prints(text,current,delay=0,idle=False):
    require(text.count('JC_PUZE_FILM warm=1 marks=0 collision=0')==int(current) and
            text.count('JC_PUZE_DRY active=0 visible=0')==1,'wet film prewarm or drying')
    marks=re.findall(r'JC_YUSHI_STEP frame=(\d+) (id=[^\r\n]+)',text)
    frames=[int(step)-delay for step,_ in marks]
    require(frames==([] if idle else [66,72,79,85]),'missing or extra footprints')
    return [detail for _,detail in marks]


def costs(root):
    for name in ('Base01','New01','New02','Base02'):
        text=(root/(name+'.log')).read_text()
        stamps=prints(text,name.startswith('New'))
        if name=='Base01':
            original=stamps
        require(stamps==original,'foot positions or water changed')
        csv,=(root/name/'Saved/Profiling/CSV').glob('Profile*.csv')
        cols,rows=read_capture_file(csv,477)
        ms=np.array([float(row[cols.index('FrameTime')]) for row in rows[:370]])
        require(np.isfinite(ms).all(),'invalid frame times')
        print(name,'opening frames 1..29 ms',round(float(ms[1:30].sum()),2),
              'first print f69',round(float(ms[69]),2),'peak from f30',round(float(ms[30:].max()),2))


def views(root):
    for name in ('before','after'):
        text=check(root,name)
        stamps=prints(text,name=='after')
        if name=='before':
            old=stamps
        require(stamps==old,'wet footprints differ')
        guidance(text,name=='after')
        route=travel(text)
        cams=re.findall(r'JC_ART_CAMERA ([^\r\n]+)',text)
        if name=='before':
            anchor=route,cams
        require(np.allclose(route,anchor[0],rtol=0,atol=.05) and len(cams)==4 and cams==anchor[1],'view mismatch')
        shots=re.findall(r'Tracing Screenshot "Bank(\d+)" taken with size: 1400 x 850',text)
        require(tuple(map(int,shots))==SHOTS and 'JC_PUTING_END views=20' in text,'incomplete views')
    def load(name,i):
        with Image.open(root/name/'Saved/Puting'/f'Bank{i}.png') as frame:
            rgb=np.asarray(frame.convert('RGB'),dtype=np.int16)
            require(rgb.shape==(850,1400,3) and rgb.std()>8,'invalid screenshot')
            return rgb
    for i in SHOTS:
        delta=abs(load('after',i)-load('before',i)).mean(axis=2)
        print(i,'changed >8',int((delta>8).sum()),'lower half',int((delta[425:]>8).sum()),
              'mean',round(float(delta.mean()),3))
        if i in (436,450,526,540):
            require((delta[425:]>8).sum()>500,'waterline unchanged')
        if i in (40,58,354):
            require(delta.mean()<1.,'unrelated scene change')


def pacing(root,mode):
    for name in (('Walk','Delay','Idle') if mode=='start' else ('Plain','Hidden')):
        text=check(root,name)
        if mode=='start':
            prints(text,True,75 if name=='Delay' else 0,name=='Idle')
        require('Tracing Screenshot' not in text and ('-JinCiDelayPool' in text)==(name=='Delay') and
                ('-JinCiIdlePool' in text)==(name=='Idle') and ('-JinCiHidePoolHUD' in text)==(name=='Hidden'),
                'unexpected mode')
        csv,=(root/name/'Saved/Profiling/CSV').glob('Profile*.csv')
        cols,rows=read_capture_file(csv,477)
        values=np.array([[float(row[cols.index(k)]) for k in
                         ('FrameTime','GPUTime','View/PosX','Exclusive/RenderThread/EventWait')] for row in rows[:370]])
        x=np.array([float(f) for f in re.findall(r'JC_PUTING_RUN step=\d+ x=([-\d.]+)',text)])
        require(x.size==345 and np.isfinite(values).all(),'missing frames')
        if name in ('Walk','Plain'):
            ref=x
        if name=='Delay':
            require(np.allclose(x[75:],ref[:-75],atol=.1,rtol=0),'delayed route')
        if name=='Idle':
            require(np.ptp(x)<.1,'idle moved')
        if name=='Hidden':
            require(np.allclose(x,ref,atol=.1,rtol=0),'HUD changed route')
        print(name,'69,144 frame GPU cameraX renderWait',values[[69,144]].round(2).tolist(),
              'over 32ms',(np.flatnonzero(values[45:,0]>32)+45).tolist())


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    p.add_argument('mode',choices=('keys','views','timing','start','hud'))
    a=p.parse_args()
    if a.mode in ('keys','timing'):
        for run in (('before','after') if a.mode=='keys' else ('Base01','New01','New02','Base02')):
            guidance(check(a.root,run),run=='after' or run.startswith('New'))
        (keys if a.mode=='keys' else timing)(a.root,'Puze')
        if a.mode=='timing':
            costs(a.root)
    elif a.mode=='views':
        views(a.root)
    else:
        pacing(a.root,a.mode)
    print('PASS',a.mode)

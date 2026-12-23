"""Check exposed pier deposits and the staircase-to-hall keyboard route."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image
from check_playtest import require
from nizong_check import route, timings
from tinggen_check import keys as gate


def inspect(log,current):
    require('-JinCiTinggenStudy' in log and '-JinCiZhujiStudy' in log and
            '-JinCiOldTinggen' not in log and ('-JinCiOldZhuji' in log)!=current,'pier variant')
    require('eye=X=2050.000 Y=-587.000 Z=-594.000 target=X=2290.000 Y=-309.000 Z=-660.000 fov=59.0'
            in log,'pier camera')
    pieces=re.findall(r'JC_ZHUJI q=(\d) far=(\d) piers=5 added=(\d+) invalid=(\d+)',log)
    expected=(4990,2740) if "JC_LISHENG q=" in log else (3340,2700)
    if "JC_LIYING q=" in log:
        expected=(5190,2740)
    require(pieces==[(str(q),str(i),str(n),'0') for q in range(4)
                     for i,n in enumerate(expected)]*current,'pier sectors')
    beds=re.findall(r'JC_TINGGEN q=(\d+) tris=(\d+) clearance=([.\d]+) invalid=(\d+) collision=(\d+)',log)
    require([int(row[0]) for row in beds]==list(range(4)),'missing bed')
    for q,count,gap,bad,collision in beds:
        require(0<int(count)<27000 and float(gap)>175 and bad==collision=='0','step clearance or collision')
    layers=re.findall(r'JC_LINYING patch=(\d+) far=(\d+) anchors=(\d+) invalid=(\d+) collision=(\d+)',log)
    require(len(layers)==5,'bank or bed lod')
    for near,far,roots,bad,collision in layers:
        require(int(near)>int(far)>0 and int(roots)>500 and bad==collision=='0','moving roots or collision')
    return sum(int(b[1]) for b in beds)


def turn(log,current):
    cues={int(i):text for i,text in re.findall(
        r'JC_TINGGEN_RUN shot=2 step=(\d+) active=4 known=1 goal=\[(.*?)\] prompt=',log)}
    require(sorted(cues)==list(range(47,210)),'lost rubbing state')
    for i in range(47,128):
        require(cues[i].startswith('上白阶') and cues[i].endswith('按 W'),'stair direction')
    xs={int(i):float(x) for i,x in re.findall(r'JC_NIZONG_RUN shot=2 step=(\d+) xyz=([-.\d]+),',log)}
    for i in range(128,210):
        expect='过桥入殿    /    桥心可选支路'
        if current and i<142:
            expect='走到桥中线  ·  按 W'
        elif current and xs[i]<=1670:
            expect='过桥入殿  ·  按 A'
        require(cues[i]==expect,f'wrong centre or exit {i}, {cues[i]}')
    require(xs[149]==1570 and xs[209]>2100 and all(xs[i]>=xs[i-1] for i in range(151,210)),
            'turn did not advance toward hall')


def check(base,name,current,timed=False):
    takes,log=route(base,name,True,timed)
    count=inspect(log,current)
    label='绕至白阶前  ·  按 S' if current else '过桥入殿    /    桥心可选支路'
    rows=re.findall(r'JC_TINGGEN_RUN shot=0 step=\d+ active=4 known=0 goal=\[(.*?)\]',log)
    require(rows[:len(takes[0])]==[label]*len(takes[0]),'under-deck guide')
    tides=re.findall(r'JC_TINGGEN_TIDE z=([-.\d]+) hidden=(\d+)',log)
    require(tides==[('125.00','4'),('-830.00','0')]*len(takes),'submerged pier deposits')
    if not timed:
        turn(log,current)
        require(np.all(abs(takes[2][-60:,3]+11.85)<.05),'bridge drift')
        print(name,'bed triangles',count,'end',takes[2][-1,2:5])
    return takes,log


def views(base):
    old,_=check(base,'before',False)
    new,_=check(base,'after',True)
    for a,b in zip(old,new):
        require(np.array_equal(a,b),'changed foot path or marks')

    def frame(name,i):
        with Image.open(base/name/'Saved/Nizong'/f'Nizong_{i:04d}.png') as im:
            require(im.size==(1280,800),'view size')
            return np.asarray(im.convert('RGB'),dtype=np.int16)

    for i in (20,98,135,173,204,281,295,350):
        mask=np.abs(frame('after',i)-frame('before',i)).max(axis=2)>12
        print(i,'changed pixels',mask.sum(),'view',mask[135:665].sum(),'objective',mask[50:99,905:].sum())
        if i==20:
            require(mask[135:665].sum()>2000 and mask[50:99,905:].sum()>180,'pier walk or cue')
        elif i in (98,135,173):
            require(mask[135:665].sum()>5000,'missing gravel and folded sedge')
        elif i==204:
            require(mask[232:375,200:1100].sum()>250,'invisible from stair')
        elif i in (281,295):
            require(mask[50:99,905:].sum()>170,'turn cue absent')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path)
    p.add_argument('mode',choices=['views','timing','keys'])
    args=p.parse_args()
    if args.mode=='timing':
        timings(args.base,check)
    elif args.mode=='keys':
        gate(args.base,360)
        log=(args.base/'keys.qa').read_text(errors='replace')
        inspect(log,True)
        require('-JinCiZhujiReturn' in log,'missing backward route')
        cues={int(i):text for i,text in re.findall(
            r'JC_TINGGEN_RUN shot=0 step=(\d+) active=4 known=0 goal=\[(.*?)\]',log)}
        positions=re.findall(r'JC_NIZONG_RUN shot=0 step=(\d+) xyz=([-.\d]+),([-.\d]+),([-.\d]+)',log)
        require(len(positions)==90 and float(positions[-1][2])< -1900.,'no backward walk')
        for i,x,y,z in positions:
            require(abs(float(x)-2390.)<.1 and abs(float(z)+608.)<.8,'walk drift')
            msg=cues[int(i)]
            if float(y)>-1840.:
                require(msg=='绕至白阶前  ·  按 S','lost bed hint')
            elif float(y)<=-1850.:
                require(msg.startswith('桥墩拓片'),'rubbing handoff')
        turn(log,True)
        require('JC_TINGGEN_CANAL step=177 goal=[过桥入殿  ·  按 D]' in (args.base/'canal.qa').read_text(),
                'north stair bearing')
        print('PASS opposite camera turns, A from south, D from north')
    else:
        views(args.base)

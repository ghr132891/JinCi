"""Replay the Nizong walk with the bed material and its footprints held fixed."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image
from check_playtest import require
from nizong_check import route, timings


def check(base,name,current,timed):
    takes,log=route(base,name,True,timed)
    require('JinCiTinggenStudy' in log and ('-JinCiOldTinggen' in log)!=current,name)
    require('eye=X=2360.000 Y=-1775.000 Z=-635.000 target=X=2120.000 Y=-1925.000 Z=-679.000 fov=59.0' in log,
            'close camera changed')
    geometry=re.findall(r'JC_TINGGEN q=(\d+) tris=(\d+) clearance=([.\d]+) invalid=(\d+) collision=(\d+)',log)
    require([g[0] for g in geometry]==(list('0123') if current else []),'sector count')
    for q,tris,clearance,bad,collision in geometry:
        require(0<int(tris)<27000 and float(clearance)>175 and bad==collision=='0',f'sector {q}')
    tides=re.findall(r'JC_TINGGEN_TIDE z=([-.\d]+) hidden=(\d+)',log)
    expected=[('125.00','4'),('-830.00','0')]*len(takes) if current else []
    require(tides==expected,'submerged reed visibility')
    goals={}
    for shot,step,count,known,goal,prompt in re.findall(
            r'JC_TINGGEN_RUN shot=(\d+) step=(\d+) active=(\d+) known=(\d+) goal=\[(.*?)\] prompt=\[(.*?)\]',log):
        i,j=int(shot),int(step)
        require(int(count)==4*current and int(known)==int(i==2 and j>=47),'visibility or page')
        goals[i,j]=(goal,prompt)
    for i,take in enumerate(takes):
        for row in take:
            j=int(row[1])
            goal,prompt=goals[i,j]
            if not current or (i==2 and j>=128):
                require('过桥入殿' in goal,f'old goal {i} {j}')
            elif i!=2 or j<45:
                require(goal.startswith('桥墩拓片') and '按 ' in goal,'no bearing')
            elif j<47:
                require('可拓印' in goal and '拓印  ·  飞梁桥墩' in prompt,'E missing')
            else:
                require(goal.startswith('上白阶') and goal.endswith('按 W'),f'climb interrupted {j}')
                require(abs(float(goal.split()[1])-(-row[3]-300.)*.01)<.051,'distance')
    if current:
        require('W+D' in goals[0,30][0],'wrong approach')
        if not timed:
            require('W+A' in goals[2,30][0] and '回看' in goals[2,47][1],'bearing or repeat')
            print('triangles',sum(int(g[1]) for g in geometry),'clearance cm',min(float(g[2]) for g in geometry))
    return takes,log


def compare(base):
    old,_=check(base,'before',False,False)
    new,_=check(base,'after',True,False)
    for a,b in zip(old,new):
        require(np.array_equal(a,b),'input, floor or contact changed')
    def frame(side,i):
        with Image.open(base/side/'Saved/Nizong'/f'Nizong_{i:04d}.png') as im:
            require(im.size==(1280,800),'wrong resolution')
            return np.asarray(im.convert('RGB'),dtype=np.int16)
    for index in (0,42,99,180):
        # Omit the HUD and the status strip. This is a visibility check.
        diff=np.max(np.abs(frame('after',index)-frame('before',index)),axis=2)
        delta=np.count_nonzero(diff[175:730]>8)
        print(index,'changed scene pixels',delta)
        require(delta>(15000 if index==99 else 500),'missing shelf')
    print('PASS gameplay view, close-up, E and return via the first riser')


def keys(base,count=300):
    canal=(base/'canal.qa').read_text(errors='replace')
    walk=(base/'keys.qa').read_text(errors='replace')
    for log in (canal,walk):
        require('LogExit: Exiting.' in log and not re.search('JC_FAIL|: Error:|Fatal error:|Ensure condition failed',log),
                'incomplete key run')
    require('JC_YINGUI_END frames=270' in canal and 'JC_YINGUI_USE step=9 floor=0 enter=1 leave=0' in canal
            and 'JC_YINGUI_USE step=49 floor=1 enter=0 leave=1' in canal,'side gate')
    advice={int(i):(goal,prompt) for i,goal,prompt in re.findall(
        r'JC_TINGGEN_CANAL step=(\d+) goal=\[(.*?)\] prompt=\[(.*?)\]',canal)}
    require('兽首' in advice[24][0] and '返回桥下侧洞' in advice[44][1],'B1')
    require('上白阶 15.9 m' in advice[74][0] and '过桥入殿' in advice[177][0],'gate to deck')
    require('水宫侧洞 11.1 m' in advice[249][0] and advice[249][0].endswith('按 W')
            and '侧洞进入镇水前殿' in advice[314][1],'deck to gate')
    require(f'JC_NIZONG_END frames={count} exposed=1 wet=0.00 high=0 page=1' in walk
            and walk.count('JC_RUBBING id=3 count=1 new=1')==1,'rubbing')
    steps=re.findall(r'JC_TINGGEN_RUN shot=2 step=(\d+) active=4 known=1 goal=\[上白阶 [^\]]+按 W\]',walk)
    require(list(map(int,steps))==list(range(47,128)),'missing stair cue')
    print('PASS E entry, E exit, up to bridge, down to side door, rubbing and continuous climb cue')


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('base',type=Path)
    mode=cli.add_mutually_exclusive_group()
    mode.add_argument('--timing',action='store_true')
    mode.add_argument('--keys',action='store_true')
    args=cli.parse_args()
    if args.keys:
        keys(args.base)
    elif args.timing:
        timings(args.base,check)
    else:
        compare(args.base)

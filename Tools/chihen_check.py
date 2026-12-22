"""Exercise the exposed pier film, both ways through the underpass and the return stair."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image
from check_playtest import require
from nizong_check import route, timings
from tinggen_check import keys as gate
from zhuji_check import inspect, turn


def passage(log,current,back=False):
    require('-JinCiChihenStudy' in log and ('-JinCiOldChihen' in log)!=current,'pool variant')
    steps='JC_JIEYI bed=' in log
    if steps:
        require(current and '-JinCiOldJieyi' not in log and log.count('JC_JIEYI bed=M_JieyiBed')==1, 'stair film')
    mat='M_JieyiBed' if steps else 'M_ChihenBed' if current else 'M_NizongBed'
    require(log.count(f'JC_ZEMAI bed={mat} top=-700.0 walkable=1 bound=1')==1 and
            log.count('JC_CHIHEN bed=M_ChihenBed')==int(current and not steps),'bed binding')
    inspect(log,True)
    coords=re.findall(r'JC_NIZONG_RUN shot=0 step=(\d+) xyz=([-.\d]+),([-.\d]+),([-.\d]+)',log)
    cues={int(i):v for i,v in re.findall(r'JC_TINGGEN_RUN shot=0 step=(\d+) active=4 known=0 goal=\[(.*?)\]',log)}
    key='S' if back else 'W'
    sign=-1 if back else 1
    require(len(coords)==90 and sorted(cues)==list(range(30,120)),'underpass route missing')
    prior=0.
    for i,x,y,z in coords:
        progress=sign*float(y)
        require(abs(float(x)-2060.)<.05 and abs(float(z)+608.)<.6 and progress>=prior,'blocked underpass')
        if progress>=410.:
            expected='绕至白阶前  ·  按 '+key
        elif current:
            expected='穿过柱间  ·  按 '+key
        else:
            expected='过桥入殿    /    桥心可选支路'
        require(cues[int(i)]==expected,f'wrong cue at {i}: {cues[int(i)]}')
        prior=progress
    require(prior>(1150 if back else 430),'early stop')
    print(mat,key,prior)


def check(base,name,current,timed=False):
    paths,log=route(base,name,True,timed)
    passage(log,current)
    if not timed:
        turn(log,True)
    tides=re.findall(r'JC_TINGGEN_TIDE z=([-.\d]+) hidden=(\d+)',log)
    require(tides==[('125.00','4'),('-830.00','0')]*len(paths),'hidden vegetation or tide')
    return paths,log


def views(base):
    old,_=check(base,'before',False)
    new,_=check(base,'after',True)
    for a,b in zip(old,new):
        require(np.array_equal(a,b),'walk, speed or footprint changed')

    def frame(run,i):
        with Image.open(base/run/'Saved/Nizong'/f'Nizong_{i:04d}.png') as im:
            require(im.size==(1280,800),'study resolution')
            return np.asarray(im.convert('RGB'),dtype=np.int16)

    for i in (0,20,68,98,135,173,204,295):
        a,b=frame('before',i),frame('after',i)
        mask=np.abs(a-b).max(axis=2)>12
        print(i,'changed',mask.sum(),'scene',mask[130:685].sum(),'cue',mask[45:98,900:].sum())
        if i in (0,20):
            require(mask[130:685].sum()>800 and mask[45:98,900:].sum()>150,'play view or hint')
        if i in (98,135,173):
            require(mask[300:].sum()>2500 and mask[:100].sum()<200,'missing film or changed sky')
        if i==295:
            require(mask.sum()<100,'residual film leaked to deck')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path)
    p.add_argument('mode',choices=['keys','views','timing'])
    args=p.parse_args()
    if args.mode=='timing':
        timings(args.base,check)
    elif args.mode=='keys':
        gate(args.base,360)
        log=(args.base/'keys.qa').read_text(errors='replace')
        passage(log,True,True)
        turn(log,True)
    else:
        views(args.base)

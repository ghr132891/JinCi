"""Check offering-hall friezes, two oblique approaches and a missed ring."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import (inspect_guihuan, inspect_xianbian, inspect_dengsha, inspect_mendao,
                            inspect_mencai, inspect_xianfang, require)
from chiwen_check import view
from guihuan_check import replay, timing


def hall(name,log):
    active = name not in ('before','Base01','Base04') and not name.endswith('base')
    require('-JinCiXianfangStudy' in log, 'wrong study')
    inspect_guihuan(name,log)
    inspect_xianbian(name,log)
    inspect_mendao(name,log)
    inspect_mencai(name,log)
    inspect_dengsha(name,log)
    inspect_xianfang(name,log,active=active)


def edge(base,shots):
    control = None
    for name in ('before','after'):
        log = (base/(name+'.log')).read_text(errors='replace')
        hall(name,log)
        require('-JinCiXianfangEdge' in log and ('-nullrhi' in log)!=shots and
                'JC_XIANFANG_END frames=270 entered=1 clue=0' in log and 'LogExit: Exiting.' in log and
                not re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|'
                              r'JC_SAVE |JC_LOAD |JC_LIANGQUAN_START ',log),'wrong state or failed transfer')
        rows = re.findall(r'JC_XIANFANG_EDGE i=(\d+) x=([-.\d]+) y=([-.\d]+) z=([-.\d]+) '
                          r'walk=(\d) ready=(\d) goal=\[(.*?)\]',log)
        require(len(rows)==270, 'incomplete ring walk')
        pose = np.array([row[:-1] for row in rows],float)
        i,x,y,z,walk,ready = pose.T
        goals = [row[-1] for row in rows]
        inside = (i<251) & (np.sqrt((x+7000.)**2+y*y+(z-3690.)**2)<265.)
        first = np.flatnonzero(np.diff(ready,prepend=0)>0)
        require(np.array_equal(i,np.arange(270)) and np.array_equal(walk,i<251) and
                np.array_equal(inside,ready) and first.tolist()==[47,137,199] and
                np.allclose(x[[0,90,180]],[-7840,-7840,-6670],rtol=0,atol=.1) and
                np.allclose(y[[0,90,180]],[-321,321,0],rtol=0,atol=.1) and
                np.all(abs(x[251:]+4200.)<.1) and np.all(abs(y[251:])<.1) and 500<z[-1]<506,
                'unexpected collision, interaction or landing')
        early = sum('按 E' in g and not r for g,r in zip(goals,ready))
        if name=='before':
            require(early==83, 'missed original early interaction')
            control=pose
        else:
            require(np.allclose(control,pose,rtol=0,atol=.1) and early==0 and
                    all(('按 E 入献殿' in g)==bool(r) for g,r in zip(goals,ready)), 'incorrect E prompt')
            for start,end,key in zip((0,90,180),first,('W','W','S')):
                require(all('按 '+key+' ' in g for g in goals[start:end]),'wrong movement key')
        print(name,'ready',first.tolist(),'early E',early,'landing',x[-1],y[-1],z[-1])
    if shots:
        for site in (0,1,2):
            for step in (8,20,32,40,56,80):
                n=90*site+step
                count=compare(base,('before','after'),f'Edge_{n:03d}',hint=step==8)
                if site!=2:
                    require(count>2500, f'{n} missing painted frieze')


def compare(base,runs,stem,*,hint=False):
    a,b = [view(base/run/'Saved/Guihuan'/(stem+'.png')) for run in runs]
    diff = abs(a-b).mean(axis=2)
    hud = int((diff[54:96,910:1248]>16).sum())
    top = int((diff[:350,:890]>16).sum())
    bottom = int((diff[450:670]>16).sum())
    require(min(a.std(),b.std())>12 and bottom<500, f'{stem} unrelated screen change')
    if hint:
        require(hud>250, f'{stem} missing guidance')
    print(runs[-1],stem,'upper',top,'lower',bottom,'goal',hud)
    return top


def views(base):
    for side in ('north','south'):
        names = (side+'base',side)
        paths=[]
        for name in names:
            pose,log = replay(base,name)
            hall(name,log)
            paths.append(pose[:,1:])
        require(np.allclose(*paths,atol=.1,rtol=0),'changed approach')
        for n in sorted((32,100,*range(136,213,4),250,325,*range(340,461,10),435,472)):
            count=compare(base,names,f'Walk_{n:04d}')
            if n in (340,360,380,400,420,435):
                require(count>1500, f'{side} {n} missing fascia on the final approach')
            if n==472:
                require(count<500, 'changed interior')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','edge','views','timing'))
    args=parser.parse_args()
    if args.mode in ('keys','edge'):
        edge(args.base,args.mode=='edge')
        if args.mode=='keys':
            for name in ('northside','southside'):
                _, log = replay(args.base,name)
                hall(name,log)
    elif args.mode=='views':
        views(args.base)
    else:
        for name in ('Base01','New02','New03','Base04'):
            hall(name,(args.base/(name+'.log')).read_text(errors='replace'))
        timing(args.base)
    print('PASS',args.mode)

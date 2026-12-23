"""Gate planting, lane recovery, ring handoff and matched south/north returns."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import (inspect_guihuan, inspect_dengsha, inspect_mencai, inspect_mendao,
                            inspect_xianfang, inspect_shicong, require)
from chiwen_check import view
from guihuan_check import replay, timing


def inspect(name,log):
    active=name not in ('before','Base01','Base04') and not name.endswith('base')
    require('-JinCiShicongStudy' in log and '-JinCiXianfangStudy' in log, 'wrong approach study')
    inspect_guihuan(name,log)
    inspect_mendao(name,log)
    inspect_mencai(name,log)
    inspect_dengsha(name,log)
    inspect_xianfang(name,log)
    extra=inspect_shicong(name,log,active=active)
    require(log.count(f'JC_GARDEN_ZONE zone=walk batches=40 triangles={2292234+extra} ready=1')==1,
            'changed planting budget')


def lane(base,shots):
    for name in ('before','after'):
        log=(base/(name+'.log')).read_text(errors='replace')
        inspect(name,log)
        require('-JinCiShicongLane' in log and 'JC_SHICONG_END frames=600 walk=1 clue=0' in log and
                'LogExit: Exiting.' in log and ('-nullrhi' in log)!=shots and not re.search(
                    r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|'
                    r'JC_SAVE |JC_LOAD |JC_LIANGQUAN_START ',log),'interrupted lane or changed clue')
        rows=re.findall(r'JC_SHICONG_RUN site=(\d) i=(\d+) x=([-.\d]+) y=([-.\d]+) '
                        r'z=([-.\d]+) goal=\[(.*?)\]',log)
        require(len(rows)==600,'missing approach frames')
        for site,key in enumerate('DAAD'):
            part=rows[site*150:(site+1)*150]
            s,i,x,y,z=np.array([r[:-1] for r in part],float).T
            goals=[r[-1] for r in part]
            offset=(x+9200.)*(1 if site%2 else -1)
            along=y*(1 if site<2 else -1)
            require(np.array_equal(i,np.arange(150)) and np.all(s==site) and
                    np.all(abs(offset[:6]-480.)<.1) and np.all(abs(along[:29]-1880.)<.2) and
                    np.all(np.diff(along[40:124])< -19.) and abs(along[-1]-26.55)<.25 and
                    np.ptp(z)<1. and '前往金环' in goals[140] and all('按 E' not in g for g in goals),
                    'blocked lane or incorrect handoff')
            if name=='after':
                require(all('绕开石丛' in g and f'按 {key} ' in g for g in goals[:18]) and
                        all('先回中轴' in g and '按 W ' in g for g in goals[18:116]) and
                        np.all(np.diff(offset[7:18])<0.) and np.all(abs(offset[25:]-286.55)<.2),
                        'wrong strafe, drift or axis prompt')
            else:
                require('先回中轴' in goals[4] and np.ptp(offset)<.1,'wrong control')
            print(name,site,goals[4],'offset',round(offset[25],2),goals[140])
            if shots:
                for step in (4,25,46,75,109,140):
                    frame=view(base/name/'Saved/Guihuan'/f'Lane_{site}_{step:03d}.png')
                    require(frame.std()>12, 'empty lane capture')
    if shots:
        for site in range(4):
            a,b=[view(base/name/'Saved/Guihuan'/f'Lane_{site}_004.png') for name in ('before','after')]
            delta=abs(a-b).mean(axis=2)
            require((delta[54:95,910:1248]>16).sum()>250, 'no new recovery prompt')


def views(base):
    for side in ('north','south'):
        names=(side+'base',side)
        paths=[]
        for name in names:
            data,log=replay(base,name)
            inspect(name,log)
            paths.append(data[:,1:])
        require(np.allclose(*paths,atol=.1,rtol=0),'route or camera changed')
        for i in sorted((32,100,*range(136,213,4),250,325,*range(340,461,10),435,472)):
            a,b=[view(base/n/'Saved/Guihuan'/f'Walk_{i:04d}.png') for n in names]
            require(min(a.std(),b.std())>12, 'empty render')
            diff=abs(a-b).mean(axis=2)>16
            print(side,i,'left',int(diff[:,:445].sum()),'centre',int(diff[:,445:735].sum()),
                  'right',int(diff[:,735:].sum()))
            if i in (152,176,184,196):
                require(min(diff[:,:445].sum(),diff[:,735:].sum())>1700 and
                        diff[340:660,440:575].sum()<300, 'missing planting or obstructed player')
            if i in (400,435,472):
                require(diff.sum()<500,'unrelated change near the hall')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','lane','views','timing'))
    args=parser.parse_args()
    if args.mode in ('keys','lane'):
        lane(args.base,args.mode=='lane')
        if args.mode=='keys':
            for name in ('northside','southside'):
                _,log=replay(args.base,name)
                inspect(name,log)
    elif args.mode=='views':
        views(args.base)
    else:
        for name in ('Base01','New02','New03','Base04'):
            inspect(name,(args.base/(name+'.log')).read_text(errors='replace'))
        timing(args.base)
    print('PASS',args.mode)

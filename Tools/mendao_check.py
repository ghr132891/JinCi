"""South exit, from both edges and from the optional spring lesson."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import inspect_guihuan, inspect_mendao, inspect_xinggen, require
from chiwen_check import view
from tongxiu_check import pools
from guihuan_check import replay


def lane(base, shots):
    for name in ('before','after'):
        active = name=='after'
        log = (base/f'{name}.log').read_text(errors='replace')
        require('LogExit: Exiting.' in log and 'JC_MENDAO_END frames=370 clue=1' in log and
                '-JinCiMendaoLane' in log and '-JinCiMendaoStudy' in log and
                ('-nullrhi' in log)!=shots and not re.search(
                    r'JC_FAIL|: Error:|Fatal error|Ensure condition failed|Failed to compile Material|'
                    r'JC_SAVE |JC_LOAD |JC_LIANGQUAN_START |JC_LIUZHAN_STEP ',log), 'state changed')
        inspect_guihuan(name,log)
        inspect_mendao(name,log,active=active)
        inspect_xinggen(name,log,active=True)
        rows = re.findall(r'JC_MENDAO_RUN site=(\d) i=(\d+) x=([-.\d]+) y=([-.\d]+) z=([-.\d]+) '
                          r'goal=\[([^\]]*)\]',log)
        require(len(rows)==370, 'missing frames')
        for side in (0,1):
            run = rows[side*185:(side+1)*185]
            s,i,x,y,z = np.array([row[:-1] for row in run],float).T
            goals = [row[-1] for row in run]
            lateral = (x+9200.)*(1 if side else -1)
            require(np.all(s==side) and np.array_equal(i,np.arange(185)) and
                    np.all(abs(z-3692.15)<.5) and np.all(abs(y[:29]+4450.)<.1) and
                    np.all(abs(lateral[:6]-321.)<.1) and np.all(np.diff(y[40:166])>19.) and
                    abs(y[175]+1756.55)<.2 and '金环' in goals[175], 'lane blocked or missed axis')
            if active:
                key = 'D' if side else 'A'
                require(all(g=='回到院门石道  ·  按 '+key for g in goals[:16]) and
                        all(g=='穿院门回石道  ·  按 W' for g in goals[16:157]) and
                        np.all(np.diff(lateral[7:16])<0) and np.all(abs(lateral[25:]-167.55)<.2),
                        'wrong key or failed alignment')
            else:
                require('穿过院门，返回中央石道' in goals[4] and np.ptp(x)<.1, 'wrong baseline')
            print(name,side,goals[4],goals[25],x[175],y[175])
            if shots:
                for step in (4,25,80,119,144,175):
                    image = view(base/name/'Saved/Chixi'/f'Lane_{side}_{step:03d}.png')
                    require(image.std()>12,'empty exit view')
    if shots:
        for side in (0,1):
            a,b = [view(base/name/'Saved/Chixi'/f'Lane_{side}_004.png') for name in ('before','after')]
            hud = abs(a[54:96,910:1248]-b[54:96,910:1248]).mean(axis=2)
            require((hud>16).sum()>250, 'missing lateral cue')


def walk(base):
    for i in (96,150,215,259,280,302,319,332,346,362,380,405,425,430,435,440,445,450,476,507,590):
        a,b = [view(base/n/'Saved/Chixi'/f'Walk_{i:04d}.png') for n in ('before','after')]
        require(min(a.std(),b.std())>12, 'empty walk view')
        diff = abs(a[128:675]-b[128:675]).mean(axis=2)
        count = int((diff>12).sum())
        require(diff.mean()<.7 and count<6000, f'courtyard visibility changed at {i}')
        print(i,'mean',round(diff.mean(),3),'over 12 pixels',count)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','lane','pools','timing','transfer'))
    args = parser.parse_args()
    if args.mode=='transfer':
        for name in ('south','north','southside','northside'):
            _,log = replay(args.base,name)
            require('-JinCiMendaoStudy' in log and '-nullrhi' in log, 'wrong E route')
            inspect_mendao(name,log)
    elif args.mode in ('keys','lane'):
        lane(args.base,args.mode=='lane')
    else:
        pools(args.base,args.mode=='timing',mendao=True)
        if args.mode=='pools':
            walk(args.base)
    print('PASS',args.mode)

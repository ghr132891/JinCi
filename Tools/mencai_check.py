"""Compare the painted beams and the exit cue through both lantern gates."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import inspect_mencai, inspect_mendao, require
from chiwen_check import view
from guihuan_check import replay
from tongxiu_check import pools


def transfer(base, shots):
    names = ('northbase','north','southbase','south') if shots else (
        'northbase','north','south','northside','southside')
    controls = {}
    for name in names:
        data, log = replay(base,name)
        active = not name.endswith('base')
        require('-JinCiMencaiStudy' in log and ('-nullrhi' in log)!=shots, 'wrong gate replay')
        inspect_mendao(name,log)
        inspect_mencai(name,log,active=active)
        goals = re.findall(r'JC_GUIHUAN_RUN .*? goal=\[(.*?)\] hint=',log)
        if name=='northbase':
            require([i for i,g in enumerate(goals[:441]) if '按 E' in g]==list(range(145,197)),
                    'missing early E control')
        else:
            require(all(g=='穿院门回石道  ·  按 W' for g in goals[:197]), 'wrong lane key')
        if not active:
            controls[name[:-4]]=data[:,1:]
        elif name in controls:
            require(np.allclose(controls[name],data[:,1:],atol=.1,rtol=0), 'gate path changed')
    if shots:
        for side in ('north','south'):
            compare(base,side)


def compare(base,side):
    counts = {}
    for i in (32,100,*range(136,213,4),250,325,435,472):
        a,b = [view(base/run/'Saved/Guihuan'/f'Walk_{i:04d}.png') for run in (side+'base',side)]
        require(min(a.std(),b.std())>12, 'empty gate view')
        delta = abs(a-b).mean(axis=2)
        # Leave out the goal strip on the upper right.
        counts[i] = int((delta[:300,:890]>16).sum())
        lower = int((delta[300:]>16).sum())
        require(lower<2500, f'{side} {i} unexpected ground or character change')
        if i==160:
            hud = int((delta[54:96,910:1248]>16).sum())
            require((hud>250 if side=='north' else hud<100), f'{side} exit prompt')
        print(side,i,'top',counts[i],'lower',lower)
    require(min(counts[i] for i in range(136,173,4))>5000, 'painted fascia missing')
    require(max(counts[i] for i in (325,435,472))<500, 'unexpected hall change')


def pond_views(base):
    for i in (38,96,150,215,259,280,302,319,332,346,362,380,405,425,430,435,440,445,450,476,507,590):
        a,b = [view(base/run/'Saved/Chixi'/f'Walk_{i:04d}.png') for run in ('before','after')]
        delta = abs(a-b).mean(axis=2)
        upper = int((delta[:300]>16).sum())
        lower = int((delta[300:]>16).sum())
        require(min(a.std(),b.std())>12 and lower<2500, f'pond route changed at {i}')
        if i==590:
            require(upper>5000, 'missing beams at the end of the pond route')
        print('pond',i,'top',upper,'lower',lower)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','views','pools','timing'))
    args = parser.parse_args()
    if args.mode in ('keys','views'):
        transfer(args.base,args.mode=='views')
    else:
        pools(args.base,args.mode=='timing',mencai=True)
        if args.mode=='pools':
            pond_views(args.base)
    print('PASS',args.mode)

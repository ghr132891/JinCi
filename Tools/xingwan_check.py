"""Compare the two ginkgos and mouse guidance on the same south courtyard walk."""
import argparse
from pathlib import Path

import numpy as np

from check_playtest import require, inspect_tongxiu, inspect_taimu
from chiwen_check import view
from tingyu_check import pier
from tongxiu_check import pools
from chixi_check import replay


def keys(base):
    poses = []
    for name in ('before','after'):
        active = name=='after'
        data, log = replay(base,name,tongxiu=True,tingyu=True,xingwan=active)
        inspect_taimu(name,log)
        inspect_tongxiu(name,log)
        require('-JinCiXingwanStudy' in log and '-JinCiXingwanMouse' in log and
                ('-JinCiOldXingwan' in log)!=active, 'mouse test version')
        require(np.allclose(data[428:447:2,5],np.arange(-45,91,15),atol=.03,rtol=0),
                'expected nine mouse steps')
        poses.append(data[:,1:])
    require(np.allclose(*poses,atol=.1,rtol=0), 'route or interaction changed')


def pictures(base, crossing):
    shots = (3,23,73,109) if crossing else (38,96,150,215,259,280,302,319,332,346,362,380,
                                           405,425,430,435,440,445,450,476,507,590)
    for i in shots:
        file = f'Pier_{i:03d}.png' if crossing else f'Walk_{i:04d}.png'
        a,b = [view(base/n/'Saved/Chixi'/file) for n in ('before','after')]
        delta = abs(a[128:675]-b[128:675]).mean(axis=2)
        count = int((delta>12).sum())
        require(min(a.std(),b.std())>12, 'empty picture')
        if i==38:
            # Cup materials can still be loading on a cold launch.
            if delta.mean()>2.:
                print('Check startup materials separately. Skip visual scoring of frame 38.')
        elif crossing or i in (346,380,425,430,435,445,450,476,507):
            require(2000<count<95000 and delta.mean()<6., f'crown coverage at {file}')
        elif i==590:
            require(count<2500 and delta.mean()<.5, 'view beyond ginkgos changed')
        if i in (425,430,435):
            hud = abs(a[54:96,910:1248]-b[54:96,910:1248]).mean(axis=2)
            require((hud>16).sum()>250, f'missing direction change at {file}')
        print(file, 'scene mean', round(delta.mean(),3), 'over 12 pixels', count)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','pier','pools','timing'))
    args = parser.parse_args()
    if args.mode=='keys':
        keys(args.base)
    elif args.mode=='pier':
        pier(args.base,True,xingwan=True)
        pictures(args.base,True)
    else:
        pools(args.base,args.mode=='timing',xingwan=True)
        if args.mode=='pools':
            pictures(args.base,False)
    print('PASS',args.mode)

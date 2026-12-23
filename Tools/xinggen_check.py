"""Ginkgo flare, pawn clearance and shoulder view on the south court route."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import inspect_xinggen, inspect_xingwan, inspect_tingyu, require
from chiwen_check import view
from tongxiu_check import pools


def approach(base, name, shots):
    log = (base/f'{name}.log').read_text(errors='replace')
    active = name=='after'
    require('LogExit: Exiting.' in log and 'JC_GINKGO_END frames=300 clue=1' in log and
            ('-nullrhi' in log)!=shots and '-JinCiGinkgoRun' in log and '-JinCiXinggenStudy' in log and
            ('-JinCiOldXinggen' in log)!=active and not re.search(
                r'JC_FAIL|: Error:|Fatal error|Ensure condition failed|Failed to compile Material|'
                r'JC_SAVE |JC_LOAD |JC_LIANGQUAN_START |JC_LIUZHAN_STEP ',log), 'wrong study or state')
    inspect_tingyu(name,log,active=True)
    inspect_xingwan(name,log,active=True)
    delta = inspect_xinggen(name,log,active=active)
    require(log.count(f'JC_GARDEN_ZONE zone=walk batches=40 triangles={2288974+delta} ready=1')==1,
            'walk geometry')
    sweeps = re.findall(r'JC_GINKGO_SWEEP site=(\d) hits=(\d+) camera=(\d+)',log)
    require(sweeps==[(str(s),'4' if active else '0','0') for s in range(2)], 'collision channels')
    rows = re.findall(r'JC_GINKGO_RUN site=(\d) i=(\d+) x=([-.\d]+) y=([-.\d]+) z=([-.\d]+)',log)
    require(len(rows)==300,'incomplete passes')
    route = np.array(rows,float).reshape((2,150,5))
    for k,run in enumerate(route):
        site,i,x,y,z = run.T
        radius = np.hypot(x[:120],y[:120])
        require(np.isfinite(run).all() and np.all(site==k) and np.array_equal(i,np.arange(150)) and
                np.all(abs(z-92.15)<.5) and abs(y[27]+472.)<.5 and abs(y[49]+190.08)<.5 and
                np.max(abs(x[:55]))<.1 and np.all(np.diff(y[39:56])>19.) and
                abs(y[142]-249.)<.5 and abs(x[142])<.1, 'spawn, approach, or shoulder reset')
        if active:
            require(55.<radius.min()<68. and np.all(y[56:65]<-50.) and
                    np.all(np.diff(x[70:74])<-12.) and np.all(np.diff(x[74:79])<-19.) and x[86]<-170. and
                    np.all(np.diff(y[86:105])>19.) and 460.<y[115]<500., 'blocked detour or penetration')
        else:
            require(radius.min()<11. and y[60]>20. and y[115]>600., 'missing baseline penetration')
        print(name,k,'minimum radius',round(radius.min(),2),'end',x[115],y[115])
    return route


def compare(base, file):
    a,b = [view(base/n/'Saved/Chixi'/file) for n in ('before','after')]
    require(min(a.std(),b.std())>12, 'empty '+file)
    delta = abs(a[128:675]-b[128:675]).mean(axis=2)
    count = int((delta>12).sum())
    print(file, 'scene mean', round(delta.mean(),3), 'over 12 pixels', count)
    return count


def roots(base, shots):
    a,b = [approach(base,n,shots) for n in ('before','after')]
    require(np.allclose(a[:,:56],b[:,:56],rtol=0,atol=.1) and
            np.allclose(a[:,121:],b[:,121:],rtol=0,atol=.1), 'unmatched approach or shoulder')
    if shots:
        for site in range(2):
            for step in (27,39,49,60,75,95,142):
                file = f'Root_{site}_{step:03d}.png'
                if 55<step<120:
                    # Contact deliberately separates the paths. Inspect each on its own.
                    for name in ('before','after'):
                        require(view(base/name/'Saved/Chixi'/file).std()>12,'missing detour view')
                else:
                    count = compare(base,file)
                    if step==142:
                        require(1000<count<70000, 'shoulder occlusion '+file)
                    else:
                        require(100<count<18000,'root silhouette '+file)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','roots','pools','timing'))
    args = parser.parse_args()
    if args.mode in ('keys','roots'):
        roots(args.base,args.mode=='roots')
    else:
        pools(args.base,args.mode=='timing',xinggen=True)
        if args.mode=='pools':
            for i in (96,150,215,259,280,302,319,332,346,362,380,405,425,430,435,440,445,450,476,507,590):
                count = compare(args.base,f'Walk_{i:04d}.png')
                require(count<5000, f'unexpected change on main path at {i}')
                if i in (450,476):
                    require(count>50, f'missing roots near gate at {i}')
    print('PASS',args.mode)

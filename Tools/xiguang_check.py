"""West landing, bridge entry and the same winch route on direct court starts."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import inspect_baijie,inspect_west_grass,require
from jiaopu_check import BEND,bend,check_sky,fern,passes,route as corner,socket,west

APRON=[f'Apron_{i:03d}' for i in (228,243,257,273,299,309,332,365,390)]


def edition(log,old):
    require('-JinCiXiguangStudy' in log and ('-JinCiOldXiguang' in log)==old
            and '-JinCiJiaopuStudy' in log and '-JinCiOldJiaopu' not in log,'landing variant')
    inspect_baijie('landing',log,jiaopu=True,xiguang=not old)
    inspect_west_grass(log,old)


def surface(log,old):
    edition(log,old)
    fern.surface(log,False)


def sky(log,old):
    surface(log,False)
    check_sky(log,old)
    require('-JinCiOldChuguang' not in log and '-JinCiBakeGateSky' not in log,'startup override')


def profile(log,old):
    edition(log,old)
    fern.profile(log,False)
    require('JC_XIGUANG step=' not in log,'profile ran beyond west shore')


def route(log,old,*,landing_only=False):
    north=bend(log,False) if landing_only else corner(log,False)
    rows=re.findall(r'JC_XIGUANG step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) yaw=([-\d.]+) '
                    r'floor=(\d) warn=(\d) wet=([\d.]+) phase=(\d) goal=\[(.*?)\]',log)
    require([int(r[0]) for r in rows]==list(range(210,395)),'missing steps')
    data=np.asarray([r[:-1] for r in rows],float)
    _,x,y,z,yaw,floor,warn,wet,phase=data.T
    require(np.isfinite(data).all() and (phase==3).all() and
            not warn.any() and not wet.any(),'landing phase')
    require(floor.all() and (np.hypot(np.diff(x),np.diff(y))<20.1).all() and
            (yaw[:93]==-90).all() and (yaw[93:]==0).all(),'movement or camera')
    for i,px,py,pz in ((210,-3207,1353,242),(243,-3207,931,242),(273,-3207,331,212),
                       (299,-3207,0,212),(332,-2865,0,92),(394,-2013,0,92)):
        j=i-210
        require(abs(x[j]-px)<1 and abs(y[j]-py)<1 and abs(z[j]-pz)<1,'step position '+str(i))
    for j,row in enumerate(rows):
        i=j+210
        if y[j]>370:
            expected='过桥入殿    /    桥心可选支路' if old or y[j]>1300 else '沿石道到西阶  ·  按 W'
        elif not old and y[j]>100:
            expected='对准桥面  ·  按 W 回中'
        elif y[j]>125:
            expected='先对准桥面  ·  按 W 横移'
        else:
            key='W' if i>=303 else 'W+D' if y[j]>105.63 else 'D'
            expected=f'过桥入殿  ·  按 {key} 走向桥心'
        require(row[-1]==expected,f'landing {i}: {row[-1]}')
    print('landing',*(rows[k-210][-1] for k in (243,273,284,299,309)),x[-1],y[-1],z[-1])
    return np.concatenate((north,data[:,:7]))


def keys(base):
    socket.keys(base,check_wall=surface,check_bank=route,old_socket=False)


def views(base):
    keys(base)
    for name,mask in west.pairs(base,extra=socket.EXTRA+BEND+APRON):
        path=int(mask[160:710,50:1120].sum())
        cue=int(mask[55:120,890:1255].sum())
        print(name,int(mask.sum()),path,cue)
        if name in ('Apron_228','Apron_243','Apron_257'):
            require(cue>320,'missing approach '+name)
        if name in ('Apron_243','Apron_257'):
            require(path>1500,'missing joint '+name)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','views','timing','profile','sky'))
    args=parser.parse_args()
    if args.mode in ('timing','sky'):
        west.timing(args.base,settled=True,check_surface=sky if args.mode=='sky' else surface)
        passes(args.base)
        west.high_water(args.base)
        west.waits(args.base)
    elif args.mode=='profile':
        west.measure(args.base,check_wall=profile,check_route=lambda log,old:fern.bank(log,False))
    else:
        {'keys':keys,'views':views}[args.mode](args.base)
    print('PASS',args.mode)

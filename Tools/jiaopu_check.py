"""Paired north-west paving and the exposed return from the northern lip."""
import argparse
from pathlib import Path
import re

import numpy as np

from chengfang_check import sky as check_sky
from yuyin_check import read_capture_file
import xijue_check as fern
from xijue_check import socket,west
from check_playtest import inspect_baijie,require


def edition(log,old):
    require('-JinCiJiaopuStudy' in log and ('-JinCiOldJiaopu' in log)==old,'paving variant')
    inspect_baijie('corner',log,jiaopu=not old,xiguang=False)


def surface(log,old):
    edition(log,old)
    fern.surface(log,False)


def sky(log,old):
    # Keep both the courtyard entry path and the paving constant.
    surface(log,False)
    check_sky(log,old)
    require('-JinCiOldChuguang' not in log and '-JinCiBakeGateSky' not in log,'startup override')


def passes(base):
    for name in ('Base01','New02','New03','Base04'):
        path,=(base/name/'Saved/Profiling/CSV').glob('Profile*.csv')
        fields,rows=read_capture_file(path,530)
        cols=('FrameTime','GPUTime','RDGCount/Passes','RDGCount/Textures',
              'Exclusive/RenderThread/RDG_Execute','Exclusive/GameThread/EventWait')
        indices=[fields.index(c) for c in cols]
        frames=np.asarray([[float(row[j]) for j in indices] for row in rows])
        require(np.isfinite(frames).all(),'non-finite capture')
        for phase,a,b in (('wait',21,261),('drain',271,385),('return',385,521)):
            run=frames[a:b]
            long=run[:,0]>80.
            large=run[:,2]>1000.
            print('graph',name,phase,'peak',a+int(run[:,0].argmax()),'passes',int(run[:,2].max()),
                  'over80',int(long.sum()),'large',int(large.sum()),'both',int((long&large).sum()))
            for i in np.flatnonzero(long|large):
                print('outlier',name,phase,a+i,*run[i])


def profile(log,old):
    edition(log,old)
    fern.profile(log,False)


BEND=[f'Bend_{i:03d}' for i in (12,36,53,84,111,141,173,204)]


def bend(log,old):
    rows=re.findall(r'JC_JIAOPU_BEND step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) yaw=([-\d.]+) '
                    r'floor=(\d) warn=(\d) wet=([\d.]+) phase=(\d) goal=\[(.*?)\]',log)
    require([int(r[0]) for r in rows]==list(range(210)),'missing bend frames')
    data=np.asarray([r[:-1] for r in rows],float)
    _,x,y,z,yaw,floor,warn,wet,phase=data.T
    require(np.isfinite(data).all() and (phase==3).all() and floor[8:].all() and
            not warn.any() and not wet.any() and (abs(z[8:]-242)<1).all(),'dry corner footing')
    require((np.hypot(np.diff(x),np.diff(y))<20.1).all() and
            (abs(yaw[:41])==180).all() and (yaw[41:]==-90).all(),'corner motion')
    for i,px,py in ((12,-2800,3020),(36,-3013,3020),(53,-3013,3020),(84,-3013,2807),
                    (111,-3207,2807),(204,-3207,1353)):
        require(abs(x[i]-px)<1 and abs(y[i]-py)<1,'corner position '+str(i))
    goals=[row[-1] for row in rows]
    for i,goal in enumerate(goals):
        key=None
        if x[i]>=-3080:
            if y[i]<=2900:
                key='A'
            elif not old:
                # Facing west on approach, then south along the rim.
                if i<41:
                    key='A' if -x[i]-2900<(y[i]-2900)*np.tan(np.pi/8) else 'W+A'
                else:
                    key='S+A' if y[i]-2900>(-x[i]-2900)*np.tan(np.pi/8) else 'A'
        expect=f'按 {key} 回石道，再过桥入殿' if key else '过桥入殿    /    桥心可选支路'
        require(goal==expect,f'corner cue {i}: {goal}')
    print('bend',*(goals[i] for i in (12,36,53,84,111)),x[-1],y[-1])
    return data[:,:7]


def route(log,old):
    result=fern.bank(log,False)
    goals=re.findall(r'JC_JIAOPU_GOAL step=(\d+) goal=\[(.*?)\]',log)
    require([int(i) for i,_ in goals]==list(range(330,450)),'missing north goals')
    path=west.north(log,False)[240:360]
    for row,(step,goal) in zip(path,goals):
        i=int(step)
        require(row[0]==i,'north goal and motion out of sync')
        if i<345:continue
        key='A' if i<384 else 'W+A'
        expected='过桥入殿    /    桥心可选支路' if old or row[2]>3080 else f'按 {key} 回石道，再过桥入殿'
        require(goal==expected,f'north goal {i} {goal}')
    print('north lip',goals[51],goals[60],goals[78])
    return np.concatenate((result,bend(log,old)))


def keys(base):
    socket.keys(base,check_wall=surface,check_bank=route,old_socket=False)


def views(base):
    keys(base)
    for name,mask in west.pairs(base,extra=socket.EXTRA+BEND):
        pavement=int(mask[160:710,50:1120].sum())
        cue=int(mask[55:120,890:1255].sum())
        print(name,int(mask.sum()),pavement,cue)
        if name in ('Bend_036','Bend_053'):
            require(cue>350,'missing bend cue '+name)
        if name in ('Bend_141','Bend_173'):
            require(pavement>1500,'west courses missing '+name)
        if name=='Joint_024':
            require(pavement>4000,'missing corner courses')
        if name in ('Rush_150','Rush_390'):
            require(pavement>800,'paving missing in play '+name)
        if name in ('Rush_381','Rush_390'):
            require(cue>350,'missing dry edge cue '+name)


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

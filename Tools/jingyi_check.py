"""Paired B2 attack, tracking, escape, quiet-step and drain tests on the detail map."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image
from check_playtest import require
from yuyin_check import read_capture

EVENT=re.compile(r'\[\s*(\d+)\]LogTemp: Display: JC_JINGYI_RUN shot=(\d+) step=(\d+) '
                 r'x=([-.\d]+) y=([-.\d]+) life=(\d+) quiet=(\d) wet=(\d) danger=(-?\d+) '
                 r'warn=([.\d]+) aim=([-.\d]+),([-.\d]+) wave=([-.\d]+),([.\d]+) '
                 r'flow=([.\d]+) eye=([-.\d]+),([-.\d]+),([-.\d]+)')


def route(base,name,timed=False):
    log=(base/f'{name}.log').read_text(errors='replace')
    new=name.startswith('New') or name in ('after','keys')
    material='M_JingyiWater' if new else 'M_XinglanWater'
    require(f'JC_YINQU water={material} collision=0' in log and
            ('-JinCiOldJingyi' in log)!=new and '-JinCiJingyiStudy' in log,'edition')
    require('LogExit: Exiting.' in log and not re.search(
        'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|JC_SAVE |JC_LOAD ',log),name)
    require(('-JinCiJingyiTiming' in log)==(timed or name=='keys'),'mode')
    if not timed:
        require('JC_JINGYI_END frames=540' in log and log.count('JC_MOTION 1 aim=-1')==1,'dodge')
    data=np.array(EVENT.findall(log),float)
    require(data.size and np.isfinite(data).all(),'event data')
    runs=[]
    for k in range(2 if timed else 6):
        stop=111 if timed and k==1 else 120
        rows=data[(data[:,1]==k)&(data[:,2]<stop)]
        runs.append(rows)
        _,_,step,x,y,life,quiet,wet,who,warn,ax,ay,age,radius,flow,*_=rows.T
        require(np.array_equal(step,np.arange(30,stop)) and y[0]-y[-1]>435,'W movement')
        if k==3:
            require(quiet[:70].all() and wet.all() and not warn.any() and not radius.any()
                    and max(who)<0 and min(life)==100,'quiet detour')
            continue
        require(np.array_equal(step[warn>0],np.arange(52,85)),'wrong warning period')
        pulse=(step>=52)&(step<(79 if k==4 else 112))
        require(np.array_equal(radius,pulse*170) and
                np.allclose(age,(step-85)*pulse/30.,atol=.0006),'wave clock')
        require(np.all(who[step==52]==(2 if k==1 else 3)) and max(who[warn==0])<0,'danger')
        require(np.all(life==np.where((step<85)|(k==5),100,85)),'impact result')
        if k in (2,5):
            locked=step>=76
            require(np.ptp(ax[locked])<.02 and np.ptp(ay[locked])<.02 and
                    max(ax)-ax[step==52].item()>190,'reacquisition or final lock')
            require((who[step==84].item()<0)==(k==5),'escape from locked target')
        if k==4:
            require(flow[-1]==1 and not wet[step>=79].any() and who[step==80].item()==3,
                    'drain cancelled pending attack or kept water')
    if not timed:
        require(np.allclose(runs[2][:49,2:],runs[5][:49,2:],atol=.05,rtol=0),
                'sidestep differed before Shift')
    print(name,'life at end',*[int(x[-1,5]) for x in runs])
    return runs,log


def timing(base):
    anchor=None
    for name in ('Base01','New02','New03','Base04'):
        runs,log=route(base,name,True)
        require('Tracing Screenshot' not in log,'capturing while profiling')
        cols,rows=read_capture(log,user_dir=base/name,expected_frames=236)
        poses=[]
        stats=[]
        for run in runs:
            sample=[rows[int(i)] for i in run[22:79,0]]
            poses.extend([[float(r[cols.index('View/Pos'+axis)]) for axis in 'XYZ'] for r in sample])
            gpu=[float(r[cols.index('GPUTime')]) for r in sample]
            require(np.isfinite(gpu).all() and min(gpu)>0,'GPU capture')
            stats.extend((np.median(gpu),sorted(gpu)[54]))
        if anchor is None:
            anchor=poses
        require(np.allclose(anchor,poses,atol=.25,rtol=0),'camera mismatch')
        print(name,'GPU median / p95 ms, east / west',*(round(float(x),3) for x in stats))


def views(base):
    old,_=route(base,'before')
    new,_=route(base,'after')
    for a,b in zip(old,new):
        require(np.allclose(a[:,1:],b[:,1:],atol=.05,rtol=0),'route or camera mismatch')
    for side in ('before','after'):
        root=base/side/'Saved/Jingyi'
        require(sorted(p.name for p in root.glob('Jingyi_*.png'))==
                [f'Jingyi_{i:04d}.png' for i in range(540)],'missing images')

    def frame(side,i):
        with Image.open(base/side/'Saved/Jingyi'/f'Jingyi_{i:04d}.png') as im:
            require(im.size==(1280,800),'resolution')
            return np.array(im.convert('RGB'),np.int16)

    # Before an attack, compare amber glints below the west lantern.
    # Sample the opposite half of the ring separately so glints alone
    # cannot satisfy the attack and recovery checks.
    def amber(side,i):
        r,g,b=frame(side,i)[300:510,735:909].transpose(2,0,1)
        return np.count_nonzero((r-b>22)&(r>65))
    light=[amber('after',i)-amber('before',i) for i in (93,100,108)]
    print('west lantern, additional amber pixels',*light)
    require(min(light)>500,'missing water lantern reflection')
    def west(i):
        diff=abs(frame('after',i)-frame('before',i))[270:660,235:640]
        return np.count_nonzero(diff.max(axis=2)>9)
    force=[west(i) for i in (108,133,153,174)]
    print('isolated water, idle / convergence / release / settled',*force)
    require(max(force[0],force[3])<200 and min(force[1:3])>900,'unrelated or missing wave')
    for k in range(6):
        changes=[]
        for step in (9,18,33,43,53,63,71,84):
            i=90*k+step
            old_frame,new_frame=[frame(side,i) for side in ('before','after')]
            diff=abs(new_frame-old_frame).max(axis=2)
            changes.append(int(np.count_nonzero(diff[165:655,80:1200]>9)))
        print('shot',k,'water region changes',*changes)
        if k in (0,1,2,5):
            require(np.median(changes[2:7])>(3000 if k==1 else 400),'no visible response')
        if k==4:
            require(changes[2]>450 and changes[-1]<200,'drain did not clear the flood')
    print('PASS both shade targets, full damage, reacquisition, Shift escape, Ctrl detour, drain')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','views','timing'))
    args=parser.parse_args()
    if args.mode=='keys':
        route(args.base,'keys')
    else:
        (views if args.mode=='views' else timing)(args.base)

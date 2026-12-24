"""South cypress ground cover and immediate collision on a return strafe."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import require
from chengfang_check import sky as check_sky
from yuyin_check import read_capture_file
from bailuo_check import BAY, COVE, EAST, LOAM, PLANK, REED, FOOT, ROOT, framing as exit_view, surface as beds
from nanjian_check import pairs
from shenqing_check import keys as approach
from suimo_check import timing


MOSS=[f'Moss_{n:03d}' for n in (30,66,87,106,112,125,202,221)]


def surface(log,old):
    beds(log,False)
    require('-JinCiQinggenStudy' in log and ('-JinCiOldQinggen' in log)==old,'wrong ground cover')


def sky(log,old):
    # On this route only the prefiltered sky switches. Keep the new beds.
    surface(log,False)
    check_sky(log,old)


def high_water(base):
    for name in ('Base01','New02','New03','Base04'):
        files=list((base/name/'Saved/Profiling/CSV').glob('Profile*.csv'))
        require(len(files)==1,'capture count')
        columns,rows=read_capture_file(files[0],530)
        ids=[columns.index(k) for k in ('FrameTime','RDGCount/Passes','RDGCount/Textures',
             'RenderTargetPool/PeakUsedMB','Exclusive/RenderThread/RDG_Execute','GPUTime')]
        data=np.asarray([[float(row[i]) for i in ids] for row in rows[21:261]])
        require(data.shape==(240,6) and np.isfinite(data).all(),'waiting data')
        peak=int(data[:,0].argmax())
        print('wait-rdg',name,peak+21,*data[peak].round(3),
              'max passes',int(data[:,1].max()),'median',int(np.median(data[:,1])))


def framing(log,old):
    prior=exit_view(log,False)
    rows=re.findall(r'JC_QINGGEN_RUN step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) yaw=([-\d.]+) '
                    r'floor=(\d) wet=([\d.]+) pitch=([-\d.]+) arm=([\d.]+) body=([-\d.]+) '
                    r'side=([-\d.]+) height=([-\d.]+)',log)
    require([int(r[0]) for r in rows]==list(range(240)),'strafe samples')
    state=np.asarray(rows,float)
    step,x,y,z,yaw,floor,wet,pitch,arm,body,side,height=state.T
    require(np.isfinite(state).all(),'non-finite viewpoint')
    for a,px,sign in ((72,1633,1),(168,-1863,-1)):
        i,j,k,t=a+15,a+34,a+40,a+66
        run=slice(i,t+1)
        require(floor[run].all() and not wet[run].any() and (y[run]==y[i]).all() and
                (abs(z[run]-242.)<1).all() and x[i]==x[t]==px and 250<(x[i]-x[k])*sign<255,
                'lost ground or reverse movement')
        require((yaw[run]==90*sign).all() and yaw[a+71]==0 and pitch[i]==pitch[t]==-18 and
                pitch[k]==-43 and 89<arm[k]<98 and arm[j-1]>400 and 130<arm[j]<140 and
                arm[t]>400,'late collision, turn or release')
        drop=-np.diff(pitch[i:k+1])
        require(drop.min()>=-.01 and (drop.max()>17 if old else 8.9<drop.max()<=9.01),
                'entry pitch')
        require((body[run]>0).all() and np.max(abs(height[run]/body[run]))<.30 and
                np.max(abs(side[run]/body[run]))<.26,'torso outside frame')
        require(np.diff(arm[k:t+1]).max()<=48.01 and np.diff(pitch[k:t+1]).max()<=5.51,
                'release changed')
        print('moss',px,'pitch step',round(drop.max(),2),'boom',arm[j-1],arm[j],arm[k],arm[t],
              'torso',round(np.max(abs(height[run]/body[run])),3))
    return np.concatenate((prior,state[:,[0,1,2,3,4,5,8]]))


def profile(base,*,verify=surface,route=framing,frames=6500,wall=False):
    reference=None
    for name in ('Base01','New02','New03','Base04'):
        old=name.startswith('Base')
        text=(base/(name+'.log')).read_text(errors='replace')
        require('JC_GUITING_END steps=2340' in text and 'LogExit: Exiting.' in text and
                'Tracing Screenshot' not in text and f'-csvCaptureFrames={frames}' in text and
                not any((base/name).rglob('*.png')),'interrupted profile or screenshot overhead')
        verify(text,old)
        run=route(text,old)
        if reference is None:
            reference=run
        else:
            require(np.allclose(reference,run,rtol=0,atol=.05),'profile route drift')
        files=list((base/name/'Saved/Profiling/CSV').glob('Profile*.csv'))
        require(len(files)==1,'profile count')
        columns,rows=read_capture_file(files[0],frames)
        ids=[columns.index(k) for k in ('FrameTime','GPUTime','RenderThreadTime')]
        # Align with the logged game frames. Skip the first ten frames after
        # each camera cut and stop before teleporting to the next view.
        tick=re.search(r'\[\s*(\d+)\]LogTemp: Display: JC_BAILUO_RUN step=0 ',text)
        start=6000+int(tick[1])
        require(6200<=start<=6205,'unexpected south route offset')
        windows=[('east',10,36),('stone',46,72),('water',82,168),('walk',178,240)]
        if wall:
            # The wall route begins 480 ticks after the first cypress view.
            windows.extend([('fern',490,516),('row',526,552)])
        for label,a,b in windows:
            data=np.asarray([[float(row[i]) for i in ids] for row in rows[start+a:start+b]])
            require(data.shape==(b-a,3) and np.isfinite(data).all() and data.min()>0,'bad timing')
            print('profile',name,label,len(data),*np.percentile(data,[50,95],axis=0).round(3).ravel(),
                  round(data[:,0].max(),3))
        del rows


def keys(base):
    approach(base,check_wall=surface,extra=framing)


def views(base):
    keys(base)
    for name,mask in pairs(base,extra=EAST+PLANK+COVE+BAY+REED+LOAM+FOOT+ROOT+MOSS):
        bed=int(mask[310:775,:].sum())
        print(name,int(mask.sum()),bed)
        if name in ('Root_030','Root_066','Moss_030'):
            require(bed>8000,'missing cypress edges')
        if name in ('Moss_106','Moss_202'):
            require(mask.sum()>180000,'missing entry pitch')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','views','timing','sky','profile'))
    args=parser.parse_args()
    if args.mode=='profile':
        profile(args.base)
    elif args.mode in ('timing','sky'):
        timing(args.base,settled=True,check_surface=sky if args.mode=='sky' else surface)
        high_water(args.base)
    else:
        (keys if args.mode=='keys' else views)(args.base)
    print('PASS',args.mode)

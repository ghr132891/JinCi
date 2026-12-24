"""Check east planting, square-corner braking, and four uncaptured performance runs."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import require
from genzuo_check import (BAY,COVE,EAST,FOOT,LAGOON,LOAM,MOSS,PLANK,REED,RETURN,
                          ROOT,SILL,WALL,WINCH,high_water,surface as bank,waits,walk)
from nanjian_check import pairs
from shenqing_check import keys as approach
from suimo_check import timing
from yuyin_check import read_capture_file


ELBOW=[f'Elbow_{start+i:03d}' for start in (0,120) for i in (15,38,48,62,103)]


def surface(log,old):
    bank(log,False)
    require('-JinCiTairangStudy' in log and ('-JinCiOldTairang' in log)==old,'edition')


def corner(log,old):
    rows=re.findall(r'JC_TAIRANG_RUN step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) yaw=([-\d.]+) '
                    r'vx=([-\d.]+) vy=([-\d.]+) floor=(\d) warn=(\d) wet=([\d.]+) phase=(\d) hint=\[(.*?)\]',log)
    require([int(r[0]) for r in rows]==list(range(240)),'corner samples')
    state=np.asarray([r[:-1] for r in rows],float)
    step,x,y,z,yaw,vx,vy,floor,warn,wet,phase=state.T
    require(np.isfinite(state).all() and not wet.any() and np.array_equal(phase,step>=120),'water state')
    for start,angle,first,side in ((0,225,'前方深水  ·  按 S ','左侧深水  ·  按 D '),
                                   (120,90,'右前方深水  ·  按 S+A ','右侧深水  ·  按 A ')):
        run=slice(start+15,start+115)
        a,b,c,e=start+38,start+48,start+62,start+103
        require(floor[run].all() and (abs(z[run]-242)<1).all() and (x[run]>3000).all(),'corner support')
        require(vx[a]<-400 and vy[a]>400 and abs(x[b]-3080)<1 and abs(y[b]+3080-start)<1 and
                yaw[c]%360==angle and x[e]>3400 and not warn[e] and not rows[e][-1],'retreat')
        for i,key in ((a,first),(b,first),(c,side)):
            expected='前方深水  ·  入水后 3 秒内离开' if old else key+'远离水边  ·  入水限 3 秒'
            require(warn[i] and rows[i][-1]==expected,f'corner {i} {rows[i][-1]}')
        require('按 ' not in rows[start+74][-1],'stale key while leaving')
        print('corner',b,rows[b][-1],rows[c][-1],x[e],y[e])
    return state


def keys(base):
    def route(log,old):
        return np.concatenate((walk(log,False),corner(log,old)[:,:7]))
    approach(base,check_wall=surface,extra=route)


def views(base):
    keys(base)
    extra=EAST+PLANK+COVE+BAY+REED+LOAM+FOOT+ROOT+MOSS+WALL+LAGOON+WINCH+RETURN+SILL+ELBOW
    for name,mask in pairs(base,extra=extra):
        cue=mask[600:652,340:940].sum()
        print(name,int(mask.sum()),cue)
        if name=='Sill_024':
            require(mask[240:600,600:].sum()>15000,'flat cypress unchanged')
        if name=='Sill_122':
            require(mask[535:685,50:300].sum()>6000,'ground fan unchanged')
        if name in ELBOW[1:4]+ELBOW[6:9]:
            require(cue>1000,'corner hint not visible')


def profile(base,*,check_surface=None):
    reference=None
    for name in ('Base01','New02','New03','Base04'):
        log=(base/(name+'.log')).read_text(errors='replace')
        baseline=name.startswith('Base')
        # Studies after Tairang keep the same garden tile and SE warnings on both runs.
        if check_surface is not None:
            check_surface(log,baseline)
        old=baseline and check_surface is None
        require('-JinCiTairangProfile' in log and 'Tracing Screenshot' not in log and
                'JC_GUITING_END steps=2340' in log and 'LogExit: Exiting.' in log,'profile termination')
        require(re.findall(r'JC_GENZUO mesh=SM_(\w+)_8 slots=5 collision=0 cast=0',log)==
                ['Genzuo' if old else 'Tairang'],'profile tile')
        require(('-JinCiOldTairang' in log)==old,'profile edition')
        path=corner(log,old)
        files=list((base/name/'Saved/Profiling/CSV').glob('Profile*.csv'))
        require(len(files)==1,'east CSV')
        fields,rows=read_capture_file(files[0],540)
        cols=['FrameTime','GPUTime','RenderThreadTime','View/PosX','View/PosY','View/PosZ']
        ix=[fields.index(k) for k in cols]
        data=np.array([[float(r[i]) for i in ix] for r in rows])
        require(np.isfinite(data).all() and data[16:535,:2].min()>0,'invalid timing')
        eyes=data[16:535,3:]
        if reference is None:
            reference=path,eyes
        require(np.allclose(reference[0],path,atol=.06,rtol=0) and
                np.allclose(reference[1],eyes,atol=.25,rtol=0),'profile movement drift')
        for key,start,end in [('near',16,29),('court',35,59),('bank',76,177),
                              ('open',196,297),('bend',316,417),('turn',436,537)]:
            t,g,r=data[start:end,:3].T
            values=[np.median(t),np.percentile(t,95),t.max(),np.percentile(g,95),np.percentile(r,95)]
            print('east',name,key,len(t),*np.round(values,3),int((t>50).sum()))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','views','timing','profile'))
    args=parser.parse_args()
    if args.mode=='timing':
        timing(args.base,settled=True,check_surface=surface)
        high_water(args.base)
        waits(args.base)
    else:
        {'keys':keys,'views':views,'profile':profile}[args.mode](args.base)
    print('PASS',args.mode)

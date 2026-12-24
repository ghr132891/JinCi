"""West wind socket, cast leaves, side entry, missed press and both landings."""
import argparse
from pathlib import Path
import re

import numpy as np

import xiyi_check as weir
from xiyi_check import west
from check_playtest import inspect_fengsui, require
from yuyin_check import read_capture_file

SOCKET=[f'Socket_{i:03d}' for i in [24,54]+[60+k*210+j for k in (0,1)
        for j in (9,19,30,45,64,92,130,188)]]


def edition(log,old):
    require('-JinCiFengzuoStudy' in log and ('-JinCiOldFengzuo' in log)==old and
            ('JC_FENGZUO stones=' in log)!=old,'socket variant')
    inspect_fengsui('socket',log,socket=not old)


def surface(log,old):
    edition(log,old)
    weir.surface(log,False)


def route(log,old):
    rows=re.findall(r'JC_FENGZUO_RUN step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) yaw=([-\d.]+) '
                    r'wet=([\d.]+) floor=(\d) lift=(\d) gust=(\d) quiet=(\d) goal=\[(.*?)\] hint=\[(.*?)\]',log)
    require([int(r[0]) for r in rows]==list(range(60,480)),'socket route samples')
    data=np.asarray([r[:-2] for r in rows],float)
    require(np.isfinite(data).all(),'socket route finite')
    for k,key in enumerate(('D','A')):
        part=slice(k*210,k*210+210)
        step,x,y,z,yaw,wet,floor,lift,gust,quiet=data[part].T
        goals=[r[-2] for r in rows[part]]
        hints=[r[-1] for r in rows[part]]
        require(abs(x[9]+3610)<.1 and abs(y[9]-(-840 if k else -980))<.1 and
                (abs(y[9:68]-y[9])<.1).all() and (abs(z[9:68]-242)<1).all() and
                floor[9:68].all() and not wet.any() and yaw[9]==0 and
                (yaw[16:68]==(90 if k else -90)).all() and
                (quiet[23:54]==k).all() and not quiet[64],'side walk')
        require(not gust[:69].any() and not lift[:30].any() and
                not any(hints[9:15]) and lift[57:69].all() and
                all(h=='E    乘风上廊' for h in hints[57:69]) and
                goals[64]=='乘风登上南廊' and gust[92] and not gust[188] and
                floor[188] and z[188]>940 and y[188]<-2900,'early E, nearby or landing')
        dist=np.hypot(x[9:69]+3210,y[9:69]+910)
        require(np.array_equal(dist<240,lift[9:69]>0),'changed interaction radius')
        if old:
            require(not any('靠近风盘' in g for g in goals),'baseline side prompt')
        else:
            for i in range(9,31):
                direction='W' if i<15 else key
                require(goals[i]==f'按 {direction} 靠近风盘，停步后乘风','side cue '+str(step[i]))
        print('side',k,goals[19],int(np.argmax(lift)),hints[64],z[188])
    return data[:,[0,1,2,3,4,7,8]]


def keys(base,*,check_wall=surface,check_bank=None,old_socket=None):
    def full(log,old):
        return np.concatenate((west.walk(log,False),west.corner(log,False)[:,:7],west.retreat(log,False),
                               west.legs(log,False),west.diagonal(log,False),west.north(log,False),
                               check_bank(log,old) if check_bank else weir.route(log,False),
                               weir.lift(log,False),route(log,old if old_socket is None else old_socket)))
    west.approach(base,check_wall=check_wall,extra=full)


EXTRA=(west.EAST+west.PLANK+west.COVE+west.BAY+west.REED+west.LOAM+west.FOOT+west.ROOT+
           west.MOSS+west.WALL+west.LAGOON+west.WINCH+west.RETURN+west.SILL+west.ELBOW+
           west.QUOIN+west.FLARE+west.RIM+west.RUSH+west.JOINT+weir.WEIR+SOCKET)


def views(base):
    keys(base)
    for name,mask in west.pairs(base,extra=EXTRA):
        floor=int(mask[185:715,180:1100].sum())
        cue=int(mask[55:120,890:1255].sum())
        print(name,int(mask.sum()),floor,cue)
        if name in SOCKET[:2]:
            require(floor>900,'missing socket detail at '+name)
        if name in ('Socket_079','Socket_289'):
            require(cue>350,'side direction at '+name)
        if name in ('Weir_224','Weir_539'):
            require(floor>350,'socket missing from walk at '+name)


def measure(base):
    reference=None
    for name in ('Base01','New02','New03','Base04'):
        old=name.startswith('Base')
        log=(base/(name+'.log')).read_text(errors='replace')
        edition(log,old)
        require('-JinCiFengzuoProfile' in log and 'Tracing Screenshot' not in log and
                'JC_GUITING_END steps=2340' in log and 'LogExit: Exiting.' in log,'profile completion')
        path=route(log,old)
        files=list((base/name/'Saved/Profiling/CSV').glob('Profile*.csv'))
        require(len(files)==1,'west CSV')
        fields,rows=read_capture_file(files[0],480)
        ix=[fields.index(k) for k in ('FrameTime','GPUTime','RenderThreadTime','View/PosX','View/PosY','View/PosZ')]
        data=np.asarray([[float(r[i]) for i in ix] for r in rows])
        require(np.isfinite(data).all() and data[16:477,:2].min()>0,'invalid west timing')
        eyes=data[16:477,3:]
        if reference is None:
            reference=path,eyes
        require(np.allclose(reference[0],path,atol=.06,rtol=0) and
                np.allclose(reference[1],eyes,atol=.25,rtol=0),'west profile drift')
        for key,start,end in [('stone',14,29),('leaves',44,59),('side',69,128),('slow',279,338),
                              ('flight',129,249),('return',339,459)]:
            t,g,r=data[start:end,:3].T
            values=[np.median(t),np.percentile(t,95),t.max(),np.percentile(g,95),np.percentile(r,95)]
            print('terrace',name,key,len(t),*np.round(values,3),int((t>50).sum()))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','views','timing','profile'))
    args=parser.parse_args()
    if args.mode=='timing':
        west.timing(args.base,settled=True,check_surface=surface)
        west.high_water(args.base)
        west.waits(args.base)
    else:
        {'keys':keys,'views':views,'profile':measure}[args.mode](args.base)
    print('PASS',args.mode)

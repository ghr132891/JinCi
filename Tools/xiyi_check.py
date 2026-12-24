"""West water pair and the two dry approaches from the corners to the wind lift."""
import argparse
from pathlib import Path
import re

import numpy as np

import xidun_check as west
from check_playtest import require
from donggen_check import planting
from yuyin_check import read_capture_file

WEIR=[f'Weir_{i:03d}' for i in (15,48,84,139,168,212,224,252,295,364,415,448,484,539,562,605,674)]


def edition(log,old):
    west.edition(log,False)
    require('-JinCiXiyiStudy' in log and ('-JinCiOldXiyi' in log)==old,'west water variant')
    require(re.findall(r'JC_XIYI pair=(\d+)',log)==([] if old else ['1']),'incomplete Xiyi pair')


def surface(log,old):
    edition(log,old)
    west.surface(log,False)


def route(log,old):
    track=west.route(log,False)
    rows=re.findall(r'JC_XIYI_GOAL step=(\d+) goal=\[(.*?)\]',log)
    require([int(r[0]) for r in rows]==list(range(120,720)),'west goal samples')
    cues=dict((int(i),s) for i,s in rows)
    for step in (196,210):
        key='A' if step==196 else 'S+A'
        expected='从左侧青色风场上廊' if old else f'先按 {key} 退回西岸，再去风眼'
        require(cues[step]==expected,'west return '+str(step))
    require(all('北钟楼' in cues[i] for i in (346,360)) and
            all('过桥入殿' in cues[i] for i in (496,510,646,660)),'quest priority')
    print('objective',cues[196],cues[210])
    return track


def lift(log,old):
    rows=re.findall(r'JC_XIYI_RUN step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) wet=([\d.]+) '
                    r'floor=(\d) lift=(\d) gust=(\d) goal=\[(.*?)\] hint=\[(.*?)\]',log)
    require([int(r[0]) for r in rows]==list(range(800)),'wind samples')
    data=np.asarray([r[:-2] for r in rows],float)
    require(np.isfinite(data).all(),'wind path')
    for offset,stop,sign in [(0,240,1),(400,150,-1)]:
        part=slice(offset,offset+400)
        step,x,y,z,wet,floor,near,gust=data[part].T
        goals=[r[-2] for r in rows[part]]
        hints=[r[-1] for r in rows[part]]
        require(abs(x[15]+3505.95)<.1 and abs(y[15]-2756.55*sign)<.1 and
                (abs(x[48:stop+17]+3332.50)<.1).all() and floor[15:stop+17].all() and
                not wet.any() and abs(y[stop+12]+910)<45,'dry walk')
        require(near[stop+12] and '乘风上廊' in hints[stop+12] and '乘风登上南廊' in goals[stop+12] and
                not gust[:stop+18].any() and gust[stop+55] and not gust[stop+124] and
                floor[stop+124] and z[stop+124]>940 and y[stop+124]<-2900,'wind landing')
        alerts=[i for i,g in enumerate(goals) if '风眼将近' in g]
        require((not alerts) if old else (len(alerts)>7 and all(not near[i] for i in alerts)
                and max(alerts)<stop and stop-16 in alerts),'wind approach')
        print('wind',sign,len(alerts),y[stop+12],z[stop+124],goals[stop+124])
    return data[:,[0,1,2,3,5,6,7]]


def keys(base):
    def full(log,old):
        return np.concatenate((west.walk(log,False),west.corner(log,False)[:,:7],west.retreat(log,False),
                               west.legs(log,False),west.diagonal(log,False),west.north(log,False),
                               route(log,old),lift(log,old)))
    west.approach(base,check_wall=surface,extra=full)


def views(base):
    keys(base)
    extra=(west.EAST+west.PLANK+west.COVE+west.BAY+west.REED+west.LOAM+west.FOOT+west.ROOT+
           west.MOSS+west.WALL+west.LAGOON+west.WINCH+west.RETURN+west.SILL+west.ELBOW+
           west.QUOIN+west.FLARE+west.RIM+west.RUSH+west.JOINT+WEIR)
    for name,mask in west.pairs(base,extra=extra):
        water=int(mask[300:590,310:920].sum())
        cue=int(mask[55:120,890:1255].sum())
        print(name,int(mask.sum()),water,cue)
        if name in ('Joint_210','Joint_360'):
            require(water>800,'west water missing at '+name)
        if name in ('Joint_196','Joint_210','Weir_224','Weir_539'):
            require(cue>350,'west goal missing at '+name)


def measure(base):
    reference=None
    for name in ('Base01','New02','New03','Base04'):
        old=name.startswith('Base')
        log=(base/(name+'.log')).read_text(errors='replace')
        edition(log,old)
        planting(log,False)
        require('-JinCiXidunProfile' in log and 'Tracing Screenshot' not in log and
                'JC_GUITING_END steps=2340' in log and 'LogExit: Exiting.' in log,'profile completion')
        path=route(log,old)
        files=list((base/name/'Saved/Profiling/CSV').glob('Profile*.csv'))
        require(len(files)==1,'west CSV')
        fields,rows=read_capture_file(files[0],720)
        ix=[fields.index(k) for k in ('FrameTime','GPUTime','RenderThreadTime','View/PosX','View/PosY','View/PosZ')]
        data=np.asarray([[float(r[i]) for i in ix] for r in rows])
        require(np.isfinite(data).all() and data[16:717,:2].min()>0,'invalid west timing')
        eyes=data[16:717,3:]
        if reference is None:
            reference=path,eyes
        require(np.allclose(reference[0],path,atol=.06,rtol=0) and
                np.allclose(reference[1],eyes,atol=.25,rtol=0),'west profile drift')
        for key,start,end in [('nw',14,29),('sw',44,59),('nwlow',74,89),('swlow',104,119),
                              ('north',135,267),('south',285,417),('northlow',435,567),('southlow',585,717)]:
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

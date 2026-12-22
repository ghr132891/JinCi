"""Guilian surface, return-point and independent keyboard journal review."""
import argparse
from pathlib import Path
import re
import numpy as np
from PIL import Image

from check_playtest import require


def read(base,name,new):
    log=(base/f'{name}.log').read_text(errors='replace')
    require('LogExit: Exiting.' in log and not re.search(
        r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material',log),name)
    require(('-JinCiOldGuilian' in log)!=new,'wrong edition')
    for check in ('JC_GUILIAN_RELIEF triangles=13552 slot=1 bound=1 collision=0',
                  'JC_GUILIAN_SUPPORT hull=128 registered=1'):
        require(log.count(check)==int(new),check)
    require('JC_ZHIJIN seals=3 triangles=2728 collision=0' in log,'direction markers missing')
    return log


def archive(base):
    write=read(base,'Write',True)
    load=read(base,'Resume',True)
    tokens=[re.findall(r'-JinCiArchive=([0-9a-fA-F-]{36})',log) for log in (write,load)]
    require(tokens[0] and tokens[0]==tokens[1] and len(set(tokens[0]))==1,'journal isolation')
    require('JC_GUILIAN_RECORD compatible=4,5 invalid=8' in write,'record compatibility')
    require('JC_GUILIAN_BOOK step=2 resume=0 rest=0' in write and
            'JC_GUILIAN_WRITE lower=0 manual=1 auto=2' in write and
            'JC_GUILIAN_RESUME manual=1 auto=2 retry=1' in load,'checkpoint progression')
    require('JC_SAVE ' not in load,'recovering a manual journal wrote the automatic one')
    ids=re.findall(r'JC_LOAD (\d+) floor=0',load)
    require(len(ids)==3 and ids[0]==ids[-1] and ids[0]!=ids[1],'auto/manual/auto selection')
    print('PASS lower bed rejected, E/F8/F9/R returned to the lotus, no writes on resume')


def views(base):
    paths=[]
    for name in ('before','after'):
        new=name=='after'
        log=read(base,name,new)
        require('JC_GUILIAN_END frames=270 rest=1' in log and log.count('JC_GUILIAN_REST ')==1,
                'checkpoint must be acquired exactly once')
        events=re.findall(r'JC_GUILIAN_FRAME i=(\d+) x=([-.\d]+) y=([-.\d]+) z=([-.\d]+) rest=(\d) light=([-.\d]+) shown=(\d)',log)
        require([int(row[0]) for row in events]==list(range(270)),'incomplete route')
        data=np.asarray(events,float)
        require(np.all(np.isfinite(data)) and np.all(data[:,6]==int(new)),name)
        hit=np.flatnonzero(data[:,4])[0]
        require(44<=hit<=54 and np.all(data[hit:,4]==1),'activation before stop or lost on departure')
        require(np.max(data[:74,2])>175 and np.max(np.abs(data[77:90,1:3]))<1.,'R return')
        require(np.max(abs(data[80:90,3]-(107.65 if new else 92.15)))<1.,'support height')
        require(np.max(abs(np.diff(data[:74,3])))<6.,'abrupt rise on walk')
        if new:
            require(np.all(data[:hit,5]==0) and np.all(np.diff(data[:,5])>=0)
                    and np.all(data[hit+16:,5]==1),'inlay confirmation')
        else:
            require(np.all(data[:,5]==-1),'legacy material')
        paths.append(data)
        folder=base/name/'Saved/Guilian'
        require(sorted(p.name for p in folder.glob('Guilian_*.png'))==
                [f'Guilian_{i:04d}.png' for i in range(270)],'missing screenshots')
        print(name,'rest frame',hit,'centre Z',data[89,3])
    require(np.allclose(paths[0][:,1:3],paths[1][:,1:3],atol=2.,rtol=0),'changed horizontal path')
    def frame(name,i):
        with Image.open(base/name/'Saved/Guilian'/f'Guilian_{i:04d}.png') as im:
            require(im.size==(1280,800),'unexpected capture size')
            return np.array(im.convert('RGB'),dtype=np.int16)
    for start in (0,90,180):
        counts=[]
        for i in range(start,start+90,9):
            change=abs(frame('after',i)-frame('before',i)).max(axis=2)>10
            counts.append(np.count_nonzero(change))
        require(np.median(counts)>3500,'missing material change')
        print(('Player','Orbit','Overview')[start//90],'median changed pixels',np.median(counts))
    print('PASS continuous run, bronze, lotus activation and return')


def timing(base,*,keep_lotus=False,point='fork'):
    from yuyin_check import read_capture
    cameras={}
    print('Run, camera Z (cm), frame median / P95 / GPU median (ms)')
    for name in ('Base01','New02','New03','Base04'):
        active=name.startswith('New')
        log=read(base,name,keep_lotus or active)
        require(f'JC_BENCH point={point} open=1 input=0 save=0' in log and
                '-benchmark' not in log and 'Tracing Screenshot' not in log,'not real time')
        cols,rows=read_capture(log,user_dir=base/name)
        idx=[cols.index(k) for k in ('FrameTime','GPUTime','View/PosX','View/PosY','View/PosZ')]
        data=np.array([[float(row[i]) for i in idx] for row in rows[60:]])
        require(np.isfinite(data).all() and np.min(data[:,:2])>0,'timing')
        anchor=cameras.setdefault(active,data[-1,2:])
        require(np.allclose(data[:,2:],anchor,atol=1,rtol=0),'camera drift within edition')
        print(name,*(round(float(v),2) for v in (anchor[2],np.median(data[:,0]),
              np.sort(data[:,0])[151],np.median(data[:,1]))))
    require(np.allclose(cameras[True][:2],cameras[False][:2],atol=1,rtol=0) and
            abs(cameras[True][2]-cameras[False][2])<(1. if keep_lotus else 17.),'unexpected camera divergence')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=['views','archive','timing'])
    args=parser.parse_args()
    {'views':views,'archive':archive,'timing':timing}[args.mode](args.base)

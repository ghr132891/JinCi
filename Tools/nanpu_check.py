"""South-bank vegetation, return-eye landing and lotus alignment in UE."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image
from check_playtest import require
from guiting_check import RUN,timings
from linying_check import check
from luochao_check import sample

SHOTS={1:(32,52,73,105,139,147),3:(228,246,257,300,348),4:(96,105,117),5:(96,105,117)}
BANK=[f'Bank_{shot}_{step:03d}' for shot,steps in SHOTS.items() for step in steps]
FLIGHT=[f'Landing_{step:04d}' for step in range(41,51)]


def plants(log,old):
    require(('-JinCiOldNanpu' in log)==old and '-JinCiNanpuStudy' in log,'edition')
    sectors=re.findall(r'JC_LINYING patch=(\d+) far=(\d+) anchors=(\d+) invalid=(\d+) collision=(\d+)',log)
    require(len(sectors)==5 and all(s[-2:]==('0','0') for s in sectors),'geometry or collision')
    near,far,anchors=map(int,sectors[0][:3])
    expected=[] if old else [('0','10',str(near)),('1','10',str(far))]
    require(re.findall(r'JC_NANPU far=(\d+) heads=(\d+) tris=(\d+)',log)==expected,'cattails')
    require((near,far)==((33796,23620) if old else (43340,29804)),'bank triangle budget')
    print('shore',near,far,'roots and tips',anchors)


def keys(base):
    routes=[]
    for side in ('before','after'):
        paths,log=check(base/side,'keys',piers=True)
        old=side=='before'
        plants(log,old)
        rows={(int(r[1]),int(r[2])):r for r in RUN.findall(log)}
        for shot,turn,yaw in ((4,'鼠标左转',-72.),(5,'鼠标右转',-108.)):
            expected='莲心 13.6 m  ·  '+('对准桥心' if old else turn)
            for step in (96,101,105,117):
                r=rows[shot,step]
                angled=101<=step<=105
                require(r[-2]==(expected if angled else '莲心 13.6 m  ·  按 W') and r[-1]=='',
                        f'lotus cue {shot} {step} {r[-2]}')
                require(abs(float(r[5])-(yaw if angled else -90.))<.15,'mouse heading')
            print(shot,expected,'then W')
        states=re.findall(r'JC_LINYING_RANGE shot=(\d+) step=(\d+) visible=(\d+) far=(\d+)',log)
        routes.append((paths,states))
    (a,old),(b,new)=routes
    require(len(a)==len(b)==14 and len(old)==386 and old==new,'water or LOD drift')
    for x,y in zip(a,b):
        require(np.allclose(x[:,1:],y[:,1:],atol=.05,rtol=0),'route drift')


def views(base):
    keys(base)
    roots=[base/side/'keys/Saved/Guiting' for side in ('before','after')]
    for folder in roots:
        require({p.stem for p in folder.glob('*.png')}==set(BANK+FLIGHT),'missing or extra view')
    for name in BANK+FLIGHT:
        pair=[]
        for root in roots:
            with Image.open(root/(name+'.png')) as im:
                require(im.size==(1280,800) and np.asarray(im.convert('L')).std()>8,'capture')
                pair.append(np.array(im.convert('RGB'),dtype=np.int16))
        mask=np.abs(pair[1]-pair[0]).max(axis=2)>12
        count=int(mask.sum())
        hud=int(mask[46:99,900:].sum())
        print(name,'changed',count,'goal',hud)
        if name.startswith('Bank_1_'):
            require(1500<count<220000,'shore extent')
        if name.startswith('Landing_'):
            require(mask[:300].sum()>120,'missing south-bank silhouette')
        if name.startswith(('Bank_4_','Bank_5_')):
            require((hud>110)==name.endswith('_105'),'mouse prompt overlap')


def benchmark(base,name,timed):
    paths,log=sample(base,name,timed,keep_dial=True)
    plants(log,name.startswith('Base'))
    return paths,log


def paint(base):
    from yuyin_check import read_capture_file
    reference=None
    for name in ('SyncWarm','SyncSkip','DefaultSkip','DefaultWarm'):
        paths,log=benchmark(base,name,True)
        skip=name.endswith('Skip')
        require(('JC_NANPU_PAINT warmup=0' in log)==skip and
                ('bAllowAsynchronousShaderCompiling=False' in log)==name.startswith('Sync') and
                'Tracing Screenshot' not in log,'wrong warmup mode')
        files=list((base/name/'Saved/Profiling/CSV').glob('Profile*.csv'))
        require(len(files)==1 and 'Writing CSV to file : '+str(files[0].resolve()) in log,'wrong paint capture')
        cols,rows=read_capture_file(files[0],290)
        data=paths[0]
        if reference is None:
            reference=data
        require(np.allclose(reference[:,1:],data[:,1:],atol=.05,rtol=0),'winch movement')
        req=[int(n) for n in re.findall(r'JC_DANCAI materials=.*?requested=1 .*?frame=(\d+)',log)]
        require(not skip or not req,'unexpected warmup')
        selected=[rows[int(r[0])] for r in data if 144<=r[2]<208]
        times=np.array([[float(r[cols.index(k)]) for k in ('FrameTime','GPUTime')] for r in selected])
        require(len(times)==64 and np.isfinite(times).all() and times.min()>0,'capture coverage')
        print(name,'requests',len(req),'frame median/p95/max',
              *np.percentile(times[:,0],[50,95,100]).round(2),'over80',int((times[:,0]>80).sum()),
              'gpu p95',round(float(np.percentile(times[:,1],95)),2))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('views','keys','timing','paint'))
    args=parser.parse_args()
    if args.mode=='timing':
        timings(args.base,benchmark,local=True)
    else:
        {'views':views,'keys':keys,'paint':paint}[args.mode](args.base)
    print('PASS',args.mode)

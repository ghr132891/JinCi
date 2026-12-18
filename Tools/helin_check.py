"""Measure vegetation registration, including scene processing, in two fixed views."""
import argparse
import math
from pathlib import Path
import re
from statistics import fmean

from fangying_check import check_cast, images, summary, walk_cost
from frame_report import WARMUP, read_rows, read_view, view_drift
from yunbian_check import require
from zhenxi_check import series, sky_clear


def one(pattern,log):
    found=re.findall(pattern,log)
    require(len(found)==1,'missing or repeated '+pattern)
    return found[0]


def costs(log,batch):
    mode,count,hidden,setup,submit,flush=one(
        r'JC_HELIN batch=(\d) patches=(\d+) deferred=(\d+) setup_ms=([\d.]+) '
        r'submit_ms=([\d.]+) flush_ms=([\d.]+)(?=\s|$)',log)
    casts,deferred=one(r'JC_YUYIN staged=1 casts=(\d+) deferred=(\d+)',log)
    require(int(mode)==int(batch) and count=='40' and hidden==deferred
            and 0<int(casts)<=40-int(hidden),'registration mode or visible sets differ')
    build=float(one(r'JC_GARDEN_ZONE zone=walk [^\r\n]+?build_ms=([\d.]+)',log))
    walk_cost(log,build)
    reg=float(one(r'JC_GARDEN_COST zone=walk [^\r\n]+?register_ms=([\d.]+)',log))
    parts=list(map(float,(setup,submit,flush)))
    require(abs(sum(parts)-reg)<=.0021 and (parts[-1]>0)==batch,
            'missing scene processing or inconsistent register_ms')
    return dict(setup=parts[0],submit=parts[1],flush=parts[2],register=reg,build=build)


def state(log):
    # Durations and timestamps vary. Visibility, projected shadows and LOD must agree.
    return re.findall(r'JC_(?:YUANCUI|YUANXING_LOD|LIANJING|YUYIN(?:_WAKE)?) [^\r\n]+',log)


def bench(folder,gate,control=False):
    eye,flag,casts,hidden=('X=-29460.000 Y=-1360.000','Yuanxing',9,26) if gate else (
        'X=-20730.000 Y=-56.000','Wenjin',18,4)
    views=[]
    reference=None
    require({p.stem for p in folder.glob('Gate*.csv')}==
            {'GateOld1','GateOld2','GateNew1','GateNew2'},'need four independent launches')
    for label in ('Old','New'):
        batch=label=='New'
        pool=[]
        samples=[]
        for run in (1,2):
            path=folder/f'Gate{label}{run}.csv'
            log=path.with_suffix('.log').read_text(errors='replace')
            check_cast(log,True)
            header,rows,meta=read_rows(path)
            command=one(r'LogInit: Command Line: (.+)',log).strip('" ')
            args=command.split()
            require(meta.get('[commandline]','').strip('" ').endswith(command)
                    and ('-JinCiOldHelin' in args)!=batch
                    and ('-AsyncStaticMeshCompilation=0' in args)==(batch or control)
                    and all(x in args for x in ('-JinCi'+flag+'Bench','-RenderOffscreen',
                        '-ResX=1920','-ResY=1080','-novsync','-JinCiChuguangProbe'))
                    and 't.MaxFPS 0' in command,'wrong capture '+path.name)
            require('JC_BENCH point=springs input=0 save=0' in log and
                    'JC_ART_CAMERA eye='+eye in log and 'LogExit: Exiting.' in log and
                    not re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed',log)
                    and sky_clear(log) is not None,'invalid launch '+path.name)
            require(f'JC_YUYIN staged=1 casts={casts} deferred={hidden}' in log and
                    f'JC_LIANJING trim=1 casts={casts} total=40 changed=0 reset=1' in log
                    and 'JC_YUANCUI enabled=1 far=8 beds=10' in log,'unexpected visibility')
            if reference is None:
                reference=state(log)
            require(reference==state(log),'different canopy or shadow state')
            views.extend(read_view(header,rows))
            times=series(header,rows,'FrameTime')
            require(min(times)>0,'nonpositive frame time')
            engine=float(one(r'LogLoad: \(Engine Initialization\) Total time: ([\d.]+) seconds',log))
            require(math.isfinite(engine) and engine>0,'invalid engine startup')
            load=float(one(r'LogLoad: Took ([\d.]+) seconds to LoadMap\(/Game/Maps/L_JinCi_Detail\)',log))
            require(math.isfinite(load) and 0<load<=engine,'invalid map loading')
            data=costs(log,batch)
            data.update(engine_s=engine,map_s=load,f1=times[1],f2=times[2],sum1_20=sum(times[1:21]))
            pool.extend(times[WARMUP:])
            samples.append(data)
            print(folder.name,path.stem,' '.join(f'{k}={v:.3f}' for k,v in data.items()))
        print(folder.name,label,'mean',' '.join(f'{k}={fmean(x[k] for x in samples):.3f}'
              for k in samples[0]),'steady',summary(pool))
    require(not view_drift(views),'camera drift')


def pictures(folder,control):
    images(folder,same_shadows=True)
    signatures=[]
    for name in ('before','after'):
        log=(folder/(name+'.log')).read_text(errors='replace')
        args=one(r'LogInit: Command Line: (.+)',log).split()
        require(('-AsyncStaticMeshCompilation=0' in args)==(control or name=='after')
                and ('-JinCiOldHelin' in args)==(name=='before')
                and all(x in args for x in ('-JinCiVerifyBeds','-fps=30','-benchmark')),
                'wrong image capture profile')
        print(name,costs(log,name=='after'))
        require('JC_YUYIN staged=1 casts=8 deferred=26' in log and
                'JC_YUYIN_WAKE count=22 x=-20450 y=0' in log and
                'JC_YUANCUI enabled=1' in log and 'JC_LIANJING trim=1' in log,
                'missing gate, canopy or stage transition')
        beds=re.findall(r'JC_BED_CHECK walk (\d+) (verts=\d+ indices=\d+ hash=\w+ [^\r\n]+collision=0)',log)
        require([int(i) for i,_ in beds]==list(range(40)),'incomplete planting beds')
        crown=one(r'JC_YUANCUI_CHECK beds=10 [^\r\n]+ hash=(\w+) invalid=0',log)
        signatures.append((state(log),beds,crown))
    require(signatures[0]==signatures[1],'different vegetation geometry or visibility on transition')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('stage',type=Path)
    cli.add_argument('gate',type=Path)
    cli.add_argument('--images',type=Path)
    cli.add_argument('--control',action='store_true',help='both sides use synchronous mesh compilation')
    options=cli.parse_args()
    bench(options.stage,False,options.control)
    bench(options.gate,True,options.control)
    if options.images:
        pictures(options.images,options.control)

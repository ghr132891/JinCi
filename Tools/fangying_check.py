"""Compare detailed and instanced frieze shadows with identical painted meshes."""
import argparse
import math
from pathlib import Path
import re
from statistics import fmean, median

from caifang_check import AT, SHOTS
from frame_report import WARMUP, read_rows, read_view, view_drift
from yunbian_check import require, verify_log
from zhenxi_check import series, sky_clear


def check_cast(log,proxy,*,walk_faces=1986130):
    visible=re.findall(r'JC_CAIFANG x=([^\r\n]+)',log)
    hidden=re.findall(r'JC_FANGYING x=([^\r\n]+)',log)
    data=[(-29300,4,212,2626),(-18800,5,319,3710)]
    require(visible==[f'{x} beams={n} flowers={count} faces={faces} invalid=0 '
                      f'material=M_Scroll collision=0 shadow={int(not proxy)}'
                      for x,n,count,faces in data], 'painted panels or shadow ownership changed')
    expected=[f'{x} cores={n} faces={48*n} hidden=1 cast=1 collision=0'
              for x,n,_,_ in data] if proxy else []
    require(hidden==expected,'unexpected shadow-only geometry')
    require('JC_TEMPLE_WALK pieces=4303 supports=136 ready=1' in log and
            f'JC_GARDEN_ZONE zone=walk batches=40 triangles={walk_faces} ready=1' in log,
            'walkway or vegetation changed')


def images(base,*,same_shadows=False):
    import numpy as np
    from PIL import Image
    def load(side):
        log=(base/(side+'.log')).read_text(errors='replace')
        check_cast(log,same_shadows or side=='after')
        return verify_log(log,True,views=SHOTS,frames=AT,stamp='JC_CAIFANG_END frames=12')
    require(load('before')==load('after'),'unmatched cameras or geometry')
    for name in SHOTS:
        def pixels(side):
            with Image.open(base/side/'Saved/Screenshots/MacEditor'/('Board'+name+'.png')) as img:
                require(img.size==(1400,850),'unexpected resolution')
                return np.asarray(img.convert('RGB'),dtype=np.float32)
        diff=np.abs(pixels('before')-pixels('after')).mean(2)
        mean=diff.mean()
        tail=np.percentile(diff,99.9)
        # Inspect small regions too. A light leak can escape a full-frame mean.
        tiles=diff.reshape(34,25,56,25).mean((1,3))
        print(f'{name} mean={mean:.5f} p99.9={tail:.2f} maxTile={tiles.max():.3f} over20={(diff>20).sum()}')
        require(mean<.15 and tail<10 and tiles.max()<8,'inspect shadow difference in '+name)


def summary(samples):
    ordered=sorted(samples)
    return (f'n={len(samples)} mean={fmean(samples):.3f} median={median(samples):.3f} '
            f'p95={ordered[math.ceil(.95*len(samples))-1]:.3f} peak={ordered[-1]:.3f} '
            f'over50={sum(v>50 for v in samples)}')


def walk_cost(log,total):
    costs=re.findall(r'JC_GARDEN_COST zone=walk generate_ms=([0-9.]+) copy_ms=([0-9.]+) '
                     r'register_ms=([0-9.]+) other_ms=([0-9.]+)(?=\s|$)',log)
    prepared=re.findall(r'JC_LINTING_WALK jobs=(\d+) ready_at_entry=(\d+)(?=\s|$)',log)
    require(len(costs)==len(prepared)==1,'missing or repeated garden timing')
    stages=list(map(float,costs[0]))
    jobs,ready=map(int,prepared[0])
    require(0<=ready<=jobs and jobs>0,'invalid garden job count')
    # Each stage and the independent total are rounded to 0.001 ms.
    require(math.isfinite(total) and total>0 and all(math.isfinite(t) for t in stages)
            and abs(sum(stages)-total)<=0.003,'inconsistent garden timing')
    register=stages[2]
    return f'ready={ready}/{jobs} register={register:.3f} share={register/total:.1%}'


def bench(folders):
    pool={'Old':[],'New':[]}
    views=[]
    for folder in folders:
        for path in sorted(folder.glob('Gate*.csv')):
            proxy=path.stem.startswith('GateNew')
            log=path.with_suffix('.log').read_text(errors='replace')
            check_cast(log,proxy)
            header,rows,meta=read_rows(path)
            command=meta.get('[commandline]','').strip('" ')
            args=re.findall(r'LogInit: Command Line: (.+)',log)
            require(len(args)==1 and command.endswith(args[0].strip('" ')) and
                    ('-JinCiOldFangying' in command)!=proxy and
                    all(x in command for x in ('-RenderOffscreen','-ResX=1920 -ResY=1080',
                        't.MaxFPS 0','-novsync','-JinCiWenjinBench','-JinCiChuguangProbe')),
                    'wrong capture '+path.name)
            require('JC_BENCH point=springs input=0 save=0' in log and
                    'JC_ART_CAMERA eye=X=-20730.000 Y=-56.000 Z=3780.000 target=X=-18990.000 Y=0.000 Z=3764.000 fov=69.0' in log and
                    'LogExit: Exiting.' in log and sky_clear(log) is not None and
                    not re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed',log),
                    'invalid benchmark '+path.name)
            views.extend(read_view(header,rows))
            times=series(header,rows,'FrameTime')
            require(min(times)>0,'bad frame time')
            warm=times[WARMUP:]
            phase='Old' if not proxy else 'New'
            pool[phase].extend(warm)
            start=series(header,rows[1:3],'Exclusive/RenderThread/InitRenderResource')
            tick=series(header,rows[1:3],'Exclusive/GameThread/TickActors')
            garden=re.findall(r'JC_GARDEN_ZONE zone=walk [^\r\n]*?build_ms=([0-9.]+)',log)
            require(len(garden)==1,'missing garden build time')
            print(folder.name,path.stem,summary(warm),f'early={max(times[1:WARMUP]):.2f} '
                  f'f1={times[1]:.2f} f2={times[2]:.2f} init1={start[0]:.2f} init2={start[1]:.2f} '
                  f'tick2={tick[1]:.2f} garden={garden[0]}',walk_cost(log,float(garden[0])))
            counters={'gpu':'GPUTime','shadow':'Exclusive/RenderThread/RenderShadows',
                      'visibility':'Exclusive/RenderThread/EventWait/Visibility',
                      'resources':'Exclusive/AllWorkers/InitRenderResource'}
            values={k:series(header,rows[WARMUP:],v) for k,v in counters.items()}
            for i,t in enumerate(warm):
                if t>50:
                    print(f'  frame={i+WARMUP} ms={t:.2f}',
                          ' '.join(f'{k}={v[i]:.2f}' for k,v in values.items()))
        require({p.stem for p in folder.glob('Gate*.csv')}==
                {'GateOld1','GateOld2','GateNew1','GateNew2'},'incomplete comparison')
    require(not view_drift(views),'camera moved')
    for version,samples in pool.items():
        print(version,summary(samples))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('images',type=Path)
    cli.add_argument('--bench',nargs='+',type=Path)
    args=cli.parse_args()
    images(args.images)
    if args.bench:
        bench(args.bench)

"""Compare the same court route, partial drain and camera retreat on both editions."""
import argparse
import math
from pathlib import Path
import re
from statistics import median
import struct

from check_playtest import inspect_tingpu, inspect_zemai, require
from yuyin_check import read_capture


def log_for(base,run):
    log=(base/(run+'.log')).read_text()
    current=run=='after' or run.startswith('New')
    tracks=base.parent.name=='Nizong'
    arch=base.parent.name=='Gongying' or tracks
    require((('JinCiOld'+base.parent.name) in log)!=current and 'LogExit: Exiting.' in log,run)
    tops=inspect_tingpu(run,log,ranges=not (arch or current),shuye=arch or current)
    inspect_zemai(run,log,contact=True,arch=tracks or (arch and current),tracks=tracks and current)
    return log,tops


def shots(base,study):
    tag='JC_'+study.upper()
    reference=None
    for run in ('before','after'):
        log,tops=log_for(base,run)
        fov=51 if study=='Qianhen' else 72
        cameras=re.findall(r'JC_ART_CAMERA eye=([^\r\n]+)',log)
        require(cameras==['X=1925.000 Y=-1792.000 Z=-650.000 target=X=1713.000 Y=-1582.000 Z=-671.000 fov=60.0',
                          f'X=2070.000 Y=-1750.000 Z=-399.000 target=X=1690.000 Y=-1555.000 Z=-675.000 fov={fov}.0'],run)
        require(tag+'_END frames=270' in log and '-JinCi'+study+'Study' in log,run)
        views=re.findall(tag+r'_VIEW frame=(\d+) shot=(\d+) tide=([-\d.]+) yaw=([-\d.]+) material=([-\d.]+)',log)
        show=re.findall(tag+r'_SHOW frame=(\d+) mask=(\d+)',log)
        require(len(views)==len(show)==270,run)
        for i,(frame,shot,tide,yaw,mat) in enumerate(views):
            fraction=(i%90)/89
            t=.68+.32*fraction if i>=180 and study=='Qianhen' else 1.
            level=125-955*t*t*(3-2*t)
            angle=128+22*fraction**2*(3-2*fraction) if i<90 else 150.
            mask=sum(1<<k for k,top in enumerate(tops) if top>=level)
            # Compare the separately rounded float and double to the same curve.
            require(int(frame)==i and int(shot)==i//90 and show[i]==(str(i),str(mask))
                    and abs(float(yaw)-angle)<.01 and abs(float(tide)-level)<.01
                    and abs(float(mat)-level)<.01,f'{run} frame {i}')
            path=base/run/'Saved'/study/'after'/f'{study}_{i:04d}.png'
            with path.open('rb') as f:
                header=f.read(24)
            require(header[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',header[16:])==(1280,800),str(path))
        eyes=re.findall(tag+r'_EYE step=(\d+) eye=X=([-\d.]+) Y=([-\d.]+) Z=([-\d.]+)',log)
        if study=='Qianhen':
            levels=[float(v[2]) for v in views[180:]]
            require(levels==sorted(levels,reverse=True) and levels[0]>-600 and levels[-1]==-830,run)
            require(show[180][1]=='0' and show[-1][1]=='15',run)
        else:
            require(len(eyes)==90,run)
            for i,(step,*pos) in enumerate(eyes):
                target=(2070+610*i/89,-1750-660*i/89,-399+3569*i/89)
                require(int(step)==i and math.dist(tuple(map(float,pos)),target)<.01,run)
        if reference is not None:
            require(reference==(views,show,eyes),'Camera, water or visibility diverged')
        reference=views,show,eyes
    print(study,'270 matched pairs, tide, camera, visibility and dimensions OK')


def timing(base):
    print('run median_ms p95_ms max_ms median_gpu_ms frames_over50')
    for run in ('Base01','New02','New03','Base04'):
        log,_=log_for(base,run)
        require('JC_BENCH point=bed open=1 input=0 save=0' in log and
                all(x in log for x in ('-JinCiTingpuBench','-JinCiZesuiBench','-novsync','-ResX=1920','-ResY=1080'))
                and '-benchmark' not in log,run)
        cols,rows=read_capture(log,user_dir=base/run,expected_frames=720)
        frames=[]
        gpu=[]
        for row in rows[240:]:
            pos=tuple(float(row[cols.index('View/Pos'+axis)]) for axis in 'XYZ')
            require(math.dist(pos,(1925,-1792,-650))<1,run)
            frames.append(float(row[cols.index('FrameTime')]))
            gpu.append(float(row[cols.index('GPUTime')]))
        print(run,*(round(x,3) for x in (median(frames),sorted(frames)[455],max(frames),median(gpu))),
              sum(x>50 for x in frames))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--gongying',action='store_true')
    mode.add_argument('--nizong',action='store_true')
    parser.add_argument('label')
    parser.add_argument('mode',choices=['tide','distance','timing'])
    args=parser.parse_args()
    require(re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}',args.label),'Invalid label')
    base=Path('Saved/Nizong' if args.nizong else 'Saved/Gongying' if args.gongying else 'Saved/Shuye')/args.label
    if args.mode=='timing':
        timing(base)
    else:
        shots(base,'Suijing' if args.mode=='distance' else 'Qianhen')

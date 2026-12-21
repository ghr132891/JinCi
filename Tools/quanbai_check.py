"""Compare both south cypress approaches, installed meshes and real capsule motion."""
import argparse
from pathlib import Path
import re
import numpy as np
from PIL import Image


def beds(text):
    found=re.findall(r'JC_BED_CHECK walk (\d+) (verts=\d+ indices=\d+ hash=\w+ [^\r\n]+collision=0)',text)
    assert len(found)==40 and [int(i) for i,_ in found]==list(range(40))
    return [data for _,data in found]


def inspect(base,side):
    new=side=='after'
    log=(base/f'{side}.log').read_text(errors='replace')
    assert not re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material',log)
    for token in ('JC_LIANGQUAN_START large=5','JC_LIANGQUAN_STOP large=2 small=3',
                  'JC_QUANBAI_END frames=360 clue=1 poured=1','LogExit: Exiting.',
                  'JC_BAIYU split=1 spurs=280 roots=1680 invalid=0'):
        assert log.count(token)==1,token
    if new:
        assert 'JC_QUANBAI_TIPS split=1 spurs=280 roots=1680 invalid=0' in log
        assert 'JC_QUANBAI_SIGHT bound=1' in log
        assert 'JC_QUANBAI trees=2 guards=8 camera=0' in log
    else:
        assert 'JC_QUANBAI trees=' not in log
    faces=2068734 if new else 2056260
    assert f'JC_GARDEN_ZONE zone=walk batches=40 triangles={faces} ready=1' in log
    assert ('JC_YUANCUI_CHECK beds=10 verts=134400 far=89600 near=179200' if new else
            'JC_YUANCUI_CHECK beds=10 verts=131040 far=87360 near=174720') in log
    for shot in (2,3):
        assert f'JC_QUANBAI_SWEEP shot={shot} hits={4 if new else 0}' in log
        route=re.findall(rf'JC_QUANBAI_RUN shot={shot} i=(\d+) x=([-.\d]+) y=([-.\d]+) z=([-.\d]+)',log)
        assert [int(row[0]) for row in route]==list(range(30,120))
        xyz=np.asarray([row[1:] for row in route],float)
        minimum=np.linalg.norm(xyz[:42,:2],axis=1).min()
        print(side,shot,'closest XY (cm)',round(minimum,2),'final offset',xyz[-1].tolist())
        assert (minimum>35 if new else minimum<12)
        assert np.amax(np.abs(xyz[:,2]-92.15))<1. and abs(xyz[-1,0])>100
        assert xyz[-1,1]*(-1 if shot==2 else 1)>200
    folder=base/side/'Saved/Quanbai'
    assert sorted(p.name for p in folder.glob('Quanbai_*.png'))==[f'Quanbai_{i:04d}.png' for i in range(360)]
    return folder,beds(log)


def frame(folder,i):
    with Image.open(folder/f'Quanbai_{i:04d}.png') as im:
        assert im.size==(1280,800)
        return np.asarray(im.convert('RGB'),dtype=np.int16)


def compare(base,reference):
    old,before=inspect(base,'before')
    new,after=inspect(base,'after')
    if reference:
        assert beds(reference.read_text(errors='replace'))==before
    assert [i for i in range(40) if before[i]!=after[i]]==[38,39]
    assert after[38].startswith('verts=22680 indices=60480 ')
    assert after[39].startswith('verts=15564 indices=72318 ')
    # Before contact, compare the same positions. After contact the paths
    # separate by design and the trajectory checks above take over.
    changed=[]
    for take in (range(0,90,6),range(90,180,6),range(180,205,3)):
        area=[]
        for i in take:
            diff=abs(frame(old,i)-frame(new,i)).max(axis=2)
            area.append(np.count_nonzero(diff>10))
        changed.append(float(np.median(area)))
    print('Median changed pixels, table / crown / approach:',changed)
    assert changed[0]>200 and changed[1]>20000 and changed[2]>2000
    print('PASS matched table demo and clue, canopy, 8 trunk probes and two walk-arounds')


def timing(base):
    from yuyin_check import read_capture
    print('run  build_ms  frame_median_ms  frame_p95_ms  gpu_median_ms')
    for name in ('Base01','New02','New03','Base04'):
        log=(base/f'{name}.log').read_text(errors='replace')
        args=re.search(r'LogInit: Command Line: (.+)',log).group(1).split()
        assert {'-JinCiLiangquanBench','-JinCiQuantingBench','-JinCiBench',
                '-ResX=1920','-ResY=1080','-novsync','-RenderOffscreen'}<=set(args)
        assert '-benchmark' not in args and 'Tracing Screenshot' not in log
        new=name.startswith('New')
        assert ('-JinCiOldQuanbai' in args)==(not new)
        assert ('JC_QUANBAI trees=2 guards=8 camera=0' in log)==new
        assert 'JC_BENCH point=springs input=0 save=0' in log and 'LogExit: Exiting.' in log
        assert not re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material',log)
        faces=2068734 if new else 2056260
        build,=re.findall(rf'JC_GARDEN_ZONE zone=walk batches=40 triangles={faces} ready=1 build_ms=([.0-9]+)',log)
        columns,rows=read_capture(log,user_dir=base/name)
        indices=[columns.index(c) for c in ('FrameTime','GPUTime','View/PosX','View/PosY','View/PosZ')]
        sample=np.asarray([[float(row[i]) for i in indices] for row in rows[60:]])
        assert np.all(np.isfinite(sample)) and np.all(sample[:,:2]>0)
        assert np.allclose(sample[:,2:],[-16105,-5510,4030],rtol=0,atol=.5)
        np.savetxt(base/f'{name}.timing.csv',sample,delimiter=',',fmt='%.5f',
                   header='frame_ms,gpu_ms,x,y,z',comments='')
        print(name,build,*[round(float(v),2) for v in (np.median(sample[:,0]),
              np.sort(sample[:,0])[151],np.median(sample[:,1]))])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--reference',type=Path,help='Earlier independent 1.193-1.197 log with -JinCiVerifyBeds')
    mode.add_argument('--timing',action='store_true',help='Inspect four real-time table captures')
    args=parser.parse_args()
    if args.timing:
        timing(args.base)
    else:
        compare(args.base,args.reference)

"""Check canal gauge input, journal and epilogue, matched pictures and GPU counters."""
from pathlib import Path
import argparse
import re
import numpy as np
from PIL import Image
from check_playtest import require

EVENT=re.compile(r'\[\s*(\d+)\]LogTemp: Display: JC_HUIMO_RUN shot=(\d+) step=(\d+) '
                 r'x=([-.\d]+) y=([-.\d]+) near=(-?\d+) pages=(\d) read=(\d) clean=(\d) '
                 r'pulse=([.\d]+) lens=([.\d]+) key=(\d) eye=([-.\d]+),([-.\d]+),([-.\d]+) '
                 r'yaw=([-.\d]+) goal=([^\r\n]*)')


def route(base,name,timed=False):
    new=name.startswith('New') or name in ('after','keys')
    text=(base/f'{name}.log').read_text(errors='replace')
    require('LogExit: Exiting.' in text and '-JinCiHuimoStudy' in text and
            not re.search('JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material',text),name)
    require(('JC_HUIMO slot=0 bound=1' in text)==new and ('-JinCiOldHuimo' in text)!=new and
            ('-JinCiHuimoTiming' in text)==(timed or name=='keys'),'gauge material or edition')
    require('JC_SAVE ' not in text and 'JC_LOAD ' not in text,'journey access')
    events=EVENT.findall(text)
    result=[]
    for shot in range(2 if timed else 6):
        end=111 if timed and shot==1 else 120
        rows=[r for r in events if int(r[1])==shot and int(r[2])<end]
        require([int(r[2]) for r in rows]==list(range(30,end)),'missing frames')
        data=np.array([r[:-1] for r in rows],float)
        result.append(data)
        require(np.isfinite(data).all(),'nonfinite event')
        _,_,step,x,y,near,pages,read,clean,rise,lens,key,ex,ey,ez,yaw=data.T
        require(np.ptp(yaw)<.1 and (near[39:]==0).all(),'control yaw or collection range')
        if shot==0:
            require(x[-1]-x[0]>440 and near[0]==-1 and np.all(pages==(step>=70)),'W or first rubbing')
            require(np.all(read==((step>=86)&(step<100))) and np.ptp(rise[56:70])==0,'Tab pause')
            if new:
                require('前方 6 米' in rows[5][-1] and '拓下' in rows[36][-1] and
                        '水镜台' in rows[-1][-1] and rise[-1]>.4,'navigation or ripple')
        else:
            target=1 if shot==1 else 5+(step>=35) if shot==2 else 6
            require(np.all(pages==target) and not read.any(),'journal progress')
        if not new:
            require(not data[:,8:11].any(),'baseline effects')
            continue
        require(np.all(clean==((step>=35) if shot==2 else shot in (3,5))),'epilogue flag')
        if shot==1:
            require(.97<max(rise)<1. and rise[-1]==0. and not rise[:6].any(),'second tap')
        if shot==4:
            require(.97<max(rise)<1. and rise[-1]==0.,'six pages without victory')
        if shot in (2,3,5):
            require(not rise.any() and '水镜台' in rows[-1][-1],'epilogue revisit')
            if shot>2:
                require('水已清' in rows[0][-1],'revisit cue missing')
        if shot<3:
            require(not lens.any(),'tap moved camera')
        else:
            require(not lens[:10].any() and np.all(lens[26:42]==1) and
                    np.all(key[26:65]==1) and not lens[78:].any(),'hold or release')
            if shot in (3,4):
                require(lens[64]==1 and abs(ex[35]+28179)<.1 and abs(ey[35]+510)<.1 and
                        abs(ez[35]-3716)<.1 and abs(ex[-1]-ex[0])<.1,'inspection camera')
            else:
                require(y[-1]-y[0]>90 and not lens[56:].any(),'D must cancel while holding E')
    if not timed:
        require('JC_HUIMO_END frames=450 pages=6 closed=1' in text,'journal')
    return result,text


def views(base):
    runs=[route(base,name)[0] for name in ('before','after')]
    for shot,(a,b) in enumerate(zip(*runs)):
        cols=[1,2,3,4,5,6,7,11,15]
        if shot<3:
            cols.extend([12,13,14])
        require(np.allclose(a[:,cols],b[:,cols],atol=.05,rtol=0),'route diverged')
    for name in ('before','after'):
        root=base/name/'Saved/Huimo'
        require(sorted(p.name for p in root.glob('Huimo_*.png'))==
                [f'Huimo_{i:04d}.png' for i in range(450)],'incomplete run')
    def frame(name,i):
        with Image.open(base/name/'Saved/Huimo'/f'Huimo_{i:04d}.png') as im:
            require(im.size==(1280,800),'resolution')
            return np.asarray(im.convert('RGB'),np.int16)

    # Measure the sloped edges in image space, clear of brass studs and HUD.
    x=np.arange(360,770)
    d=np.arange(-8,9)[:,None]
    def ink(name,i):
        gray=frame(name,i).mean(axis=2)
        return np.array([gray[(b+m*(x-360)).astype(int)+d,x].mean()
                         for b,m in ((286,.12),(441,.21))])
    def darkened(name):
        ref=frame(name,90).mean(axis=2)
        return [int(np.count_nonzero((ref-frame(name,i).mean(axis=2))[355:435,340:800]>46))
                for i in (114,126,134,173)]
    for name in ('before','after'):
        levels=np.array([ink(name,i) for i in (90,180,223,260)])
        movement=darkened(name)
        print(name,'upper/lower RGB means',levels.round(1).tolist(),'wet pixels',movement)
        require(np.max(levels[:2])<42 and np.max(levels[:,1])<42,'missing original mark')
        if name=='before':
            require(np.max(levels)<42 and max(movement)<120,'baseline changed')
        else:
            require(min(levels[2:,0])>82 and np.ptp(levels[:,1])<8,'epilogue ink')
            require(movement[0]<1050 and min(movement[1:3])>1400 and movement[-1]<150,'ink rise or settling')
    cleared=ink('after',320)
    full=ink('after',422)
    print('E held, with and without victory',cleared.round(1).tolist(),full.round(1).tolist())
    require(cleared[0]>80 and cleared[1]<43 and np.max(full)<48,'player lens')
    print('PASS matched approach, rubbing, fixed gauge, inspection, epilogue and return')


def timings(base):
    from yuyin_check import read_capture
    anchor=None
    print('GPU median / P95 (ms), approach then gauge')
    for name in ('Base01','New02','New03','Base04'):
        runs,text=route(base,name,True)
        require('Tracing Screenshot' not in text,'capturing during profiling')
        cols,rows=read_capture(text,user_dir=base/name,expected_frames=236)
        positions=[]
        stats=[]
        for take in runs:
            sample=[rows[int(i)] for i in take[10:70,0]]
            positions.extend([[float(r[cols.index('View/Pos'+axis)]) for axis in 'XYZ'] for r in sample])
            gpu=np.array([float(r[cols.index('GPUTime')]) for r in sample])
            require(np.isfinite(gpu).all() and np.min(gpu)>0,'GPU counters')
            stats.extend((np.median(gpu),np.sort(gpu)[56]))
        if anchor is None:
            anchor=positions
        require(np.allclose(anchor,positions,atol=.25,rtol=0),'camera mismatch')
        print(name,*(round(float(x),3) for x in stats))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path)
    p.add_argument('mode',choices=('views','keys','timing'))
    a=p.parse_args()
    if a.mode=='keys':
        route(a.base,'keys')
        print('PASS canal, journal, lens and revisit')
    else:
        (views if a.mode=='views' else timings)(a.base)

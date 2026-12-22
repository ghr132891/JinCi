"""Compare the planted west stair, first ripple, reverse view and wind flights."""
from pathlib import Path
import argparse
import re
import numpy as np
from PIL import Image
from check_playtest import require

RUN=re.compile(r'\[\s*(\d+)\]LogTemp: Display: JC_YINPU_RUN shot=(\d) step=(\d+) '
               r'x=([-.\d]+) y=([-.\d]+) z=([-.\d]+) yaw=([-.\d]+) wet=([.\d]+) '
               r'grass=(\d) lift=(\d) gust=(\d) floor=(\d) eye=([-.\d]+),([-.\d]+),([-.\d]+) '
               r'goal=(.*?) hint=([^\r\n]*)')


def route(base,name,timed=False):
    new=name in ('after','keys') or name.startswith('New')
    text=(base/f'{name}.log').read_text(errors='replace')
    require('LogExit: Exiting.' in text and '-JinCiYinpuStudy' in text and
            not re.search('JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|JC_SAVE |JC_LOAD ',text),name)
    require(('-JinCiOldYinpu' in text)!=new and ('-JinCiYinpuTiming' in text)==(timed or name=='keys'),'variant')
    require(('JC_YINPU material=M_YejuLeaf tris=27424 roots=375 tips=360 invalid=0 collision=0' in text)==new,
            'root, overlap or vertex check')
    from check_playtest import inspect_wake
    require(('JC_YINPU_WATER material=MID_M_YingboWake_' in text)==new,'wrong water variant')
    inspect_wake(name,text)
    events=RUN.findall(text)
    runs=[]
    for shot,end in enumerate((180,120,103) if timed else (180,120,210,210)):
        rows=[r for r in events if int(r[1])==shot and int(r[2])<end]
        require([int(r[2]) for r in rows]==list(range(30,end)),f'missing steps {shot}')
        data=np.array([r[:-2] for r in rows],float)
        require(np.isfinite(data).all() and np.all(data[:,8]==int(new)),'mesh visibility')
        runs.append(data)
        _,_,step,x,y,z,yaw,wet,grass,lift,gust,floor,*_=data.T
        def goal(i):
            return rows[i-30][-2]
        def hint(i):
            return rows[i-30][-1]
        for r in rows:
            match=re.fullmatch(r'风眼 ([.\d]+) m  ·  沿岸按 ([WASD+]+)',r[-2])
            if match:
                distance=np.hypot(float(r[3])+3210.,float(r[4])+910.)/100.
                require(new and abs(distance-float(match[1]))<.051,'incorrect distance')
        if not shot:
            require(np.array_equal(step[wet>0],np.arange(58,92)) and '按住 S 返阶' in hint(60)
                    and '已离开深水' in hint(95) and x[-1]<-3300,'failed stair return')
            if new:
                require('先脱离深水' in goal(60) and '退上西阶' in goal(95) and
                        goal(119).endswith('按 A') and goal(150).endswith('按 W+A') and
                        goal(168).endswith('按 W'),'turn or deep guidance')
        if shot>=2:
            require(not wet.any() and lift[72] and '乘风上廊' in hint(102),'missed first wind')
            if new:
                if shot==2:
                    require(goal(30).endswith('按 A') and goal(57).endswith('按 D') and
                            not hint(57) and not hint(84),'reverse view or spurious warning')
                else:
                    require(goal(30).endswith('按 W') and not hint(55),'wind approach')
            else:
                require('左侧' in goal(57),'old guidance')
            if not timed:
                # The original Yinpu study predates the bronze feather jump.
                # Current gameplay gives its take-off instruction on landing.
                next_goal = ('按住 W 助跑  ·  铜羽处按空格' if 'JC_GUOSUN material=' in text else '南机关')
                require(np.array_equal(step[gust>0],np.arange(105,173)) and
                        floor[-1] and z[-1]>940 and y[-1]<-2900, 'flight did not land')
                require(next_goal in goal(209), 'missing post-flight objective')
    if not timed:
        require('JC_YINPU_END frames=300 flights=2' in text and
                text.count('JC_FENGSUI_USE upper=0 seconds=2.25 signs=2')==2,'flight count')
    return runs,text


def views(base):
    runs=[route(base,name)[0] for name in ('before','after')]
    for a,b in zip(*runs):
        require(np.allclose(a[:,1:8],b[:,1:8],atol=.05,rtol=0) and
                np.allclose(a[:,9:],b[:,9:],atol=.05,rtol=0),'trajectory or camera mismatch')
    def frame(name,i):
        with Image.open(base/name/'Saved/Yinpu'/f'Yinpu_{i:04d}.png') as f:
            require(f.size==(1280,800),'resolution')
            return np.array(f.convert('RGB'),np.int16)
    for name in ('before','after'):
        files=(base/name/'Saved/Yinpu').glob('Yinpu_*.png')
        require(sorted(p.name for p in files)==[f'Yinpu_{i:04d}.png' for i in range(300)],'frame count')
        pond=np.array([frame(name,i)[190:377,220:950] for i in range(2,10)])
        change=abs(np.diff(pond,axis=0)).mean(axis=(1,2,3))
        print(name,'pond changes',change.round(1))
        if name=='after':
            require(max(change)<20 and pond[3].mean()>80,'first ripple lost its material')
    # Crop the planted bank in each view, away from HUD and player. Compare the
    # west approach only before frame 5 so a missing pond cannot fake foliage.
    for label,start,end,box in [
        ('west',0,5,(258,490,0,246)),
        ('turn',67,73,(280,485,681,910)),
        ('close',87,93,(274,580,213,792)),
        ('south',217,223,(355,590,787,1240)),
        ('roof',292,298,(145,595,20,1250)),
    ]:
        values=[]
        y,bottom,x,right=box
        for i in range(start,end):
            delta=abs(frame('after',i)-frame('before',i)).max(axis=2)
            values.append(np.count_nonzero(delta[y:bottom,x:right]>18))
        px=np.median(values)
        print(label,'changed pixels',px)
        if label=='roof':
            require(px<500,'unexpected change after landing')
        else:
            require(px>1000,f'{label}: missing 3D leaves')
    def foliage(name,i):
        return frame(name,i)[365:546,310:718]
    motion=[]
    for name in ('before','after'):
        sway=[abs(foliage(name,i)-foliage(name,i+9)).mean() for i in range(81,109,3)]
        motion.append(float(np.median(sway)))
        print(name,'close mean temporal change',round(motion[-1],3))
    require(motion[1]>motion[0]+1.,'missing wind motion at the lip')
    print('PASS matched paths, actual keyboard flights and first ripple continuity')


def timings(base):
    from yuyin_check import read_capture
    reference=None
    print('GPU median / P95 / actor median in ms, stair, close, turn')
    for name in ('Base01','New02','New03','Base04'):
        paths,text=route(base,name,True)
        require('Tracing Screenshot' not in text,'unexpected screenshot in profiling')
        cols,rows=read_capture(text,user_dir=base/name,expected_frames=412)
        eyes=[]
        result=[]
        for path in paths:
            frames=[rows[int(i)] for i in path[:72,0]]
            eyes.extend([[float(r[cols.index('View/Pos'+axis)]) for axis in 'XYZ'] for r in frames])
            def read(label):
                values=np.array([float(r[cols.index(label)]) for r in frames])
                require(np.isfinite(values).all() and values.min()>0,label)
                return values
            gpu=read('GPUTime')
            result.extend([np.median(gpu),np.sort(gpu)[68],np.median(read('Exclusive/GameThread/TickActors'))])
        if reference is None:
            reference=eyes
        require(np.allclose(eyes,reference,atol=.25,rtol=0),'view mismatch')
        print(name,*(round(float(v),3) for v in result))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path)
    p.add_argument('mode',choices=('keys','views','timing'))
    args=p.parse_args()
    if args.mode=='keys':
        route(args.base,'keys')
        print('PASS water, bearings, E interaction and two landings')
    else:
        (views if args.mode=='views' else timings)(args.base)

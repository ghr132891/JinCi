"""Match E flight, dynamic takeoff cues, jump, switch and a failed jump on the south roof."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image
from check_playtest import require

RUN=re.compile(r'\[\s*(\d+)\]LogTemp: Display: JC_GUOSUN_RUN shot=(\d) step=(\d+) '
               r'p=([-.,\d]+) eye=([-.,\d]+) v=([-.,\d]+) floor=(\d) gust=(\d) quiet=(\d) '
               r'phase=(\d) trim=(\d) goal=(.*?) hint=([^\r\n]*)')


def route(base,name,timing=False):
    new=name=='after' or name=='keys' or name.startswith('New')
    text=(base/f'{name}.log').read_text(errors='replace')
    require('LogExit: Exiting.' in text and '-JinCiGuosunStudy' in text and
            not re.search('JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|JC_SAVE |JC_LOAD ',text),name)
    require(('-JinCiOldGuosun' in text)!=new and ('-JinCiGuosunTiming' in text)==(timing or name=='keys'),'variant')
    require(('JC_GUOSUN material=M_Fengsui leaves=81 tris=26016 collision=0' in text)==new,'mesh')
    require(text.count('JC_FENGSUI_USE upper=0 seconds=2.25 signs=2')==1,'flight')
    events=RUN.findall(text)
    runs=[]
    for shot,end in enumerate((390,150) if timing else (390,150,240)):
        rows=[r for r in events if int(r[1])==shot]
        require([int(r[2]) for r in rows]==list(range(30,end)),f'missing steps {shot}')
        m=np.array([[*r[:3],*(v for xyz in r[3:6] for v in xyz.split(',')),*r[6:-2]] for r in rows],float)
        runs.append(m)
        require(np.isfinite(m).all() and np.all(m[:,-1]==int(new)),'trim visibility')
        _,_,step,x,y,z,ex,ey,ez,vx,vy,vz,floor,gust,slow,phase,trim=m.T
        def goal(i):
            return rows[i-30][-2]
        def hint(i):
            return rows[i-30][-1]
        if shot==0:
            require(np.array_equal(step[gust>0],np.arange(36,104)) and floor[74] and
                    abs(y[74]+3162)<3 and '乘风上廊' in hint(30),'flight landing')
            crossing=(step>=204)&(step<234)
            require(np.array_equal(step[(floor==0)&(step>=104)],np.arange(204,234))
                    and -2460<=x[172]<-2210 and x[204]>-1915 and z[crossing].max()>1110
                    and np.all(np.abs(y[crossing]+3500)<305) and vx[172]>565,'missed gap')
            require('开启南侧机关' in hint(340) and np.all(phase==(step>=354))
                    and '北钟楼' in goal(355),'switch')
            if new:
                require(not hint(36) and '按 A 移到廊心' in goal(104) and '按住 W 助跑' in goal(150)
                        and '现在按空格' not in goal(198) and '现在按空格' in goal(199)
                        and '现在按空格' in goal(202) and '越过断口' in goal(215)
                        and '按 W' in goal(234) and '按 E' in goal(340),'jump instructions')
                for r in rows:
                    mtr=re.fullmatch(r'南机关 ([.\d]+) m  ·  按 [WASD+]+',r[-2])
                    if mtr:
                        ax,ay,_=map(float,r[3].split(','))
                        require(abs(np.hypot(300-ax,3500+ay)/100.-float(mtr[1]))<.051,'switch distance')
            else:
                require('沿屋面助跑跳跃' in goal(104) and goal(104)==goal(340),'baseline')
        if shot==1:
            require(np.ptp(ex)>200 and np.ptp(ez)>70,'close camera')
        if shot==2:
            require(slow[70] and z[186]<250 and floor[186] and x[-1]<-4100
                    and floor[-1] and not phase.any(),'Ctrl walk-off or R return')
            if new:
                require('松开 Ctrl' in goal(100) and '按 S 退回' in goal(150)
                        and all('按 R' in goal(i) for i in range(179,218))
                        and '按 R' not in goal(220),'missed jump recovery')
    if not timing:
        require('JC_GUOSUN_END steps=780' in text,'incomplete')
    return runs,text


def views(base):
    pairs=[route(base,s)[0] for s in ('before','after')]
    for a,b in zip(*pairs):
        require(np.allclose(a[:,1:-1],b[:,1:-1],atol=.05,rtol=0),'camera or trajectory mismatch')
    def frame(name,i):
        with Image.open(base/name/'Saved/Guosun'/f'Guosun_{i:04d}.png') as img:
            require(img.size==(1280,800),'resolution')
            return np.array(img.convert('RGB'),np.int16)
    for name in ('before','after'):
        files=(base/name/'Saved/Guosun').glob('Guosun_*.png')
        require(sorted(p.name for p in files)==[f'Guosun_{i:04d}.png' for i in range(345)],'frame count')
    for label,start in [('land',44),('run',73),('jump',89),('close',211),('return',340)]:
        diffs=[]
        for i in range(start,min(start+6,345)):
            diff=np.abs(frame('after',i)-frame('before',i)).max(axis=2)
            diffs.append(np.count_nonzero(diff[145:602,20:1260]>18))
        px=np.median(diffs)
        print(label,'changed pixels',px)
        if label=='return':
            require(px<800,'unexpected difference at checkpoint')
        else:
            require(px>200,'missing timber trim: '+label)
    print('PASS matching views, flight, jump, south switch and recovery')


def timings(base):
    from yuyin_check import read_capture
    reference=None
    print('GPU median / P95 / actor median in ms, alignment, jump, close')
    for name in ('Base01','New02','New03','Base04'):
        paths,text=route(base,name,True)
        require('Tracing Screenshot' not in text,'profiling with screenshots')
        cols,rows=read_capture(text,user_dir=base/name,expected_frames=550)
        eyes=[]
        result=[]
        for path in (paths[0][74:146],paths[0][146:218],paths[1][10:82]):
            frames=[rows[int(i)] for i in path[:,0]]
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
        print('PASS flight, running jump, E switch, Ctrl and R recovery')
    else:
        (views if args.mode=='views' else timings)(args.base)

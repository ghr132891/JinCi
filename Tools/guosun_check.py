"""Match E flight, dynamic takeoff cues, jump, switch and a failed jump on the south roof."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image
from check_playtest import require,inspect_west

RUN=re.compile(r'\[\s*(\d+)\]LogTemp: Display: JC_GUOSUN_RUN shot=(\d) step=(\d+) '
               r'p=([-.,\d]+) eye=([-.,\d]+) v=([-.,\d]+) floor=(\d) gust=(\d) quiet=(\d) '
               r'phase=(\d) trim=(\d) goal=(.*?) hint=([^\r\n]*)')


def route(base,name,timing=False,*,langbai=False,record_drift=False):
    changed=name in ('after','keys','drift') or name.startswith('New')
    new=langbai or changed
    legacy=langbai and name=='legacy'
    text=(base/f'{name}.log').read_text(errors='replace')
    require('LogExit: Exiting.' in text and '-JinCiGuosunStudy' in text and
            not re.search('JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|JC_SAVE |JC_LOAD ',text),name)
    require(('-JinCiOldGuosun' in text)!=new and
            ('-JinCiGuosunTiming' in text)==(timing or (not record_drift and name in ('keys','legacy','drift'))),'variant')
    require(('-JinCiLangbaiStudy' in text)==langbai,'wrong study')
    fine='-JinCiXizhenStudy' in text
    side='-JinCiZhenyeStudy' in text
    edge='-JinCiLiangkouStudy' in text
    if edge:
        require(side and '-JinCiLianyingStudy' in text and ('-JinCiOldLiangkou' in text)!=changed,
                'landing comparison')
        require(text.count('JC_WANGSHUI beams=6 boards=80 wood=6012 metal=15312 sections=2 invalid=0 collision=0')==1,
                'base landing geometry')
        trim=re.findall(r'JC_LIANGKOU tenons=3 wood=(\d+) metal=(\d+) outside=0 invalid=0 sections=2 collision=0 cast=1',text)
        require(text.count('JC_LIANGKOU ')==int(changed) and trim==([('1992','1692')] if changed else []),
                'landing fascia or clearance')
    if side:
        ripple='-JinCiLianyingStudy' in text
        if ripple:
            require(('-JinCiOldLianying' in text)!=(changed or edge) and
                    re.findall(r'JC_LIANYING pair=(\d)',text)==(['1'] if changed or edge else []) and
                    text.count('JC_BIWEN pair=1')==1,'wrong reflection pair')
        require(fine and langbai and '-JinCiOldXizhen' not in text and
                ('-JinCiOldZhenye' in text)!=(changed or ripple),'wrong spray variant')
        mat='M_Zhenye' if changed or ripple else 'M_BaixiTips'
        require(text.count(f'JC_LANGBAI mesh=SM_Xizhen_0_0 tips={mat} ')==1,'missing spray material')
    elif fine:
        require(langbai and ('-JinCiOldXizhen' in text)==(not changed),'wrong near grove control')
        first='Xizhen' if changed else 'Langbai'
        require(text.count(f'JC_LANGBAI mesh=SM_{first}_0_0 ')==1,'near crown fallback')
    if langbai:
        require(('-JinCiLangbaiDrift' in text)==(name in ('legacy','drift')) and
                ('-JinCiOldLangbai' in text.split())==legacy and
                ('-JinCiOldLangbaiTrees' in text)==(not changed and not legacy and not fine),'wind or grove variant')
        inspect_west(name,text,cezhi=True)
        require(('JC_LANGBAI mesh=' in text)==(changed or fine),'crown replacement')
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
            landing=-3514 if langbai and not legacy else -3162
            require(np.array_equal(step[gust>0],np.arange(36,104)) and floor[74] and
                    abs(y[74]-landing)<3 and '乘风上廊' in hint(30),'flight landing')
            if langbai:
                require(np.ptp(y[74:122])<.1,'unexpected strafe')
                angle=np.degrees(np.arctan2(vy[155],vx[155]))
                require(abs(angle-(3 if name in ('legacy','drift') else 0))<.05,'drift input')
            if legacy:
                require(not phase.any() and z[204]<300 and '深水' in hint(340)
                        and '按 A 移到廊心' in goal(104),'legacy ledge reproduction')
                continue
            crossing=(step>=204)&(step<234)
            require(np.array_equal(step[(floor==0)&(step>=104)],np.arange(204,234))
                    and -2460<=x[172]<-2210 and x[204]>-1915 and z[crossing].max()>1110
                    and np.all(np.abs(y[crossing]+3500)<305) and vx[172]>565,'missed gap')
            require('开启南侧机关' in hint(340) and np.all(phase==(step>=354))
                    and '北钟楼' in goal(355),'switch')
            if new:
                first='按住 W 助跑' if langbai else '按 A 移到廊心'
                require(not hint(36) and first in goal(104) and '按住 W 助跑' in goal(150)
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
        require(f'JC_GUOSUN_END steps={1560 if edge else 1470 if side else 1110 if fine else 780}' in text,'incomplete')
    return runs,text


def wind_drift(base):
    runs=[]
    for name in ('legacy','drift'):
        paths,_=route(base,name,langbai=True,record_drift=True)
        runs.append(paths[0])
        for i in range(180):
            f=base/name/'Saved/Guosun'/f'Guosun_{i:04d}.png'
            with Image.open(f) as img:
                require(img.size==(1280,800),'drift resolution')
                img.verify()
    a,b=runs
    require(np.allclose(a[:6,1:12],b[:6,1:12],atol=.05,rtol=0),'different starts')
    # Once the flight ends the same input should create identical horizontal
    # velocity up until the old path goes off the edge of the continuation.
    require(np.allclose(a[75:149,9:11],b[75:149,9:11],atol=.05,rtol=0),'different run input')
    print('PASS matched 3 degree input, original fall and new crossing')


def views(base,*,langbai=False):
    pairs=[route(base,s,langbai=langbai)[0] for s in ('before','after')]
    for a,b in zip(*pairs):
        require(np.allclose(a[:,1:-1],b[:,1:-1],atol=.05,rtol=0),'camera or trajectory mismatch')
    def frame(name,i):
        with Image.open(base/name/'Saved/Guosun'/f'Guosun_{i:04d}.png') as img:
            require(img.size==(1280,800),'resolution')
            return np.array(img.convert('RGB'),np.int16)
    for name in ('before','after'):
        files=(base/name/'Saved/Guosun').glob('Guosun_*.png')
        require(sorted(p.name for p in files)==[f'Guosun_{i:04d}.png' for i in range(345)],'frame count')
    if langbai:
        # From touchdown through the far side, check for a branch crossing the
        # runner or filling the pond side of the view. Ignore the HUD.
        changed=[]
        for i in range(44,113):
            delta=np.abs(frame('after',i)-frame('before',i)).max(axis=2)>18
            changed.append([delta[370:715,410:600].mean(),delta[168:605,830:1200].mean()])
        peaks=np.max(changed,axis=0)
        print('max changed fraction in player and pond windows',peaks.round(5))
        require(max(peaks)<.035,'check for crown obstruction on the run')
    for label,start in [('land',44),('run',73),('jump',89),('close',211),('return',340)]:
        diffs=[]
        for i in range(start,min(start+6,345)):
            diff=np.abs(frame('after',i)-frame('before',i)).max(axis=2)
            patch=diff[145:602,20:1260]
            if langbai and label!='close':
                patch=diff[130:525,:400]
            diffs.append(np.count_nonzero(patch>18))
        px=np.median(diffs)
        print(label,'changed pixels',px)
        if label=='return':
            require(px<800,'unexpected difference at checkpoint')
        else:
            require(px>(1000 if langbai else 200),('missing cypress: ' if langbai else 'missing timber trim: ')+label)
    print('PASS matching views, flight, jump, south switch and recovery')


def timings(base,*,langbai=False):
    from yuyin_check import read_capture
    reference=None
    print('GPU median / P95 / actor median in ms, alignment, jump, close')
    for name in ('Base01','New02','New03','Base04'):
        paths,text=route(base,name,True,langbai=langbai)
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
    p.add_argument('mode',choices=('keys','views','timing','drift'))
    p.add_argument('--langbai',action='store_true')
    args=p.parse_args()
    if args.mode=='drift':
        require(args.langbai,'drift requires --langbai')
        wind_drift(args.base)
    elif args.mode=='keys':
        route(args.base,'keys',langbai=args.langbai)
        if args.langbai:
            for name in ('legacy','drift'):
                route(args.base,name,langbai=True)
            print('PASS 3 degree drift: old bank fall reproduced, new switch reached')
        print('PASS flight, running jump, E switch, Ctrl and R recovery')
    else:
        (views if args.mode=='views' else timings)(args.base,langbai=args.langbai)

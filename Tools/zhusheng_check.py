"""Recheck north tower casting, two independently released seals and live controls."""
from pathlib import Path
import argparse
import re
import numpy as np
from PIL import Image
from check_playtest import require

RUN=re.compile(r'\[\s*(\d+)\]LogTemp: Display: JC_ZHUSHENG_RUN shot=(\d) step=(\d+) '
               r'p=([-.,\d]+) eye=([-.,\d]+) yaw=([-.\d]+) floor=(\d) phase=(\d) wheel=(\d) '
               r'mist=(\d+),(\d+) hp=(\d+) lock=(-?\d+) goal=(.*?) hint=(.*?) msg=([^\r\n]*)')


def route(base,name,timed=False,*,tingzhen=False,keep_columns=False):
    current=keep_columns or name in ('after','keys') or name.startswith('New')
    new=current or tingzhen
    text=(base/f'{name}.log').read_text(errors='replace')
    require('LogExit: Exiting.' in text and '-JinCiZhushengStudy' in text and
            not re.search('JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|JC_SAVE |JC_LOAD ',text),name)
    require(('-JinCiOldZhusheng' in text)!=new and
            ('-JinCiZhushengTiming' in text)==(timed or name=='keys'),'variant')
    require(text.count('JC_ZHUSHENG metal=M_Fengsui bell=24064 wheel=2432 collision=0/0')==int(new),
            'metal casting')
    require(('-JinCiTingzhenStudy' in text)==tingzhen,'study')
    if tingzhen:
        require(('-JinCiOldTingzhen' in text)!=current,'column variant')
        require(text.count('JC_TINGZHEN posts=4 leaves=72 triangles=23776 dashes=80 collision=0/0')==int(current),
                'stone or boundary registration')
        rings=re.findall(r'JC_TINGZHEN_RUN step=([0-9]+) warn=(.) reach=(.) first=(-?[0-9]) full=(.) dash=(.) lock=(-?[0-9])',text)
        # The exit tick can still call Pose after the last recorded input.
        if rings and rings[-1][0]=='1230':
            rings.pop()
        require([int(r[0]) for r in rings]==list(range(300))+([] if timed else list(range(1070,1230))),'missing boundary samples')
        double=handoff=escaped=returned=False
        for row in rings:
            step,warn,reach,first,full,dash,lock=map(int,row)
            require((full|dash)==warn and full&dash==0,'lost or duplicated wave')
            hit=warn&reach
            require((first==-1 and not hit) or (first in (0,1) and hit&(1<<first)),'unsafe cue')
            if current:
                require(full==(1<<first if first>=0 else 0),'priority')
            else:
                require(full==warn and not dash,'original rings')
            if step>=1070:
                escaped |= bool(warn and not hit)
                returned |= escaped and bool(hit)
                continue
            if hit==3 and lock==1 and first==0:
                double=True
            if double and hit==2 and first==1:
                handoff=True
        require(timed or returned,'warning did not recover after leaving and entering')
        require(handoff,'lock target changed the first threat or no handoff')
    events=RUN.findall(text)
    paths=[]
    lengths=(300,300,150,170)+((150,160) if tingzhen else ())+((180,) if "-JinCiZhongbaiStudy" in text else ())
    for shot,end in enumerate((300,) if timed else lengths):
        rows=[r for r in events if int(r[1])==shot]
        require([int(r[2]) for r in rows]==list(range(30,end)),f'missing steps {shot}')
        m=np.array([[*r[:3],*(v for xyz in r[3:5] for v in xyz.split(',')),*r[5:-3]] for r in rows],float)
        paths.append(m)
        require(np.isfinite(m).all(),'nonfinite')
        _,_,step,x,y,z,ex,ey,ez,yaw,floor,phase,wheel,a,b,hp,lock=m.T
        require(np.array_equal(wheel,int(new)*((a==0)*1+2*(b==0))),'wrong wheel half')
        require(floor.all() and (z>980).all() and min(hp)>0,'unexpected fall or death')
        def goal(i):
            return rows[i-30][-3]
        def hint(i):
            return rows[i-30][-2]
        def msg(i):
            return rows[i-30][-1]
        if shot==0:
            require((phase==1).all() and y[0]<500 and y[-1]>3260 and lock[-1]==1,'tower entry or lock')
            require('JC_WAVE bell=0 result=2 life=100 mist=50' in text and
                    'JC_WAVE bell=1 result=2 life=100 mist=50' in text and
                    a[-1]==50 and b[-1]==25 and (hp==100).all(),'counter or seal strike changed')
            if new:
                require('阵卫尚缚 2/2' in goal(190) and '绞盘锁定' in msg(194),'missing lock feedback')
        if shot in (1,3):
            require((hp==100).all() and '解开阵卫' in hint(93) and '转动绞盘' not in hint(60),'quiet priority')
            require(np.array_equal(a==0,(step>=95) & (shot==1)) and
                    np.array_equal(b==0,step>=(156 if shot==1 else 95)),'unbind order')
            if new:
                require('2/2' in msg(60) and '1/2' in goal(96) and
                        ('右侧' if shot==1 else '左侧') in goal(96),'bearing')
                for i in range(95,156 if shot==1 else 147):
                    distance=np.hypot((510 if shot==1 else 90)-x[i-30],3400-y[i-30])
                    match=re.search(r'([0-9.]+) m',goal(i))
                    require(match and abs(float(match[1])*100-distance)<5.1,'range')
        if shot==1:
            require('解开阵卫' in hint(154) and '转动绞盘' in hint(188) and
                    np.array_equal(phase,np.where(step<189,1,np.where(step<295,2,3))),'winch gate or drain')
            if new:
                require('水轮已合' in goal(159),'completed wheel')
        if shot==2:
            require(np.ptp(ex)>400 and np.ptp(ez)>250,'casting camera path')
        if shot==3:
            require((phase==1).all() and y[-1]==-3500 and b[-1]==0 and a[-1]==100,'checkpoint lost seal')
            if new:
                retry='横桥已开  ·  按 W 去北钟楼' if 'JC_NANJIAN ready=1' in text else '64.2 m'
                require('尚缚 1/2' in msg(136) and retry in goal(163),'retry cue')
        if shot==5:
            require(np.allclose(y[-46:],2920.,atol=.01,rtol=0),'platform seam stop')
            require(all(('阵卫尚缚 2/2' if current else '北钟楼 0.0 m') in goal(i)
                        for i in range(114,160)),'seam handoff')
            require(np.hypot(210,3400-y.min())>320 and np.hypot(210,3400-y.max())<320 and (phase==1).all() and hp[-1]==80 and
                    'JC_WAVE bell=1 result=0 life=80 mist=100' in text,'reentry hit and escape')
        if shot==4:
            require(np.ptp(ex)>115 and np.ptp(ey)>210 and np.ptp(ez)>56,'foot camera')
    if not timed:
        require(f'JC_ZHUSHENG_END steps={sum(lengths)}' in text,'incomplete')
    return paths,text



def views(base,*,tingzhen=False):
    pairs=[route(base,s,tingzhen=tingzhen)[0] for s in ('before','after')]
    for a,b in zip(*pairs):
        require(np.allclose(a[:,1:12],b[:,1:12],atol=.05,rtol=0) and
                np.allclose(a[:,12 if tingzhen else 13:],b[:,12 if tingzhen else 13:],atol=.001,rtol=0),'camera, state or trajectory mismatch')
    def frame(name,i):
        with Image.open(base/name/'Saved/Zhusheng'/f'Zhusheng_{i:04d}.png') as img:
            require(img.size==(1280,800),'resolution')
            return np.array(img.convert('RGB'),np.int16)
    for name in ('before','after'):
        files=(base/name/'Saved/Zhusheng').glob('Zhusheng_*.png')
        require(sorted(p.name for p in files)==[f'Zhusheng_{i:04d}.png' for i in range(525 if tingzhen else 400)],'frame count')
    if tingzhen:
        for label,start in [('approach',53),('landing',68),('overlap',89),('foot',404),('relief',436),('outside',478),('reentry',486)]:
            diffs=[]
            for i in range(start,start+4):
                diff=np.abs(frame('after',i)-frame('before',i)).max(axis=2)
                diffs.append(np.count_nonzero(diff[146:676,:]>18))
            px=np.median(diffs)
            print(label,'changed pixels',px)
            require(px>(70000 if label in ('foot','relief') else 1500),'visual regression: '+label)
        print('PASS matched tower run, lock, echo, winch and close pass')
        return
    for label,start in [('entry',41),('tower',72),('combat',98),('first',174),('both',205),
                        ('bell',292),('lip',316),('other',368)]:
        diffs=[]
        for i in range(start,start+6):
            diff=np.abs(frame('after',i)-frame('before',i)).max(axis=2)
            diffs.append(np.count_nonzero(diff[:600,340:890]>18))
        px=np.median(diffs)
        print(label,'changed pixels',px)
        if label=='combat':
            require(px<600,'unexpected change inside the two attack rings')
        else:
            require(px>(100000 if label in ('bell','lip') else 1800),'missing detail: '+label)
    print('PASS matching route, lens, HP, seals and winch')


def timings(base,*,tingzhen=False,sample_route=route):
    from yuyin_check import read_capture
    reference=None
    print('GPU median / P95 / actor median in ms, approach, arrival, combat'+(', both waves' if tingzhen else ''))
    for name in ('Base01','New02','New03','Base04'):
        paths,text=sample_route(base,name,True,tingzhen=tingzhen)
        require('Tracing Screenshot' not in text,'profiling with screenshots')
        cols,rows=read_capture(text,user_dir=base/name,expected_frames=310)
        eyes=[]
        result=[]
        windows=[paths[0][10:82],paths[0][83:155],paths[0][183:255]]
        if tingzhen:
            steps=[int(i) for i in re.findall(r'JC_TINGZHEN_RUN step=([0-9]+) warn=3 reach=3 ',text)]
            require(len(steps)==22,'dual-wave timing window')
            windows.append(paths[0][np.isin(paths[0][:,2],steps)])
        for path in windows:
            frames=[rows[int(i)] for i in path[:,0]]
            eyes.extend([[float(r[cols.index('View/Pos'+axis)]) for axis in 'XYZ'] for r in frames])
            def read(label):
                values=np.array([float(r[cols.index(label)]) for r in frames])
                require(np.isfinite(values).all() and values.min()>0,label)
                return values
            gpu=read('GPUTime')
            result.extend([np.median(gpu),np.sort(gpu)[int(np.ceil(len(gpu)*.95))-1],np.median(read('Exclusive/GameThread/TickActors'))])
        if reference is None:
            reference=eyes
        require(np.allclose(eyes,reference,atol=.25,rtol=0),'view mismatch')
        print(name,*(round(float(v),3) for v in result))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path)
    p.add_argument('mode',choices=('keys','views','timing'))
    p.add_argument('--tingzhen',action='store_true')
    args=p.parse_args()
    if args.mode=='keys':
        route(args.base,'keys',tingzhen=args.tingzhen)
        print('PASS counter, stealth, directional hints, winch and checkpoint')
    else:
        (views if args.mode=='views' else timings)(args.base,tingzhen=args.tingzhen)

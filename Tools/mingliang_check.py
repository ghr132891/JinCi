"""Key input, physical handoff and before/after checks on the high crossing."""
from pathlib import Path
import argparse
import re
import numpy as np
from PIL import Image
from check_playtest import require

RUN=re.compile(r'\[\s*(\d+)\]LogTemp: Display: JC_MINGLIANG_RUN shot=(\d) step=(\d+) '
               r'p=([-.,\d]+) eye=([-.,\d]+) yaw=([-.\d]+) floor=(\d) phase=(\d) held=(\d) '
               r'deck=(\d) stripes=(\d) trim=(\d) wet=([.\d]+) bells=(\d) goal=(.*?) hint=([^\r\n]*)')


def route(base,name,timed=False):
    new=name in ('after','keys') or name.startswith('New')
    text=(base/f'{name}.log').read_text(errors='replace')
    require('LogExit: Exiting.' in text and '-JinCiMingliangStudy' in text and
            not re.search('JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|JC_SAVE |JC_LOAD ',text),name)
    require(('-JinCiOldMingliang' in text)!=new and
            ('-JinCiMingliangTiming' in text)==(timed or name=='keys'),'variant')
    require(text.count('JC_MINGLIANG boards=120 bells=10 tris=30896 timber=M_Carved bronze=M_Fengsui collision=0')==int(new),
            'mesh binding')
    events=RUN.findall(text)
    paths=[]
    for shot,end in enumerate((440,) if timed else (440,190,180,260)):
        rows=[r for r in events if int(r[1])==shot]
        require([int(r[2]) for r in rows]==list(range(30,end)),f'missing steps {shot}')
        m=np.array([[*r[:3],*(v for xyz in r[3:5] for v in xyz.split(',')),*r[5:-2]] for r in rows],float)
        paths.append(m)
        require(np.isfinite(m).all(),'nonfinite')
        _,_,step,x,y,z,ex,ey,ez,yaw,floor,phase,held,deck,stripes,trim,wet,bells=m.T
        deployed=(phase==1)|(phase==2)|(held==1)
        require(np.array_equal(deck,3*deployed) and np.array_equal(trim,int(new)*deployed)
                and np.array_equal(stripes,2*int(not new)*deployed),'collision or visible layer mismatch')
        def goal(i):
            return rows[i-30][-2]
        def hint(i):
            return rows[i-30][-1]
        if shot==0:
            require('开启南侧机关' in hint(35) and np.array_equal(phase,step>=36)
                    and floor.all() and (bells==2).all() and not wet.any()
                    and y[-1]>3250 and '解开两座阵卫' in goal(386),'switch and north arrival')
            if new:
                for i in range(36,386):
                    distance=re.fullmatch(r'北钟楼 ([\d.]+) m  ·  按 W',goal(i))
                    require(distance and abs(float(distance[1])-(2920.-y[i-30])*.01)<.051,f'wrong range {i}')
            else:
                require('解开两座阵卫' in goal(36),'baseline')
        if shot==1:
            require(np.all(phase==1) and x.max()>1150 and wet.max()>0 and not wet[-1]
                    and floor[-1] and y[-1]==-3500. and '深水' in hint(164),'missed edge or R')
            if new:
                require('按 D 回中' in goal(41) and '按 A 回中' in goal(59)
                        and '按 D 回中' in goal(69) and '按 W' in goal(98),'directional edge')
                require(all('按 R 回南台' in goal(i) for i in range(125,167))
                        and '64.2 m' in goal(179),'recovery')
        if shot==2:
            require(np.ptp(ey)>390 and np.ptp(ez)>450 and np.all(deck==3),'close camera')
        if shot==3:
            require('转动绞盘' in hint(35) and not bells.any() and floor.all() and np.min(z)>980,'winch')
            require(np.array_equal(phase,np.where(step<36,1,np.where(step<142,2,3)))
                    and np.array_equal(step[held>0],np.arange(142,209))
                    and y[178]<3035<=y[179] and y[-1]>3400,'handoff')
            if new:
                require(all('先回北台' in goal(i) for i in range(142,209))
                        and '离桥即收' not in goal(209),'handoff guidance')
    if not timed:
        require('JC_MINGLIANG_END steps=1070' in text and 'JC_BRIDGE retracted after exit' in text,'incomplete')
    return paths,text


def views(base):
    pairs=[route(base,s)[0] for s in ('before','after')]
    for a,b in zip(*pairs):
        require(np.allclose(a[:,1:14],b[:,1:14],atol=.05,rtol=0) and
                np.allclose(a[:,16:],b[:,16:],atol=.001,rtol=0),'camera, state or trajectory mismatch')
    def frame(name,i):
        with Image.open(base/name/'Saved/Mingliang'/f'Mingliang_{i:04d}.png') as img:
            require(img.size==(1280,800),'resolution')
            return np.array(img.convert('RGB'),np.int16)
    for name in ('before','after'):
        files=(base/name/'Saved/Mingliang').glob('Mingliang_*.png')
        require(sorted(p.name for p in files)==[f'Mingliang_{i:04d}.png' for i in range(475)],'frame count')
    for label,start in [('closed',0),('south',10),('centre',111),('north',164),('edge',216),
                        ('rim',294),('bell',347),('held',419),('retracted',464)]:
        diffs=[]
        for i in range(start,start+(3 if label=='closed' else 6)):
            diff=np.abs(frame('after',i)-frame('before',i)).max(axis=2)
            diffs.append(np.count_nonzero(diff[150:595,20:1260]>18))
        px=np.median(diffs)
        print(label,'changed pixels',px)
        if label in ('closed','retracted'):
            require(px<800,'unexpected difference without bridge')
        else:
            require(px>1000,'missing bridge detail: '+label)
    print('PASS matching views, movement, water, guards and retraction')


def timings(base):
    from yuyin_check import read_capture
    reference=None
    print('GPU median / P95 / actor median in ms, south, centre, north')
    for name in ('Base01','New02','New03','Base04'):
        paths,text=route(base,name,True)
        require('Tracing Screenshot' not in text,'profiling with screenshots')
        cols,rows=read_capture(text,user_dir=base/name,expected_frames=450)
        eyes=[]
        result=[]
        for path in (paths[0][20:92],paths[0][160:232],paths[0][275:347]):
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
        print('PASS switch, crossing, edge cues, fall recovery, winch and delayed retraction')
    else:
        (views if args.mode=='views' else timings)(args.base)

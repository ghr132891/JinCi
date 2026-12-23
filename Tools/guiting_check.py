"""Validate winch, retained deck, landing, checkpoint and return-eye boundaries."""
from pathlib import Path
import argparse
import re
import numpy as np
from PIL import Image
from check_playtest import require

RUN=re.compile(r'\[\s*(\d+)\]LogTemp: Display: JC_GUITING_RUN shot=(\d+) step=(\d+) '
               r'p=([-.,\d]+) eye=([-.,\d]+) yaw=([-.\d]+) floor=(\d) phase=(\d) held=(\d) '
               r'sign=(\d) mark=(\d) ride=(\d) rest=(\d) wet=([.\d]+) goal=(.*?) hint=([^\r\n]*)')


def route(base,name,timed=False,ebb=False):
    new=ebb or name in ('after','keys') or name.startswith('New')
    sweep=name=='keys'
    text=(base/f'{name}.log').read_text(errors='replace')
    require('LogExit: Exiting.' in text and '-JinCiGuitingStudy' in text and
            not re.search('JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|JC_SAVE |JC_LOAD ',text),name)
    require(('-JinCiOldGuiting' in text)!=new and ('-JinCiGuitingSweep' in text)==sweep and
            ('-JinCiGuitingTiming' in text)==(timed or sweep),'variant')
    require(text.count('JC_GUITING cast=14112 marks=3456 collision=0/0')==int(new),'return mesh')
    events=RUN.findall(text)
    paths=[]
    lengths=(280,150,190,420)+(130,)*int(sweep)*10
    for shot,end in enumerate((280,) if timed else lengths):
        rows=[r for r in events if int(r[1])==shot]
        require([int(r[2]) for r in rows]==list(range(30,end)),f'missing steps {shot}')
        m=np.array([[*r[:3],*(v for xyz in r[3:5] for v in xyz.split(',')),*r[5:-2]] for r in rows],float)
        paths.append(m)
        require(np.isfinite(m).all(),'nonfinite')
        _,_,step,x,y,z,ex,ey,ez,yaw,floor,phase,held,sign,mark,ride,rest,wet=m.T
        # Logged before Pose. The decoration for a water transition is
        # registered after this tick and must be visible on the next one.
        deployed=(phase==3)&(held==0)&new
        require(np.array_equal(sign,mark) and sign[0]==deployed[0] and
                np.array_equal(sign[1:],deployed[:-1]),f'visibility {shot}')
        require(not wet.any(),'wet timer above bridge')
        def goal(i):
            return rows[i-30][-2]
        def hint(i):
            return rows[i-30][-1]
        if shot in (0,2,3) or (shot==1 and ebb):
            require('转动绞盘' in hint(35) and np.array_equal(phase,np.where(step<36,1,np.where(step<142,2,3))),
                    'drain or duplicate winch event')
        if shot in (0,3):
            require(not held.any() and floor[:160].all(),'deck held at winch')
            if new:
                require('归风盘 4.3 m' in goal(142) and 'W+A' in goal(142)
                        and '顺风落至飞梁' in hint(190),'return path')
        if shot==1 and not ebb:
            require(np.ptp(ex)>300 and np.ptp(ez)>84 and (phase==3).all(),'dial lens')
        if shot==2:
            on_deck=(step>=142)&(y<3035.) if ebb else step>=142
            require(np.array_equal(held,on_deck) and floor.all() and '先回北台' in goal(151)
                    and not ride.any() and not hint(151),'early return on retained bridge')
        if shot==3:
            if new:
                require(np.array_equal(ride,(step>=193)&(step<250)) and max(z)>1050
                        and '顺风落向飞梁' in goal(212) and not hint(212),'flight or repeated E')
                require(abs(x[227])<2 and 1360<y[227]<1370 and floor[227] and
                        '莲心 13.6 m' in goal(257) and '按 W' in goal(257),'stone landing')
                require(rest[-47:].all() and not rest[:300].any() and 'JC_GUILIAN_REST' in text and
                        x[-1]==y[-1]==0 and floor[-1] and 94<z[-1]<125,'lotus checkpoint')
            else:
                require(not ride.any() and not rest.any() and x[-1]==-4200,'legacy R')
        if 4<=shot<12:
            require(np.array_equal(ride,(step>=36)&(step<93)) and abs(x[-1])<1 and
                    1360<y[-1]<1370 and floor[-1] and 90<z[-1]<95,f'edge landing {shot}')
        if shot==12:
            require(ride.any() and not ride[-1] and x[-1]==-4200 and floor[-1],'interrupt recovery')
        if shot==13:
            require(not ride.any() and not hint(35) and y[-1]==3330,'remote activation')
    if not timed:
        require(f'JC_GUITING_END steps={sum(lengths)}' in text,'incomplete')
    return paths,text


def views(base):
    pairs=[route(base,s)[0] for s in ('before','after')]
    for shot,(a,b) in enumerate(zip(*pairs)):
        end=163 if shot==3 else None
        require(np.allclose(a[:end,1:13],b[:end,1:13],atol=.05,rtol=0) and
                np.array_equal(a[:end,15:],b[:end,15:]),'pose, state or trajectory mismatch')
    def frame(name,i):
        with Image.open(base/name/'Saved/Guiting'/f'Guiting_{i:04d}.png') as img:
            require(img.size==(1280,800),'resolution')
            return np.array(img.convert('RGB'),np.int16)
    for name in ('before','after'):
        files=(base/name/'Saved/Guiting').glob('Guiting_*.png')
        require(sorted(p.name for p in files)==[f'Guiting_{i:04d}.png' for i in range(460)],'frame count')
    for label,start in [('high',8),('drain',38),('open',60),('step',79),('close',156),('held',247)]:
        diffs=[]
        for i in range(start,start+6):
            diff=np.abs(frame('after',i)-frame('before',i)).max(axis=2)
            diffs.append(np.count_nonzero(diff[144:601,:]>18))
        px=np.median(diffs)
        print(label,'changed pixels',px)
        if label in ('high','drain','held'):
            require(px<800,'unexpected return dial')
        else:
            require(px>900,'missing dial')
    print('PASS matched views through activation, flight and lotus checkpoint')


def timings(base,sample_route=route,*,local=False):
    from yuyin_check import read_capture,read_capture_file
    reference=None
    print('GPU median / P95 / actor median in ms, drain, approach, standing')
    for name in ('Base01','New02','New03','Base04'):
        paths,text=sample_route(base,name,True)
        require('Tracing Screenshot' not in text,'profiling with screenshots')
        if local:
            files=list((base/name/'Saved/Profiling/CSV').glob('Profile*.csv'))
            require(len(files)==1 and 'Writing CSV to file : '+str(files[0].resolve()) in text,
                    'wrong local capture')
            cols,rows=read_capture_file(files[0],290)
        else:
            cols,rows=read_capture(text,user_dir=base/name,expected_frames=290)
        eyes=[]
        result=[]
        for path in (paths[0][20:92],paths[0][114:178],paths[0][178:250]):
            frames=[rows[int(i)] for i in path[:,0]]
            eyes.extend([[float(r[cols.index('View/Pos'+axis)]) for axis in 'XYZ'] for r in frames])
            def read(label):
                values=np.array([float(r[cols.index(label)]) for r in frames])
                require(np.isfinite(values).all() and values.min()>0,label)
                return values
            gpu=read('GPUTime')
            result.extend([np.median(gpu),np.sort(gpu)[int(np.ceil(.95*len(gpu)))-1],np.median(read('Exclusive/GameThread/TickActors'))])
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
        print('PASS drain, retained deck, landing, checkpoint, boundary and interrupt')
    else:
        (views if args.mode=='views' else timings)(args.base)

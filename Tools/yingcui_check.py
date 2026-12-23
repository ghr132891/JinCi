"""Verify the gate under normal asynchronous compilation and isolated save shortcuts."""
import argparse
from pathlib import Path
import re

from check_playtest import require


def read(path):
    log=path.read_text(errors='replace')
    require('LoadMap(/Game/Maps/L_JinCi_Detail)' in log and 'LogExit: Exiting.' in log and
            '-UserDir=' in log and '-benchmark' in log and not re.search(
                r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|'
                r'AsyncStaticMeshCompilation=0|bAllowAsynchronousShaderCompiling=False',log),
            f'incomplete or overridden run {path}')
    return log


def books(root):
    write,resume=[read(root/'Books'/(phase+'.log')) for phase in ('Write','Resume')]
    def token(text):
        ids=set(re.findall(r'-JinCiArchive=([0-9a-fA-F-]{36})',text))
        require(len(ids)==1 and '-JinCiYingcuiBooks' in text and '-nullrhi' in text,'wrong fixture')
        return ids.pop()
    require(token(write)==token(resume),'unrelated save processes')
    require('JC_ARCHIVE Write keyboard=1 migrated=3 auto=2 manual=1' in write and
            'JC_ARCHIVE Resume keyboard=1 migrated=1,2,3 manual=1 auto=2 isolated=1 f9_after_manual=1' in resume,
            'incomplete archive transfer')
    require(re.findall(r'JC_YINGCUI_BOOK key=(F\d) empty=1',write)==['F8','F9'] and
            'JC_YINGCUI_BOOK key=F8 manual=1 restored=1' in resume and
            re.findall(r'JC_LOAD (\d+) floor=',resume)[:3]==['3','1','3'],'wrong shortcut or stale autosave')
    print('Empty F8/F9 preserved. E, manual F8, auto F9 restored 3, 1, 3.')


def image(path):
    import numpy as np
    from PIL import Image
    with Image.open(path) as picture:
        require(picture.size==(1400,850) and picture.format=='PNG',str(path))
        picture.verify()
    with Image.open(path) as picture:
        rgb=np.asarray(picture.convert('RGB'),dtype=np.int16)
    require(rgb.std()>8,'empty frame '+str(path))
    return rgb


def approach(root):
    log=read(root/'Ruler/log.txt')
    require('-JinCiYinchiKeys' in log and 'JC_YINCHI_END routes=6' in log and
            'JC_SAVE ' not in log and 'JC_LOAD ' not in log,'wrong ruler route')
    cases=((0,0,'W'),(90,0,'A'),(180,0,'S'),(270,0,'D'),(21,360,'A'),(-63,-360,'S+D'))
    for run,(angle,offset,key) in enumerate(cases):
        rows=re.findall(rf'JC_YINCHI_ROUTE run={run} step=(\d+) x=([-\d.]+) y=([-\d.]+) '
                        r'yaw=([-\d.]+) near=(\d) page=(\d) count=(\d) cue=([^\r\n]*)',log)
        require([int(r[0]) for r in rows]==list(range(32,240)),'incomplete gauge trace')
        start=rows[0]
        require(abs(float(start[1])+30400)<5 and abs(float(start[2])-offset)<5 and
                abs((float(start[3])-angle+180)%360-180)<1 and
                start[-1].endswith('按 '+key),'wrong entrance key '+key)
        require(any(-29500<float(r[1])< -29100 and abs(float(r[2]))<350 for r in rows),
                'missed gate')
        require(any('米' in r[-1] and '按 ' in r[-1] for r in rows),'no rubbing direction')
        require(any(r[4:7]==('1','0','0') and '拓下' in r[-1] for r in rows),'not in reach')
        counts=[int(r[6]) for r in rows]
        require(counts==sorted(counts) and counts[-1]==1 and counts[0]==0 and
                all(r[5]==r[6] for r in rows),'wrong or repeated page')
        keys=[r[-1].split('按 ')[-1] for r in rows if '按 ' in r[-1]]
        switches=sum(a!=b for a,b in zip(keys,keys[1:]))
        print('yaw',angle,'gate',key,'rubbing at step',rows[counts.index(1)][0],'changes',switches)
        require(switches<=(3 if not offset else 10),'unstable entrance cue')


def samples(folder):
    import numpy as np
    # The fixed transition camera still has a fade at age seven. Track the
    # same canopy, paving and lit lamp separately from the fully visible proof.
    readings=[]
    for i in (1,3,7,18):
        rgb=image(folder/'Saved/Yingcui'/f'Gate_{i:02d}.png')
        r,g,b=rgb[230:319,459:551].transpose(2,0,1)
        road=abs(np.diff(rgb[450:550,650:920],axis=1)).mean(axis=2)
        lamp=rgb[366:465,109:223,0]
        readings.append((int(((g>r+6)&(g>b+4)).sum()),int((road>2).sum()),int((lamp>175).sum())))
    return readings


def replay(root,name,mode):
    folder=root/name
    log=read(folder/'log.txt')
    compare=mode in ('lead','gate')
    old='Base' in name and not compare
    require(('-JinCiOldYinchi' in log)==(compare and 'Base' in name),name+' wrong comparison')
    if compare:
        mode='timing' if mode=='lead' else 'views'
        require(('JC_YINCHI requested=' in log)==('New' in name),name+' wrong warmup')
        if 'New' in name:
            require('JC_YINCHI requested=5 completed=5' in log and 'JC_YINCHI finishes=5' in log,
                    name+' missing gate finishes')
        pose=float(re.search(r'JC_ENTRY pose_ms=([\d.]+) ready=1',log)[1])
        interval=float(re.search(r'JC_ENTRY tick=0 interval_ms=([\d.]+)',log)[1])
        print(name,'pose / after pose (ms)',pose,round(interval-pose,3))
    require(('-JinCiOldYingcui' in log)==old and '-JinCiChuguangProbe' in log and
            'JC_APPROACH ready=1 visit=0' in log and '-fps=30' in log and
            not re.search(r'JC_SAVE |JC_LOAD |: Warning: Failed to load /Game/',log),name+' wrong run')
    shots=re.findall(r'Tracing Screenshot "([^"]+)" taken with size: 1400 x 850',log)
    requests=re.findall(r'JC_YINGCUI paved=(\w+) court=(\w+) roadQueued=(\d) courtQueued=(\d) ms=([\d.]+)',log)
    require(len(requests)==int(not old),name+' unexpected road request')
    if not old:
        roads=set(re.findall(r'JC_LUSHI_ROAD strip=\d+ count=\d+ material=(\w+) collision=0',log))
        road='M_LushiRoad' if roads=={'M_LushiRoad'} else 'M_QingjieRoad'
        require(requests[0][:2]==(road,'M_JieyinCourt') and
                'JC_YINGCUI lamp=SM_Quandeng found=3 ' in log,name+' missing entry finishes')
    if mode=='title':
        import numpy as np
        seq=(3,9,18,33,61,126)
        require(shots==[f'Frame{i}' for i in seq] and 'JC_CHUYE menu=1 ' in log and
                '-JinCiCourt' not in log and '-JinCiEntryProbe' not in log,name+' wrong title')
        colours=[]
        for i in seq:
            rgb=image(folder/'Saved/Screenshots/MacEditor'/f'Frame{i}.png')
            colours.append(int((np.ptp(rgb[191:366,855:1300],axis=2)>40).sum()))
        print(name,requests,'sign colour',colours)
        require(min(colours[2:])>8000,'unpainted sign')
        return rgb
    require('-JinCiEntryProbe' in log and '-JinCiYingcuiStudy' in log and
            'JC_BENCH point=court pitch=-10 yaw=0 input=0 save=0' in log and
            'ready=1 x=-30400 y=0' in log and ('JC_CHUYE menu=0 ' in log)!=old and
            ('-JinCiYingcuiTime' in log)==(mode=='timing'),name+' wrong approach')
    states=re.findall(r'JC_YINGCUI_VIEW age=(\d+) canopy=(\d) leaf=(\d) road=(\d) court=(\d) meshes=(\d+)',log)
    require([int(row[0]) for row in states]==list(range(22)),name+' incomplete material samples')
    if compare and not old and 'New' in name:
        require(states[0][1:5]==('1','1','1','1'),name+' unfinished gate at switch')
    ticks=re.findall(r'JC_ENTRY tick=(-?\d+) interval_ms=([\d.]+)',log)
    require([int(i) for i,_ in ticks]==list(range(-10,21)),name+' incomplete timings')
    print(name,requests,'first four intervals (ms)',[float(t) for _,t in ticks[10:14]],
          'age 7 status',states[7][1:])
    if mode=='timing':
        require(not shots and 'Tracing Screenshot' not in log,name+' screenshot during timing')
        if not old:
            require(states[0][1:3]==('1','1') and states[7][1:5]==('1','1','1','1'),
                    name+' late canopy or paving without capture')
        print(name,'21 update intervals (ms)',round(sum(float(t) for _,t in ticks[10:]),3))
        return
    require(shots==['Gate_01','Gate_03','Gate_07','Gate_18'],name+' wrong frames')
    counts=samples(folder)
    print(name,'canopy / road / lamp',counts)
    if not old:
        require(counts[2][0]>800 and counts[2][1]>2200,name+' missing detail at age seven')
        require(counts[3][0]>1400 and counts[3][1]>5500 and counts[3][2]>75,name+' incomplete gate')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('mode',choices=('views','timing','title','books','lead','gate','ruler'))
    args=parser.parse_args()
    if args.mode=='ruler':
        approach(args.root)
    elif args.mode=='books':
        books(args.root)
    elif args.mode=='title':
        a,b=[replay(args.root,name,'title') for name in ('TitleBase01','TitleNew01')]
        require(abs(a-b).mean()<6,'title camera or settled appearance changed')
    else:
        prefix='Time' if args.mode in ('timing','lead') else 'Gate'
        for suffix in ('Base01','New01','New02','Base02'):
            replay(args.root,prefix+suffix,args.mode)
    print('PASS',args.mode)

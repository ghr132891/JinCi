"""West stair sedges and the return from the north coping to the wind dial."""
import argparse
from pathlib import Path
import re

import numpy as np

import biwen_check as bank
from check_playtest import require
from chengfang_check import sky as court_sky

landing=bank.stone.ground.post.water.landing
release='已离开水边  ·  松开移动键'


def edition(log,old):
    bank.edition(log,False)
    require('-JinCiShupuStudy' in log and ('-JinCiOldShupu' in log)==old,'sedge variant')


def sky(log,old):
    # Both runs use the new sedges. Only the courtyard sky path changes.
    edition(log,False)
    court_sky(log,old)
    states=re.findall(r'JC_CHUGUANG frame=(\d+) sky=(\d) shaders=(\d) textures=(\d) meshes=(\d)',log)
    frames=[int(row[0]) for row in states]
    require('-JinCiChuguangProbe' in log and frames and frames[0]==1 and
            frames==sorted(set(frames)) and frames[-1]<320,'sky probe interval')
    print('sky live' if old else 'sky filtered',states)


def profile(base,check):
    bank.profile(base,check=check)
    for name in ('Base01','New02','New03','Base04'):
        capture,=(base/name/'Saved/Profiling/CSV').glob('Profile*.csv')
        fields,rows=bank.read_capture_file(capture,480)
        columns=('FrameTime','RenderThreadTime','GPUTime','RenderTargetPool/PeakUsedMB')
        indices={k:fields.index(k) for k in columns if k in fields}
        pool=indices.get('RenderTargetPool/PeakUsedMB')
        if pool is not None:
            high=[i for i in range(69,459) if float(rows[i][pool] or 0)>200.]
            print('pool above 200 MB',name,len(high),'frames',high[:16])
        for start,end in ((129,249),(339,459)):
            peak=max(range(start,end),key=lambda i:float(rows[i][indices['FrameTime']]))
            print('flight peak',name,start,peak,
                  ' '.join(f'{k}={float(rows[peak][j] or 0):.2f}' for k,j in indices.items()))


def surface(log,old):
    edition(log,old)
    bank.stone.ground.surface(log,False)


def keys(base):
    landing.socket.keys(base,check_wall=surface,
        check_bank=lambda log,old:landing.route(log,False),old_socket=False)


def run(log,old):
    goals=re.findall(r'JC_BIWEN_WALK step=\d+ [^\n]+ goal=\[(.*?)\]',log)
    require(len(goals)==280,'overshoot reference')
    print('overshoot',goals[245],goals[247],goals[252],goals[264])
    if old:
        require('按 D' in goals[245] and '按 S' in goals[247] and '按 A' in goals[252],
                'missing old reversal')
    else:
        require(all(g==release for g in goals[245:260]) and '按 A' in goals[264] and
                release not in goals[:245]+goals[260:],'brief or stale release when overshooting')
    rows=re.findall(r'JC_SHUPU_RUN step=(\d+) x=(\S+) y=(\S+) z=(\S+) wet=(\S+) '
                    r'floor=(\d) lift=(\d) gust=(\d) hint=\[(.*?)\] goal=\[(.*?)\]',log)
    require([int(r[0]) for r in rows]==list(range(350)),'missing return frames')
    path=np.asarray([r[1:8] for r in rows],float)
    x,y,z,wet,floor,lift,gust=path.T
    guide=[r[-1] for r in rows]
    print('north',x[118],y[211],z[344],guide[107],guide[118],rows[211][-2])
    require('按 D 远离水边' in rows[89][-2] and not wet.any() and floor[6:218].all() and
            -3385.<x[118]<-3305. and np.ptp(x[118:218])<.25 and
            abs(y[118]-560.)<.1 and -950.<y[211]<-730. and
            np.all(np.diff(y[128:211])<=.05),'bank run, stair collision or wet feet')
    require(not lift[:159].any() and lift[211] and '乘风' in rows[211][-2] and
            not gust[:218].any() and gust[225:253].all() and
            floor[344] and not gust[344] and abs(z[344]-992.15)<1.,'wind ride')
    if not old:
        require(all(g==release for g in guide[105:112]) and
                release not in guide[:105]+guide[112:] and
                all('按 S' in g for g in guide[112:129]),'release or next direction')
    return path


def passage(base):
    paths=[]
    def capture(log,old):
        edition(log,old)
        paths.append(run(log,old))
    names=bank.compare(base,check=capture,old_guide=False)
    require(np.allclose(*paths,atol=.06,rtol=0),'north return drift')
    names+=[f'Shupu_{i:03}' for i in (107,118,154,183,211,258,344)]
    for name,mask in bank.stone.ground.post.water.named_pairs(base,names):
        scene=int(mask[117:730,20:1260].sum())
        goal=int(mask[55:90,915:1242].sum())
        print(name,int(mask.sum()),scene,goal)
        if name in ('Shouyan_226','Shouyan_244','Biwen_309','Biwen_324'):
            require(scene>500,'missing sedges '+name)
        if name in ('Biwen_089','Shupu_183','Shupu_211'):
            require(scene>600,'missing sedges from the path '+name)
        if name in ('Biwen_252','Shupu_107'):
            require(goal>400,'missing release '+name)
        if name in ('Shupu_118','Shupu_211','Shupu_344'):
            require(goal<100,'unrelated cue '+name)
        if name in ('Shouyan_177','Shupu_344','Jiye_205'):
            require(scene<400,'unrelated view '+name)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','landing','profile','sky'))
    args=parser.parse_args()
    if args.mode in ('profile','sky'):
        profile(args.base,sky if args.mode=='sky' else edition)
    else:
        {'keys':keys,'landing':passage}[args.mode](args.base)
    print('PASS',args.mode)

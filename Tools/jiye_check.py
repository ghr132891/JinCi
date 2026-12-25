"""Windblown ground litter, unobstructed wind-dial guidance and approach."""
import argparse
from pathlib import Path
import re

import numpy as np

import bizhu_check as post
from check_playtest import require,wind_litter


def edition(log,old):
    post.edition(log,False)
    require('-JinCiJiyeStudy' in log and ('-JinCiOldJiye' in log)==old,'litter variant')
    count=wind_litter(log)
    require(count==(0 if old else 3504) and
            log.count(f'JC_GARDEN_ZONE zone=court batches=8 triangles={225130+count} ready=1')==1,
            'litter missing or changed batching')


def surface(log,old):
    edition(log,old)
    post.surface(log,False)


def keys(base):
    post.water.landing.socket.keys(base,check_wall=surface,
        check_bank=lambda log,old:post.water.landing.route(log,False),old_socket=False)


def walk(log):
    rows=re.findall(r'JC_JIYE_WALK step=(\d+) x=(\S+) y=(\S+) z=(\S+) wet=(\S+) floor=(\d) '
                    r'lift=(\d) gust=(\d) hint=\[(.*?)\]',log)
    require([int(r[0]) for r in rows]==list(range(220)),'walk samples')
    path=np.asarray([r[1:-1] for r in rows],dtype=float)
    x,y,z,wet,floor,lift,gust=path.T
    require(not wet.any() and floor[10:78].all() and (abs(y[:78]+1056.)<.1).all() and
            x[18]<-3640 and x[60]>-3380 and np.min(np.diff(x[18:60]))>-.1,'blocked by litter')
    distance=np.hypot(x+3210.,y+910.)
    require(np.array_equal(lift[10:80],distance[10:80]<=240.) and
            not lift[30] and not gust[:80].any() and lift[72],'early E or changed radius')
    require(np.ptp(x[60:80])<.1 and -3100.<x[72]<-3040. and
            all(('乘风上廊' in row[-1])==bool(lift[i]) for i,row in enumerate(rows[:80])),
            'unstable prompt or unsafe stop at the edge')
    require(gust[81:95].any() and not gust[205] and floor[205] and
            980.<z[205]<1005. and y[205]<-3300.,'south landing')
    print('walk',np.argmax(lift),np.argmax(gust),x[60],z[205],rows[72][-1])
    return path


def compare(base,*,check=edition):
    paths=[]
    def capture(log,old):
        check(log,old)
        paths.append((post.turn(log,False),walk(log)))
    names=post.water.compare_routes(base,capture)
    for left,right in zip(*paths):
        require(np.allclose(left,right,atol=.06,rtol=0),'turn or walk drift')
    names+=['Anbo_064','Anbo_117','EbbStone_029','EbbStone_040','EbbStone_051','EbbStone_145']
    names+=[f'Bizhu_{step:03}' for step in (60,70,80,112)]
    names+=[f'Jiye_{step:03}' for step in (14,37,72,205,251,285)]
    return names


def passage(base):
    for name,mask in post.water.named_pairs(base,compare(base)):
        scene=int(mask[120:730,40:1240].sum())
        cue=int(mask[45:116,902:1240].sum())
        print(name,int(mask.sum()),scene,cue)
        if name in ('Jiye_251','Jiye_285'):
            require(scene>800,'missing curled leaves on paving')
        if name in ('Jiye_014','Jiye_037','Socket_105'):
            require(scene>100 and cue<100,'ground or HUD on approach')
        if name=='Jiye_072':
            require(mask[606:643,535:736].sum()<100,'prompt changed')
        if name.startswith(('EbbStone_','Bend_')) or name=='Jiye_205':
            require(scene<500,'unrelated view changed '+name)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','landing','profile'))
    args=parser.parse_args()
    if args.mode=='profile':
        post.profile(args.base,check=edition,compare_turn=False)
    else:
        {'keys':keys,'landing':passage}[args.mode](args.base)
    print('PASS',args.mode)

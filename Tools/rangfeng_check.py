"""Check foreground silk, stationary turns and retreat from the lower wind dial."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

import jiye_check as ground
from check_playtest import require


def edition(log,old):
    ground.edition(log,False)
    require('-JinCiRangfengStudy' in log and ('-JinCiOldRangfeng' in log)==old,'silk variant')
    require(log.count('JC_FENGSUI site=0 triangles=26680 collision=0 material=M_Fengjin')==1 and
            log.count('JC_FENGSUI site=1 triangles=20800 collision=0 material=M_Fengjin')==1,
            'dial material binding')
    require(log.count('JC_RANGFENG_FINISH near=M_Rangfeng far=M_Fengjin')==int(not old),
            'foreground material')
    switches=re.findall(r'JC_RANGFENG_SWITCH near=(\d) bound=(\d)',log)
    require(all(int(near)==1-i%2 and bound=='1' for i,(near,bound) in enumerate(switches)),
            'material switch order or binding')
    require(not switches if old else len(switches)>=2,'west dial entry and exit')
    require('Failed to compile Material' not in log and 'Shader error' not in log,'silk shader')


def surface(log,old):
    edition(log,old)
    ground.surface(log,False)


def keys(base):
    ground.post.water.landing.socket.keys(base,check_wall=surface,
        check_bank=lambda log,old:ground.post.water.landing.route(log,False),old_socket=False)


def retreat(log,old):
    rows=re.findall(r'JC_RANGFENG step=(\d+) x=(\S+) y=(\S+) z=(\S+) yaw=(\S+) floor=(\d) '
                    r'lift=(\d) gust=(\d) light=(\d) focus=(\S+) wet=(\S+) hint=\[(.*?)\]',log)
    require([int(r[0]) for r in rows]==list(range(190)),'retreat samples')
    path=np.asarray([r[1:-1] for r in rows],float)
    x,y,z,yaw,floor,lift,gust,light,focus,wet=path.T
    require(not gust.any() and not wet.any() and floor[10:].all() and
            np.ptp(x[:128])<.05 and x[-1]<-3550. and np.ptp(y)<.05,'unsafe retreat')
    require(yaw.min()==-35. and yaw.max()==35. and abs(np.diff(yaw)).max()<=1.,
            'standing turn drift')
    require(np.array_equal(lift[5:],np.hypot(x[5:]+3210.,y[5:]+910.)<240.) and
            all(('乘风上廊' in row[-1])==bool(lift[i]) for i,row in enumerate(rows[5:],5)) and
            lift[128] and not lift[169],'exit or E prompt')
    # The route samples the previous draw state before UpdatePieces.
    require(np.array_equal(light[10:],lift[9:-1]),'stale ready light')
    require(np.allclose(focus[10:],0. if old else z[9:-1],atol=.05,rtol=0),'silk focus')
    print('exit',np.flatnonzero(np.diff(lift)<0)+1,'light',np.flatnonzero(np.diff(light)<0)+1)
    return np.delete(path,8,axis=1)


def crossing(base,name):
    # The shoulder camera places the stationary player left of center.
    # Count bright brass and green cloth inside the head and upper back.
    counts=[]
    for part in ('before','after'):
        with Image.open(base/part/'keys/Saved/Guiting'/(name+'.png')) as im:
            crop=np.asarray(im.convert('RGB'),dtype=np.int16)[428:546,473:539]
        r,g,b=crop.transpose(2,0,1)
        counts.append(int(((r>125)&(r>b+60)|(g>130)&(g>r+35)).sum()))
    print('head and shoulders',name,*counts)
    require(counts[0]>800 and counts[1]<counts[0]*.25,'cloth still covers player '+name)


def passage(base):
    paths=[]
    def capture(log,old):
        edition(log,old)
        paths.append(retreat(log,old))
    names=ground.compare(base,check=capture)
    require(np.allclose(*paths,rtol=0,atol=.06),'retreat changed')
    names+=[f'Rangfeng_{n:03}' for n in (17,33,45,55,65,80,105,126,144,183)]
    changes=[]
    for name,mask in ground.post.water.named_pairs(base,names):
        torso=int(mask[392:593,400:590].sum())
        outer=int(mask[115:710,785:1220].sum())
        print(name,int(mask.sum()),torso,outer)
        if name=='Jiye_072':
            require(torso>300 and outer<300 and mask[612:644,535:730].sum()<80,
                    'blocked shoulder or prompt')
        if name in ('Rangfeng_017','Rangfeng_033','Rangfeng_045','Rangfeng_055',
                    'Rangfeng_065','Rangfeng_105','Rangfeng_126'):
            crossing(base,name)
        if name.startswith('Rangfeng_'):
            changes.append(torso)
        # A heavy stall can leave the previous view in the captured frame.
        if name in ('Anbo_064','Nanxi_100','Jiye_205','Apron_309','EbbStone_145'):
            require(mask.sum()<400,'unrelated route '+name)
    require(sum(v>100 for v in changes)>=2,'no change through turn')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','landing','profile'))
    args=parser.parse_args()
    if args.mode=='profile':
        ground.post.profile(args.base,check=edition,compare_turn=False)
    else:
        {'keys':keys,'landing':passage}[args.mode](args.base)
    print('PASS',args.mode)

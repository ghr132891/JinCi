"""North-west fern geometry in both water states and keyboard retreat after drainage."""
import argparse
from pathlib import Path
import re

import fengzuo_check as socket
from fengzuo_check import weir,west
from check_playtest import require


def edition(log,old):
    socket.edition(log,False)
    weir.edition(log,False)
    require(('-JinCiOldXijue' in log)==old,'western fern variant')
    names=re.findall(r'JC_FENAN mesh=SM_Xijue(\d+) wet=1 cast=1 collision=0',log)
    require(names==([] if old else ['2','5']),'north-west pair')


def surface(log,old):
    edition(log,old)
    weir.surface(log,False)


def profile(log,old):
    edition(log,old)
    require('JC_XIYI_RUN step=' not in log and 'JC_FENGZUO_RUN step=' not in log,
            'unexpected second route after west profile')


def bank(log,old):
    path=weir.route(log,False)
    goals=dict((int(i),s) for i,s in re.findall(r'JC_XIYI_GOAL step=(\d+) goal=\[(.*?)\]',log))
    for start,key in ((420,'A'),(570,'D')):
        steps=path[(path[:,0]>=start+15)&(path[:,0]<start+150)]
        require(len(steps)==135,'dry leg')
        for step,x,*_ in steps:
            direction=('S+' if step>=start+81 else '')+key
            goal='过桥入殿    /    桥心可选支路' if old or x< -3080 else f'按 {direction} 回石道，再过桥入殿'
            require(goals[int(step)]==goal,'dry goal '+str(step))
        print('edge',start,goals[start+76],goals[start+90],goals[start+108])
    return path


def keys(base):
    socket.keys(base,check_wall=surface,check_bank=bank,old_socket=False)


def views(base):
    keys(base)
    for name,mask in west.pairs(base,extra=socket.EXTRA):
        plants=int(mask[140:715,310:1120].sum())
        cue=int(mask[55:120,890:1255].sum())
        print(name,int(mask.sum()),plants,cue)
        if name=='Joint_024':
            require(plants>5000,'fern close-up')
        if name in ('Joint_196','Joint_496'):
            require(plants>400,'missing fern in play at '+name)
        if name in ('Joint_496','Joint_510','Joint_646','Joint_660'):
            require(cue>350,'missing return cue at '+name)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','views','timing','profile'))
    args=parser.parse_args()
    if args.mode=='timing':
        west.timing(args.base,settled=True,check_surface=surface)
        west.high_water(args.base)
        west.waits(args.base)
    elif args.mode=='profile':
        west.measure(args.base,check_wall=profile,check_route=bank)
    else:
        {'keys':keys,'views':views}[args.mode](args.base)
    print('PASS',args.mode)

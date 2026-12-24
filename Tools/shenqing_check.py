"""Compare limestone wetting and off-axis approaches to the timber deck."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import require
from linying_check import check
from suimo_check import BANK, DECK, FLIGHT, FROTH, RAIL, deck, rail, surface, timing


TURN=[f'Turn_{side}_{i:03d}' for side in (2,3) for i in (125,145,151,187)]


def wall(log,old):
    surface(log,False)
    require('-JinCiShenqingStudy' in log and ('-JinCiOldShenqing' in log)==old,'variant')
    stone='M_ShuihenStone' if old else 'M_ShenqingStone'
    if '-JinCiPingshiStudy' in log and '-JinCiOldPingshi' not in log:
        require(not old,'planar top requires wall runoff')
        stone='M_PingshiStone'
    require(re.findall(r'JC_SHUIHEN stone=(\w+) dynamic=1',log)==[stone],'wall material')


def turn(log,side,old):
    events=re.findall(rf'JC_SHENQING_RUN side={side} step=(\d+) x=([-\d.]+) y=([-\d.]+) '
                      r'yaw=([-\d.]+) floor=(\d) phase=(\d) held=(\d) goal=\[(.*?)\]',log)
    require([int(e[0]) for e in events]==list(range(30,190)),'turn samples')
    state=np.array([r[:-1] for r in events],float)
    step,x,y,yaw,floor,phase,held=state.T
    def goal(i):
        return events[i-30][-1]
    sign=1 if side==2 else -1
    require(np.isfinite(state).all() and floor.all() and y.min()>2500. and y[-1]>3035.
            and np.max(abs(x-300.))<190.,'support')
    require(np.array_equal(phase,np.where(step<36,1,np.where(step<142,2,3))) and
            np.array_equal(held,(step>=142)&(y<3035.)),'held bridge')
    require(np.allclose(yaw[(step>=115)&(step<=146)],-90+18*sign,atol=.1) and
            np.allclose(yaw[step>=151],-90,atol=.1),'mouse input')
    target='对准北台' if old else '鼠标'+('左' if side==2 else '右')+'转回北台'
    require(all(target in goal(i) for i in range(115,147)) and
            '退水' in goal(125) and '离桥即收' in goal(145) and
            '按 S 先回北台' in goal(151) and '离桥即收' not in goal(187),'return direction')
    print('turn',side,goal(125),goal(145),goal(151),'end',x[-1],y[-1])
    return state


def keys(base,*,check_wall=wall,extra=None):
    series=[]
    for name in ('before','after'):
        old=name=='before'
        paths,log=check(base/name,'keys',piers=True)
        check_wall(log,old)
        paths.extend(rail(log,i,False) for i in (0,1))
        paths.extend(deck(log,i,False) for i in (0,1))
        paths.extend(turn(log,i,'-JinCiOldShenqing' in log) for i in (2,3))
        if extra:
            paths.append(extra(log,old))
        series.append(paths)
    a,b=series
    require(len(a)==len(b)==20+int(extra is not None),'route count')
    for x,y in zip(a,b):
        require(np.allclose(x[:,1:],y[:,1:],atol=.05,rtol=0),'route drift')


def views(base):
    keys(base)
    names=BANK+DECK+FLIGHT+FROTH+RAIL+TURN
    roots=[base/n/'keys/Saved/Guiting' for n in ('before','after')]
    for root in roots:
        require({p.stem for p in root.glob('*.png')}==set(names),'camera set')
    for name in names:
        pair=[]
        for root in roots:
            with Image.open(root/(name+'.png')) as im:
                require(im.size==(1280,800) and np.asarray(im.convert('L')).std()>8,'capture')
                pair.append(np.asarray(im.convert('RGB'),dtype=np.int16))
        mask=abs(pair[1]-pair[0]).max(axis=2)>10
        cue=int(mask[58:87,915:1210].sum())
        changed=int(mask.sum())
        print(name,changed,cue)
        if name in TURN:
            require((cue>125)==name.endswith(('_125','_145')),'direction panel')
        if name.startswith('Bank_1_') or name in FROTH:
            require(changed>600 and mask[:150].sum()<100,'shore pixels')
        if name=='Bank_1_147':
            require(changed>32000,'dry wall')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','views','timing'))
    args=parser.parse_args()
    if args.mode=='timing':
        timing(args.base,settled=True,check_surface=wall)
    else:
        (keys if args.mode=='keys' else views)(args.base)
    print('PASS',args.mode)

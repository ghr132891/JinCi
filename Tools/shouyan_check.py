"""Verify both stair returns through drawdown and on a second approach to the dial."""
import argparse
from pathlib import Path
import re

import numpy as np

import rangfeng_check as silk
from check_playtest import require

ground=silk.ground


def edition(log,old):
    silk.edition(log,False)
    stone='Jiaopu' if old else 'Shouyan'
    require('-JinCiShouyanStudy' in log and ('-JinCiOldShouyan' in log)==old,'stone variant')
    require(log.count(f'JC_JIAOPU stone=SM_{stone}Stone collision=0')==1 and
            log.count('JC_JIAOPU walk=SM_XiguangWalkways collision=0 aligned=100')==1,
            'stair returns or collision')


def surface(log,old):
    edition(log,old)
    ground.surface(log,False)


def keys(base):
    ground.post.water.landing.socket.keys(base,check_wall=surface,
        check_bank=lambda log,old:ground.post.water.landing.route(log,False),old_socket=False)


def again(log,previous,old):
    rows=re.findall(r'JC_SHOUYAN_WALK step=(\d+) x=(\S+) y=(\S+) z=(\S+) wet=(\S+) floor=(\d) '
                    r'lift=(\d) gust=(\d) light=(\d) hint=\[(.*?)\]',log)
    require([int(r[0]) for r in rows]==list(range(190)),'second approach samples')
    data=np.asarray([row[1:-1] for row in rows],float)
    x,y,z,wet,floor,lift,gust,light=data.T
    require(np.allclose(previous[-1,:3],data[0,:3],rtol=0,atol=.05) and
            not wet.any() and floor[:50].all() and np.ptp(y[:50])<.05 and x[44]-x[5]>280. and
            np.min(np.diff(x[:50]))>-.05,'discontinuity or blocked return')
    require(not lift[5] and lift[44] and not gust[:51].any() and
            np.array_equal(lift[:51],np.hypot(x[:51]+3210.,y[:51]+910.)<240.) and
            all(('乘风上廊' in row[-1])==bool(lift[i]) for i,row in enumerate(rows[:51])) and
            np.array_equal(light[1:51],lift[:50]),'second E or ready light')
    require(gust[52:65].any() and not gust[177] and not light[177] and floor[177] and
            980.<z[177]<1005. and y[177]<-3300.,'second landing')
    goals=re.findall(r'JC_SHOUYAN_WALK step=\d+ [^\n]+ goal=\[(.*?)\]',log)
    require(len(goals)==190,'return guide samples')
    entry=int(np.argmax(lift))
    require(5<entry<44,'return timing')
    if old:
        require('回到石道中间' in goals[9],'old cue')
    else:
        require(all(g=='按 W 靠近风盘，停步后乘风' for g in goals[:entry]) and
                all('靠近风盘' not in g for g in goals[entry:51]),'lane key or E handoff')
    print('guide',goals[9],goals[entry])
    print('return',x[0],x[44],np.argmax(lift),np.argmax(gust),z[177])
    return data


def tide(log):
    rows=re.findall(r'JC_SHOUYAN_TIDE step=(\d+) tide=(\S+) phase=(\d+)',log)
    require(len(rows)==160,'tide samples')
    step,level,phase=np.asarray(rows,dtype=float).T
    require(np.array_equal(step,np.arange(190,350)),'tide frame')
    t=np.clip((step-230)/105,0.,1.)
    require(np.allclose(level,125.-955.*t*t*(3.-2.*t),rtol=0,atol=.03) and
            (phase[:40]==1).all() and (phase[40:145]==2).all() and (phase[146:]==3).all(),
            'stair tide curve or winch phase')
    print('tide at returns',level[[36,54,107,151]])


def compare(base,*,check=edition,old_guide=True):
    paths=[]
    def capture(log,old):
        check(log,old)
        away=silk.retreat(log,False)
        paths.append((away,again(log,away,old and old_guide)))
        tide(log)
    names=ground.compare(base,check=capture)
    for a,b in zip(*paths):
        require(np.allclose(a,b,rtol=0,atol=.06),'round trip drift')
    names+=[f'Rangfeng_{n:03}' for n in (17,33,45,55,65,80,105,126,144,183)]
    names+=[f'Shouyan_{n:03}' for n in (9,21,44,68,177,226,244,297,341)]
    return names


def passage(base):
    for name,mask in ground.post.water.named_pairs(base,compare(base)):
        visible=int(mask[112:730,20:1260].sum())
        print(name,int(mask.sum()),visible)
        if name in ('Shouyan_226','Shouyan_244','Shouyan_297','Shouyan_341'):
            require(visible>5000,'missing stonework '+name)
        if name=='Shouyan_009':
            require(mask[270:383,1010:1130].sum()>400 and mask[52:100,911:1225].sum()>400,
                    'missing stair end or HUD cue')
        if name in ('Jiye_205','Shouyan_177'):
            require(visible<500,'landing camera '+name)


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

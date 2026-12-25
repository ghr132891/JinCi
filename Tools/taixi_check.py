"""Fixed south coping and a complete crossing from the winch to the south tower."""
import argparse
from pathlib import Path
import re

from PIL import Image
import numpy as np

from check_playtest import require,wind_litter
from shenqing_check import BANK, DECK, FLIGHT, FROTH, RAIL, TURN, keys as approach, wall
from suimo_check import timing


SOUTH=[f'South_{n:03d}' for n in (150,262,341,370,399,457)]


def plants(log,old):
    wall(log,False)
    require('-JinCiTaixiStudy' in log and ('-JinCiOldTaixi' in log)==old,'edition')
    require(re.findall(r'JC_TAIXI beds=(\d+) tris=(\d+) invalid=(\d+)',log)==
            ([] if old else [('16','4752','0')]),'coping geometry')
    count=220378 if old else 225130+wind_litter(log)
    require(log.count(f'JC_GARDEN_ZONE zone=court batches=8 triangles={count} ready=1')==1,
            'court geometry')


def cross(log,old):
    rows=re.findall(r'JC_TAIXI_RUN step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) '
                    r'floor=(\d) phase=(\d) held=(\d) rest=(\d) goal=\[(.*?)\]',log)
    require([int(r[0]) for r in rows]==list(range(30,470)),'south route samples')
    state=np.array([r[:-1] for r in rows],float)
    step,x,y,z,floor,phase,held,rest=state.T
    def goal(i):
        return rows[i-30][-1]
    walking=step<=410
    require(np.isfinite(state).all() and np.all(floor[walking]) and not rest.any() and
            np.all(abs(x[walking]-300.)<1.) and np.all(abs(z[walking]-992.)<2.),'footing')
    require(np.array_equal(phase,np.where(step<36,1,np.where(step<142,2,3))) and
            np.array_equal(held,(step>=142)&walking&(abs(y)<3035.)),'bridge release')
    require(y[0]>3400. and np.all(np.diff(y[(step>=55)&(step<=385)])<0.) and
            -3600.<y[step==399].item()<-3150.,'complete crossing')
    require('先回北台' in goal(150) and '先回南台' in goal(262) and
            '离桥即收' in goal(370),'platform direction')
    for row in rows:
        i=int(row[0])
        expected=not old and i<=410 and float(row[2])<=-3035.
        require(('按 R 回献殿' in row[-1])==expected,'south destination')
    require(np.all(abs(x[step>=420]+4200.)<1.) and np.all(abs(y[step>=420])<1.) and
            495.<z[-1]<515. and floor[-1],'return position')
    print('south',goal(370),goal(399),'release',int(step[held>0][-1])+1,'end',x[-1],y[-1],z[-1])
    return state


def keys(base):
    approach(base,check_wall=plants,extra=cross)


def views(base):
    keys(base)
    names=BANK+DECK+FLIGHT+FROTH+RAIL+TURN+SOUTH
    folders=[base/n/'keys/Saved/Guiting' for n in ('before','after')]
    for folder in folders:
        require({p.stem for p in folder.glob('*.png')}==set(names),'shot list')
    for name in names:
        frames=[]
        for folder in folders:
            with Image.open(folder/(name+'.png')) as im:
                require(im.size==(1280,800) and np.asarray(im.convert('L')).std()>8,'image')
                frames.append(np.asarray(im.convert('RGB'),dtype=np.int16))
        mask=abs(frames[0]-frames[1]).max(axis=2)>10
        cue=int(mask[58:87,915:1210].sum())
        count=int(mask.sum())
        print(name,count,cue)
        if name in SOUTH:
            require((cue>140)==(name=='South_399'),'tower guidance')
        if name.startswith('Bank_1_') or name in FROTH:
            require(mask[210:515].sum()>600 and mask[:170].sum()<80,'coping')
        if name=='Bank_1_147':
            require(mask[560:].sum()<500,'lower wall changed')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','views','timing'))
    args=parser.parse_args()
    if args.mode=='timing':
        timing(args.base,settled=True,check_surface=plants)
    else:
        (keys if args.mode=='keys' else views)(args.base)
    print('PASS',args.mode)

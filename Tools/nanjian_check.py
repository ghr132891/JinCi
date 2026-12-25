"""South seal from flooded approach through player input to the north tower."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import require
from guosun_check import route as roof
from shenqing_check import BANK, DECK, FLIGHT, FROTH, RAIL, TURN, keys as approach
from suimo_check import timing
from taixi_check import SOUTH, cross, plants


SEAL=[f'Seal_{n:03d}' for n in (25,65,80,105,280,478)]


def assembly(log,old):
    require(re.findall(r'JC_NANJIAN ready=(\d) plate=(\d+) amber=(\d+) jade=(\d+) invalid=(\d+) collision=(\d+)',log)
            ==([] if old else [('1','5632','576','240','0','0')]),'seal assembly')


def control(log,old):
    plants(log,False)
    require('-JinCiNanjianStudy' in log and ('-JinCiOldNanjian' in log)==old,'seal edition')
    assembly(log,old)


def north(log,old):
    rows=re.findall(r'JC_NANJIAN_RUN step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) floor=(\d) '
                    r'phase=(\d) use=(\d) visible=(\d) amber=(\d) jade=(\d) goal=\[(.*?)\]',log)
    require([int(row[0]) for row in rows]==list(range(500)),'northbound samples')
    state=np.array([r[:-1] for r in rows],float)
    step,x,y,z,floor,phase,use,visible,amber,jade=state.T
    require(np.isfinite(state).all() and floor[10:].all() and np.all(abs(x-300.)<1.) and
            np.all(abs(z[10:]-992.)<2.),'footing')
    require(y[25]<-3900 and -3740.<y[65]<-3600. and np.all(np.diff(y[136:458])>0.) and
            2920.<y[-1]<3100.,'floor traversal')
    opened=step>=71
    require(np.array_equal(phase,opened) and np.array_equal(use,(abs(y+3500.)<240.)&~opened),
            'E activation and repeat')
    require(np.all(visible==int(not old)) and np.array_equal(amber,~opened & (not old)) and
            np.array_equal(jade,opened & (not old)),'inlay states')
    for i,row in enumerate(rows):
        require(('按 E 开启南机关' in row[-1])==bool(use[i]),'switch prompt')
        require(('横桥已开' in row[-1])==(not old and opened[i] and y[i]<=-3035.),'bridge prompt')
    require('按 W' in rows[80][-1] and '北钟楼' in rows[280][-1] and
            '阵卫尚缚 2/2' in rows[-1][-1],'guard handoff')
    print('north',rows[65][-1],rows[80][-1],rows[-1][-1],'end',x[-1],y[-1],z[-1])
    return state[:,:7]


def keys(base):
    def both(log,old):
        return np.concatenate((cross(log,False)[:,:7],north(log,old)))
    approach(base,check_wall=control,extra=both)


def pairs(base,extra=()):
    names=BANK+DECK+FLIGHT+FROTH+RAIL+TURN+SOUTH+SEAL+list(extra)
    yield from named_pairs(base,names)


def named_pairs(base,names):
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
        yield name,mask


def views(base):
    keys(base)
    for name,mask in pairs(base):
        cue=int(mask[58:87,915:1210].sum())
        centre=int(mask[200:730,260:970].sum())
        print(name,int(mask.sum()),centre,cue)
        if name in ('Seal_065','Seal_105','South_399'):
            require(centre>5000,'seal visible')
        if name in SEAL:
            require((cue>140)==(name in ('Seal_080','Seal_105')),'opening feedback')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','views','timing','roof'))
    args=parser.parse_args()
    if args.mode=='roof':
        runs,log=roof(args.base,'keys',langbai=True)
        assembly(log,False)
        print('roof',len(runs),'runs',sum(len(rows) for rows in runs),'samples')
    elif args.mode=='timing':
        timing(args.base,settled=True,check_surface=control)
    else:
        (keys if args.mode=='keys' else views)(args.base)
    print('PASS',args.mode)

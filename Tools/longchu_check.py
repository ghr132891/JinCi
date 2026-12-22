"""Check the deck relief and both orders of using the pillar and sluice."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import require
from guilian_check import read, timing


def inspect(base,name):
    log=read(base,name,True)
    active=name not in ('before','Base01','Base04')
    require(('-JinCiOldLongchu' in log)!=active and 'JC_CYPRESS_CROWN mesh=SM_LingcuiSprays ' in log,
            'deck or canopy version')
    parts=re.findall(r'JC_LONGCHU base=(\d+) keys=(\d+) seal=(\d+) old=3 collision=0',log)
    require(len(parts)==log.count('JC_LONGCHU base=')==int(active),'fallback or collision')
    if active:
        body,locks,hub=map(int,parts[0])
        require((body,locks,hub)==(8728,144,948),'unexpected relief geometry')
    return log


def route(base,name):
    log=inspect(base,name)
    first=name=='valve'
    require(('-JinCiLongchuValve' in log)==first and 'JC_CHUISHOU_END frames=300 gallery=0' in log,
            'incomplete run or wrong input order')
    require(log.count('JC_SLUICE opened')==1 and 'JC_SAVE ' not in log,'valve or save isolation')
    rows=re.findall(r'JC_LONGCHU_RUN i=(\d+) x=([-.\d]+) y=([-.\d]+) z=([-.\d]+) floor=(\d) gallery=(\d) '
                    r'armed=(\d) sluice=(\d) turn=([-.\d]+) lit=(\d) goal=\[(.*?)\] prompt=\[(.*?)\]',log)
    require(len(rows)==300,'trace length')
    data=np.asarray([r[:-2] for r in rows],float)
    i,x,y,z,floor,gallery,armed,sluice,turn,lit=data.T
    start=251 if first else 46
    require(np.isfinite(data).all() and np.array_equal(i,np.arange(300)) and
            np.array_equal(gallery,i<6) and np.array_equal(armed,i>=start) and
            np.array_equal(sluice,i>=194),'incorrect transition')
    require(np.all(floor[20:]) and np.allclose(y[20:],2330,atol=1) and np.allclose(z[20:],1492,atol=1) and
            abs(x[40]-3387)<1 and abs(x[193]-3090)<55,'landing or valve')
    require(abs(x[-1]-(3387 if first else 2260))<90,'final position')
    records=re.findall(r'JC_LONGCHU_RECORD i=(\d+) solved=(\d) armed=(\d) sluice=(\d)',log)
    require(records==[(str(n),'1',str(int(n>=start)),str(int(n>=194))) for n in (38,65,201,288)],
            'incorrect saved flags')
    for n,text in ((1,'回东侧设柱台'),(38,'布置盘龙柱'),(193,'开启正门侧闸')):
        require(text in rows[n][-1],f'interaction at {n}')
    require('开启正门侧闸' not in rows[201][-1] and '布置盘龙柱' not in rows[start+7][-1],
            'duplicate action prompt')
    if name!='before':
        require(np.all(lit[20:]) and not np.any(lit[:6]) and np.all(turn[:start]==0) and
                np.all(np.diff(turn)>=0) and np.all(turn[start+22:]==1) and
                np.count_nonzero((turn>0)&(turn<1))>=16,'lock visibility or seal motion')
        require('侧闸' in rows[190][-2],'valve cue')
        if first:
            require('设柱台' in rows[240][-2] and '布置盘龙柱' in rows[240][-1],'pillar after valve')
        else:
            require('按 S' in rows[75][-2] and '按 W' in rows[211][-2],'return cue')
    print(name,'arm',start,'valve',194,'X',x[40],x[193],x[-1])
    return data[:,:8]


def views(base):
    a,b=[route(base,v) for v in ('before','after')]
    require(np.allclose(a,b,atol=.1,rtol=0),'route changed')
    dirs=[base/v/'Saved/Guilian' for v in ('before','after')]
    for folder in dirs:
        require(len(list(folder.glob('Guilian_*.png')))==300,'missing captures')
    for n in (2,28,45,56,74,95,138,151,182,193,215,248):
        images=[np.asarray(Image.open(folder/f'Guilian_{n:04d}.png').convert('RGB'),dtype=np.int16)
                for folder in dirs]
        require(all(im.shape==(800,1280,3) for im in images),'resolution')
        diff=np.abs(images[0]-images[1]).max(axis=2)
        changed=np.count_nonzero(diff[180:690]>16)
        print(n,'changed pixels',changed)
        if n in (28,56,74,95,138):
            require(changed>(44000 if n>=95 else 9000),'missing relief')
        if n in (182,193):
            # The old rotor was centred on the character's torso. Its new
            # location is left of the runner when facing the pillar.
            torso=np.count_nonzero(diff[444:593,437:563]>16)
            rail=np.count_nonzero(diff[420:725,:350]>16)
            require(torso>9000 and rail>35000,'wheel relocation not visible')
        if n in (2,248):
            require(diff[180:560].mean()<2,'unexpected change away from pillar')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=['views','keys','timing'])
    args=parser.parse_args()
    if args.mode=='timing':
        for name in ('Base01','New02','New03','Base04'):
            inspect(args.base,name)
        timing(args.base,keep_lotus=True,point='upper')
    elif args.mode=='keys':
        for name in ('keys','valve'):
            route(args.base,name)
    else:
        views(args.base)

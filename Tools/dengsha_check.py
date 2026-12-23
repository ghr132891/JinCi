"""Verify local lantern shading and both edges of the north gate return."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import inspect_dengsha, inspect_guihuan, inspect_mencai, inspect_mendao, require
from chiwen_check import view
from guihuan_check import replay
from tongxiu_check import pools


def check_gate(name,log):
    require('-JinCiDengshaStudy' in log, 'wrong study')
    inspect_guihuan(name,log)
    inspect_mendao(name,log)
    inspect_mencai(name,log)
    inspect_dengsha(name,log,active=not name.endswith('base'))


def rim(base,name):
    log=(base/(name+'.log')).read_text(errors='replace')
    check_gate(name,log)
    east = name.startswith('northeast')
    active = not name.endswith('base')
    require(all(s in log for s in ('-nullrhi','-JinCiDengshaRim','-JinCiGuihuanNorth',
            'JC_GUIHUAN_END frames=510 entered=1 clue=0','LogExit: Exiting.')) and
            ('-JinCiDengshaEast' in log)==east and not re.search(
            r'JC_FAIL|: Error:|Fatal error|Ensure condition failed|JC_SAVE |JC_LOAD |JC_LIANGQUAN_START ',log),
            'wrong side, clue or game state')
    steps = re.findall(r'JC_DENGSHA_RIM i=(\d+) x=([-.\d]+) goal=\[(.*?)\]',log)
    require([int(i) for i,_,_ in steps]==list(range(35)), 'missing approach frames')
    offsets = (np.array([float(x) for _,x,_ in steps])+9200.)*(1 if east else -1)
    cues = [goal for _,_,goal in steps]
    require(np.all(abs(offsets[:6]-321.)<.1),'wrong initial position')
    if active:
        key = 'A' if east else 'D'
        require(all(g=='回到院门石道  ·  按 '+key for g in cues[:16]) and
                all(g=='穿院门回石道  ·  按 W' for g in cues[16:]) and
                np.all(np.diff(offsets[7:16])<0.) and abs(offsets[-1]-167.55)<.2,'wrong correction')
    else:
        require(np.ptp(offsets)<.1 and '回到院门石道' not in cues[4], 'wrong control')
    rows = re.findall(r'JC_GUIHUAN_RUN i=(\d+) x=([-.\d]+) y=([-.\d]+) z=([-.\d]+) '
                      r'yaw=([-.\d]+) walk=(\d) ready=(\d) goal=\[(.*?)\]',log)
    require(len(rows)==510, 'missing transfer')
    i,x,y,z,yaw,walk,ready = np.array([r[:-1] for r in rows],float).T
    first=int(np.argmax(ready))
    goals=[r[-1] for r in rows]
    require(np.array_equal(i,np.arange(510)) and np.ptp(x[:340])<.1 and
            abs(x[0]+9200.-offsets[-1]*(1 if east else -1))<.2 and
            np.all(abs(yaw[:300]+90.)<.1) and np.all(np.diff(y[20:288])< -19.) and
            np.all(abs(y[300:471]-36.54)<.2) and np.ptp(z[:471])<12. and
            420<first<466 and np.array_equal(ready,(i>=first)&(i<471)) and
            np.array_equal(walk,i<471) and np.all(abs(x[471:]+4200.)<.1) and
            np.all(abs(y[471:])<.1) and 500<z[-1]<506,'blocked return or wrong E transfer')
    if active:
        require(all('按 W' in g for g in goals[:282]) and all('按 E' not in g for g in goals[:first])
                and all('按 E 入献殿' in g for g in goals[first:471]), 'wrong approach or premature E')
    print(name,cues[4],round(offsets[-1],2),'E',first,'landing',x[471],y[471],z[471])


def transfer(base,shots):
    if not shots:
        for name in ('northwestbase','northwest','northeastbase','northeast'):
            rim(base,name)
    names=('northbase','north','southbase','south') if shots else ('north','south','northside','southside')
    controls={}
    for name in names:
        data,log=replay(base,name)
        check_gate(name,log)
        require(('-nullrhi' in log)!=shots,'wrong renderer')
        if name.endswith('base'):
            controls[name[:-4]]=data[:,1:]
        elif shots:
            require(np.allclose(controls[name],data[:,1:],atol=.1,rtol=0),'changed route')
            compare(base,name)


def compare(base,side):
    pond = side=='pond'
    steps = (38,96,150,215,259,280,302,319,332,346,362,380,405,425,430,435,440,445,450,476,507,590) if pond else (
        32,100,*range(136,213,4),250,325,435,472)
    folder = 'Chixi' if pond else 'Guihuan'
    runs = ('before','after') if pond else (side+'base',side)
    for i in steps:
        a,b = [view(base/run/'Saved'/folder/f'Walk_{i:04d}.png') for run in runs]
        require(min(a.std(),b.std())>12, 'empty capture')
        mask = abs(a-b).mean(axis=2)>16
        count = int(mask.sum())
        old, new = [int((img[mask][:,0]>=250).sum()) for img in (a,b)]
        require(mask[350:].sum()<2500, f'{side} {i} lower frame changed')
        if not pond and i in (136,152,160,168,176,435) or pond and i==590:
            require(count>1700 and old>500 and new<old*.55, f'{side} {i} lantern highlights')
        if not pond and i==472:
            require(count<500,'unrelated change inside the hall')
        print(side,i,'pixels',count,'red>=250',old,new)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','views','pools','timing'))
    args=parser.parse_args()
    if args.mode in ('keys','views'):
        transfer(args.base,args.mode=='views')
    else:
        pools(args.base,args.mode=='timing',dengsha=True)
        if args.mode=='pools':
            compare(args.base,'pond')
    print('PASS',args.mode)

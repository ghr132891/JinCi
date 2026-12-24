"""Compare south bank soil, return wind guidance and visibility waits during drawdown."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import require
from guiting_check import RUN
from nanjian_check import pairs
from nanlan_check import (BAY, COVE, EAST, FOOT, LAGOON, LOAM, MOSS, PLANK, REED, ROOT, WALL,
                          high_water, lip, surface as pond)
from shenqing_check import keys as approach
from suimo_check import timing
from yuyin_check import read_capture_file


WINCH=[f'Winch_{i:03d}' for i in (60,104,139,147)]


def surface(log,old):
    pond(log,False)
    require('-JinCiTingdianStudy' in log and ('-JinCiOldTingdian' in log)==old,'edition')
    samples={int(row[2]):row for row in RUN.findall(log) if row[1]=='0'}
    for i in range(36,142):
        row=samples[i]
        cue='横桥将收' if old or i<101 else '归风盘在左前方'
        require(row[7:13]==('2','0','0','0','0','0') and row[-2].endswith(cue),
                f'winch {i} {row[-2]}')
    require('W+A' in samples[142][-2] and samples[147][9:11]==('1','1'),'return after drain')
    print('winch',samples[60][-2],samples[104][-2],samples[139][-2],samples[147][-2])


def keys(base):
    approach(base,check_wall=surface,extra=lambda log,old: lip(log,False))


def views(base):
    keys(base)
    for name,mask in pairs(base,extra=EAST+PLANK+COVE+BAY+REED+LOAM+FOOT+ROOT+MOSS+WALL+LAGOON+WINCH):
        cue=int(mask[54:94,900:1260].sum())
        print(name,int(mask.sum()),cue)
        if name in WINCH:
            require(cue>500 if name in WINCH[1:3] else cue<150,'wind hint on screen')
        if name in ('Lagoon_030','Bank_1_139'):
            require(mask[180:].sum()>500,'missing cushion')


def waits(base):
    for name in ('Base01','New02','New03','Base04'):
        log=(base/(name+'.log')).read_text(errors='replace')
        cols,rows=read_capture_file(next((base/name/'Saved/Profiling/CSV').glob('Profile*.csv')),530)
        ids=[cols.index(k) for k in ('FrameTime','GPUTime','Exclusive/RenderThread/EventWait/Visibility',
                                      'Exclusive/RenderThread/EventWait/Shadows')]
        # Align using the logged frame index, not the wall-clock time of a screenshot.
        events=[row for row in RUN.findall(log) if row[1]=='0' and 127<=int(row[2])<=151]
        require(len(events)==25 and all(int(s[0])==241+int(s[2]) for s in events),'frame alignment')
        data=np.array([[float(rows[int(s[0])][i]) for i in ids] for s in events])
        require(np.isfinite(data).all() and (data>=0).all(),'invalid wait sample')
        for row,metrics in zip(events,data):
            print('sample',name,row[0],row[2],row[7],row[9],*metrics.round(3))
        for j,label in ((0,'frame'),(2,'visibility')):
            i=data[:,j].argmax()
            print('peak',name,label,events[i][0],*data[i].round(3))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','views','timing'))
    args=parser.parse_args()
    if args.mode=='timing':
        timing(args.base,settled=True,check_surface=surface)
        high_water(args.base)
        waits(args.base)
    else:
        (keys if args.mode=='keys' else views)(args.base)
    print('PASS',args.mode)

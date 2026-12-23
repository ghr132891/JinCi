"""Verify the seven north cypresses on both bridge routes and lock both wardens."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import require
from nanjian_check import control, north, pairs
from shenqing_check import keys as approach
from suimo_check import timing
from taixi_check import cross
from zhongbai_check import check as bells
from zhusheng_check import RUN


def trees(log,old):
    control(log,False)
    require('-JinCiShushaoStudy' in log and ('-JinCiOldShushao' in log)==old,'tree variant')
    mesh='Zhongbai' if old else 'Shushao'
    require(re.findall(r'JC_ZHONGBAI mesh=(\w+) tips=M_BaixiTips cast=0 collision=0',log)
            ==[f'SM_{mesh}_1_1'],'north asset')
    require(log.count('JC_BAIXI tile=1_1 tips=M_BaixiTips shade=SM_BaixiShade_1_1 collision=0 old=0')==1,
            'shadow mesh')


def guard(base):
    paths,log=bells(base,'keys',shushao=True)
    events=RUN.findall(log)
    found=set()
    for row in events:
        i,step=int(row[1]),int(row[2])
        slot=int(row[-4])
        x,y,z=map(float,row[3].split(','))
        if i not in (0,6) or y<2920. or slot not in (0,1):
            continue
        # Design/02 defines +X as west. Slot 0 is at X=90, east of X=300.
        label=('东卫','西卫')[slot]
        dist=np.hypot(x-(90.+420.*slot),y-3400.)*.01
        require(f'{label} {dist:.1f} m' in row[-3],'locked target or distance')
        found.add(slot)
    require(found=={0,1} and len(paths)==7,'two targets and seven routes')
    print('guard',len(paths),'routes',sum(map(len,paths)),'samples')


def walk(log,old):
    state=north(log,False)
    events=re.findall(r'JC_SHUSHAO_RUN step=(\d+) lock=(-?\d+) gap=(-?\d+) life=(\d+)',log)
    require([int(r[0]) for r in events]==list(range(460,500)),'lock samples')
    goals=re.findall(r'JC_NANJIAN_RUN .*?goal=\[(.*?)\]',log)
    for i,lock,gap,hp in events:
        i=int(i)
        on=467<=i<486
        require((lock,gap,hp)==(('0','2','100') if on else ('-1','-1','100')),'F and health')
        cue='东卫 4.7 m' if on and not old else '绞盘锁定'
        require(cue in goals[i],'target feedback')
    print('lock',goals[478],'released',goals[486])
    return np.concatenate((cross(log,False)[:,:7],state))


def keys(base):
    approach(base,check_wall=trees,extra=walk)


def views(base):
    keys(base)
    for name,mask in pairs(base):
        canopy=int(mask[:340].sum())
        low=int(mask[530:].sum())
        hud=int(mask[58:87,915:1210].sum())
        print(name,int(mask.sum()),canopy,low,hud)
        if name in ('Seal_080','Seal_280','Seal_478'):
            require(canopy>800,'crown response')
        if name=='Seal_478':
            require(hud>150,'lock feedback')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','views','timing','guard'))
    args=parser.parse_args()
    if args.mode=='timing':
        timing(args.base,settled=True,check_surface=trees)
    else:
        {'keys':keys,'views':views,'guard':guard}[args.mode](args.base)
    print('PASS',args.mode)

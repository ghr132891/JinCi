"""Compare the shallow-water return wave, wind launch and bridge route."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import inspect_south_grass,require
from nanxi_check import compare_routes,landing,named_pairs,transitions


def check_pair(log,old):
    inspect_south_grass(log,False)
    require('-JinCiAnboStudy' in log and ('-JinCiOldAnbo' in log)==old,'water variant')
    require(re.findall(r'JC_ANBO pair=(\d+)',log)==([] if old else ['1']),'missing pool or wake')
    require('Failed to compile Material' not in log and 'Shader error' not in log,'shader failure')


def surface(log,old):
    landing.surface(log,False)
    check_pair(log,old)


def profile(log,old):
    landing.profile(log,False)
    check_pair(log,old)


def keys(base):
    landing.socket.keys(base,check_wall=surface,check_bank=lambda log,old:landing.route(log,False),
                        old_socket=False)


def drain(log,old):
    check_pair(log,old)
    rows=re.findall(r'JC_ANBO_DRAIN step=(\d+) tide=(\S+) phase=(\d+)',log)
    require(len(rows)==150,'incomplete drain')
    step,level,phase=np.asarray(rows,dtype=float).T
    require(np.array_equal(step,np.arange(150)),'missing drain frame')
    t=np.clip((step-30)/105,0.,1.)
    require(np.allclose(level,125.-955.*t*t*(3.-2.*t),rtol=0,atol=.03),'drain timing')
    require((phase[:30]==1).all() and (phase[30:135]==2).all() and
            (phase[136:]==3).all(),'winch or bridge did not advance')
    print('tide',level[[29,40,51,145]])


def passage(base):
    names=compare_routes(base,drain)
    names+=['Anbo_064','Anbo_117','EbbStone_029','EbbStone_040','EbbStone_051','EbbStone_145']
    water=[]
    for name,mask in named_pairs(base,names):
        scene=int(mask[130:760,50:1230].sum())
        hud=int(mask[45:116,902:1240].sum())
        print(name,int(mask.sum()),scene,hud)
        if name.startswith(('Nanxi_','Anbo_')) or name=='EbbStone_029':
            require(scene>5000,'unchanged high-water view '+name)
        if name in ('Socket_090','Socket_105','Socket_124'):
            require(scene>300 and hud<80,'wind approach or prompt '+name)
        if name in landing.BEND+landing.APRON or name in ('EbbStone_051','EbbStone_145'):
            require(scene<200 and hud<80,'unexpected dry bank or prompt change '+name)
        if name.startswith('EbbStone_'):
            # Above the bottom controls, on the side where the ebb stays in view.
            water.append(int(mask[510:735,:590].sum()))
    print('edge change',water)
    require(water[0]>3000 and 10<water[1]<water[0]*.25 and max(water[2:])<10,
            'return wave must recede with the water')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','landing','profile'))
    args=parser.parse_args()
    if args.mode=='profile':
        landing.west.measure(args.base,check_wall=profile,
                             check_route=lambda log,old:landing.fern.bank(log,False))
        transitions(args.base)
    else:
        {'keys':keys,'landing':passage}[args.mode](args.base)
    print('PASS',args.mode)

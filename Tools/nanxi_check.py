"""Paired south shelf, wind interaction and continuous bridge traversal."""
import argparse
from pathlib import Path

import numpy as np

from check_playtest import inspect_south_grass,require
from lanxi_check import landing,named_pairs,transitions


def surface(log,old):
    landing.surface(log,False)
    inspect_south_grass(log,old)


def profile(log,old):
    landing.profile(log,False)
    inspect_south_grass(log,old)


def keys(base):
    landing.socket.keys(base,check_wall=surface,check_bank=lambda log,old:landing.route(log,False),
                        old_socket=False)


def compare_routes(base,check=inspect_south_grass):
    paths=[]
    for part in ('before','after'):
        log=(base/part/'keys.log').read_text(errors='replace')
        require('-JinCiLanxiLanding' in log and 'JC_GUITING_END steps=2340' in log and
                'LogExit: Exiting.' in log and 'JC_FAIL' not in log and
                log.count('JC_LANXI_WARM held=150')==1,'south replay completion')
        landing.edition(log,False)
        landing.socket.edition(log,False)
        check(log,part=='before')
        paths.append(np.concatenate((landing.socket.route(log,False),
                                     landing.route(log,False,landing_only=True))))
    require(paths[0].shape==(815,7) and np.allclose(*paths,rtol=0,atol=.06),'south approach drift')
    return ['Nanxi_100','Nanxi_135']+landing.socket.SOCKET+landing.BEND+landing.APRON


def passage(base):
    names=compare_routes(base)
    for name,mask in named_pairs(base,names):
        scene=int(mask[130:690,50:1230].sum())
        hud=int(mask[45:116,902:1240].sum())
        print(name,int(mask.sum()),scene,hud)
        if name.startswith('Nanxi_'):
            require(scene>3500,'south closeup unchanged')
        if name in ('Socket_069','Apron_309'):
            require(scene>500,'missing south silhouette')
        if name in landing.BEND:
            require(mask.sum()<18000,'north corner changed')
        if name in landing.APRON:
            require(hud<80,'bridge guidance changed')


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

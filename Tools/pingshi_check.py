"""Verify projected stone grain and the dormant wind eye on the real return path."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import require
from nanjian_check import pairs
from shenqing_check import keys as approach
from suimo_check import timing
from yanan_check import (BAY, COVE, EAST, FOOT, LAGOON, LOAM, MOSS, PLANK, REED, RETURN,
                         ROOT, WALL, WINCH, high_water, surface as bank, visit, waits)


def surface(log,old):
    bank(log,False)
    require('-JinCiPingshiStudy' in log and ('-JinCiOldPingshi' in log)==old,'edition')
    require(re.findall(r'JC_PINGSHI ring=(\d+) collision=(\d+) cast=(\d+)',log)==
            ([] if old else [('1440','0','0')]),'dormant ring')


def wind(log,old):
    route=visit(log,False)
    rows=re.findall(r'JC_PINGSHI_RUN step=(\d+) ring=(\d) active=(\d) landing=(\d)',log)
    require([int(r[0]) for r in rows]==list(range(240)),'inlay samples')
    step,ring,active,landing=np.asarray(rows,int).T
    require(not (ring & active).any() and np.array_equal(active,landing),'simultaneous lift and inlay')
    require(not ring[:36].any() and not ring[143:].any() and
            (not ring.any() if old else ring[37:142].all()),'inlay outside drawdown')
    require(not active[:142].any() and active[143:225].all(),'lift not available on time')
    print('ring',np.flatnonzero(ring)[[0,-1]] if ring.any() else 'none','lift',np.flatnonzero(active)[0])
    return route


def keys(base):
    approach(base,check_wall=surface,extra=wind)


def views(base,still=None):
    if still is not None:
        require(still.resolve()!=base.resolve(),'use an independent static control')
        for side in ('before','after'):
            for folder,off in ((base,False),(still,True)):
                log=(folder/side/'keys.log').read_text(errors='replace')
                require(('r.AntiAliasingMethod = "0"' in log)==off and
                        'r.AntiAliasingMethod:2' in log,'unexpected temporal settings')
        # Keep the strict comparison on an independent run with no history.
        views(still)
    keys(base)
    footprint=None
    floor=np.s_[450:745,160:884]
    for name,mask in pairs(base,extra=EAST+PLANK+COVE+BAY+REED+LOAM+FOOT+ROOT+MOSS+WALL+LAGOON+WINCH+RETURN):
        ground=mask[floor].sum()
        print(name,int(mask.sum()),ground)
        if name=='Lagoon_030':
            require(mask[590:665,735:913].sum()>500,'no change to top grain')
        if name in RETURN:
            require(mask[54:94,900:1260].sum()<150,'goal changed')
            if name in ('Return_071','Return_079','Return_136'):
                require(ground>1000,'missing dormant ring')
            if name=='Return_136':
                footprint=mask[floor].copy()
            if name=='Return_149':
                if still is None:
                    require(ground<200,'ring still changing the active lift')
                else:
                    # Temporal reconstruction can retain the prior rim. Reject
                    # changes away from its footprint or a persistent imprint.
                    spill=(mask[floor] & ~footprint).sum()
                    print('temporal',ground,'outside previous rim',spill)
                    require(spill<200 and ground<footprint.sum()/4,'unexpected lift change')
            if name in ('Return_185','Return_225'):
                require(ground<200,'persistent change after lift')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','views','timing'))
    parser.add_argument('--still',type=Path,help='paired --pingshi-still capture for temporal diagnosis')
    args=parser.parse_args()
    if args.still and args.mode!='views':
        parser.error('--still requires views')
    if args.mode=='timing':
        timing(args.base,settled=True,check_surface=surface)
        high_water(args.base)
        waits(args.base)
    elif args.mode=='keys':
        keys(args.base)
    else:
        views(args.base,args.still)
    print('PASS',args.mode)

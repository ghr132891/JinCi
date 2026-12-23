"""Verify planting and keyboard clearance through the intermediate south arch."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import inspect_taimu, inspect_tingyu, inspect_tongxiu, inspect_xingwan, require
from chiwen_check import view
from tongxiu_check import pools


def pier(base, shots, *, xingwan=False):
    for name in ('before','after'):
        current = xingwan or name=='after'
        log = (base/f'{name}.log').read_text(errors='replace')
        require('LogExit: Exiting.' in log and 'JC_TINGYU_END frames=130 clue=1' in log and
                '-JinCiTingyuPier' in log and ('-JinCiOldTingyu' in log)!=current and
                not re.search('JC_FAIL|: Error:|Failed to compile Material|Ensure condition failed|'
                              'Fatal error|JC_SAVE |JC_LOAD |JC_LIANGQUAN_START |JC_LIUZHAN_STEP ',log),
                'pier route or save state')
        inspect_taimu(name,log)
        inspect_tongxiu(name,log)
        extra = inspect_tingyu(name,log,active=current)
        if xingwan:
            active = name=='after'
            require('-JinCiXingwanStudy' in log and ('-JinCiOldXingwan' in log)!=active, 'tree version')
            extra += inspect_xingwan(name, log, active=active)
        require(log.count(f'JC_GARDEN_ZONE zone=walk batches=40 triangles={2233206+extra} ready=1')==1,
                'walk geometry changed')
        records = re.findall(r'JC_TINGYU_PIER i=(\d+) x=([-.\d]+) y=([-.\d]+) z=([-.\d]+) goal=\[([^\]]+)\]', log)
        require(len(records)==130, 'pier duration')
        i,x,y,z = np.array([r[:4] for r in records],float).T
        goals = [r[-1] for r in records]
        require(np.array_equal(i,np.arange(130)) and np.all(abs(z-3692.)<1.) and
                np.all(abs(x[:27]+11400.)<.1) and abs(y[0]+5272.)<.1, 'spawn or paving')
        if current:
            require(all('对准拱门中央' in g and '按 A' in g for g in goals[:19]) and
                    all('穿过池边拱门' in g and '按 W' in g for g in goals[19:74]) and
                    all('直走到转角' in g for g in goals[90:]) and
                    np.ptp(y[23:])<.1 and abs(y[-1]+5485.45)<.25 and np.all(np.diff(x[37:111])>19.) and
                    x[-1]>-9800 and np.all((y[x>-10615]<-5366) & (y[x>-10615]>-5834)),
                    'failed to line up, blocked opening or stale hint')
        else:
            require(np.ptp(y)<.1 and np.all(abs(x[73:]+10614.5)<1.) and
                    all('沿池去院门' in g and '按 W' in g for g in goals), 'did not reproduce blocked lane')
        print(name,goals[3],goals[23],goals[109],x[-1],y[-1])
        if shots:
            for j in (3,23,73,109):
                require(view(base/name/'Saved/Chixi'/f'Pier_{j:03d}.png').std()>12,'missing crossing view')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','pier','pools','timing'))
    args=parser.parse_args()
    if args.mode in ('keys','pier'):
        pier(args.base,args.mode=='pier')
    else:
        pools(args.base,args.mode=='timing',tingyu=True)
    print('PASS',args.mode)

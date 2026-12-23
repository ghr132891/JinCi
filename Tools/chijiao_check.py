"""Walk back from both pond ends, then compare the two gate approaches."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import (inspect_guihuan, inspect_mendao, inspect_mencai, inspect_dengsha,
                            inspect_xianfang, inspect_shicong, inspect_chijiao, inspect_liyuan, inspect_yehu, require)
from chiwen_check import view
from guihuan_check import replay, timing


def inspect(name,log):
    active=name not in ('before','Base01','Base04') and not name.endswith('base')
    require('-JinCiChijiaoStudy' in log and '-JinCiXianfangStudy' in log,'wrong approach study')
    inspect_guihuan(name,log)
    inspect_mendao(name,log)
    inspect_mencai(name,log)
    inspect_dengsha(name,log)
    inspect_xianfang(name,log)
    inspect_shicong(name,log,active=True)
    margins='-JinCiLiyuanStudy' in log
    curved='-JinCiYehuStudy' in log
    extra=inspect_chijiao(name,log,active=active or margins)
    if margins:
        extra+=inspect_liyuan(name,log,active=active or curved)
    if curved:
        extra+=inspect_yehu(name,log,active=active)
    require(log.count(f'JC_GARDEN_ZONE zone=walk batches=40 triangles={2337006+extra} ready=1')==1,
            'changed planting budget')


def leaf_light(frame,site):
    # Sample both sun and shade from the same lamp camera. Restrict the
    # comparison to yellow-green tones to exclude paving and deep shadows.
    crop=frame[274:448,535:932] if site==0 else frame[270:490,166:585]
    r,g,b=crop.transpose(2,0,1)
    tones=g[(g>r*.85)&(g>b*1.5)&(r>b*1.25)]
    require(tones.size>5000,'lost broad foliage coverage')
    return np.percentile(tones,[10,50,95,99])


def flank_run(name,log):
    rows=re.findall(r'JC_YEHU_RUN site=(\d) i=(\d+) x=([-.\d]+) y=([-.\d]+) '
                    r'z=([-.\d]+) goal=\[(.*?)\]',log)
    require(len(rows)==128,'incomplete lamp flank approach')
    data=np.array([r[:-1] for r in rows],float)
    for site,origin in enumerate((-10382.,-10216.)):
        span=slice(site*64,(site+1)*64)
        s,i,x,y,z=data[span].T
        goals=[r[-1] for r in rows[span]]
        along=y if site==0 else -y
        require(np.array_equal(i,np.arange(64)) and np.all(s==site) and
                np.all(abs(x-origin)<.1) and np.all(abs(along[:7]-670.)<.1) and
                np.all(np.diff(along[15:42])< -19.) and abs(along[-1]-16.55)<.2 and
                np.ptp(z)<1. and '前往金环' in goals[49] and all('按 E' not in g for g in goals),
                'plinth collision or wrong handoff')
        if name=='after':
            require(all(('先回中轴' in g and '按 W ' in g) if pos>200 else '前往金环' in g
                        for pos,g in zip(along,goals)), 'interrupted return to axis')
        else:
            require('直行至献殿' in goals[5], 'wrong flank baseline')
        print('flank',name,site,goals[5],goals[49],along[-1])
    return data


def lamp_run(name,log):
    rows=re.findall(r'JC_LIYUAN_RUN site=(\d) i=(\d+) x=([-.\d]+) y=([-.\d]+) '
                    r'yaw=([-.\d]+) goal=\[(.*?)\]',log)
    require(len(rows)==84,'missing lamp approach')
    data=np.array([r[:-1] for r in rows],float)
    for site in (0,1):
        span=slice(site*42,(site+1)*42)
        s,i,x,y,yaw=data[span].T
        goals=[r[-1] for r in rows[span]]
        require(np.array_equal(i,np.arange(42)) and np.all(s==site) and
                np.all(abs(y-(740 if site==0 else -740))<.1) and
                np.all(abs(x[:7]+10358.45)<.1) and np.all(np.diff(x[8:18])>0) and
                np.all(abs(x[24:]+10185.)<.1) and np.all(abs(yaw[:24])<.1),
                'blocked approach or wrong bank')
        require(all('按 E' not in g for g in goals) and '先回中轴' in goals[24],
                'missing handoff at the lamp')
        for px,goal in zip(x,goals):
            if px< -10205:
                require(('绕过石灯' in goal and '按 W ' in goal) if name=='after' or '-JinCiYehuStudy' in log else
                        '直行至献殿' in goal, 'wrong plinth clearance prompt')
        print('lamp',name,site,goals[5],x[24],goals[24])
    return data


def bank(base,shots):
    reference=lead=flank=None
    curved=base.parent.name=='Yehu'
    margins=curved or base.parent.name=='Liyuan'
    for name in ('before','after'):
        log=(base/(name+'.log')).read_text(errors='replace')
        inspect(name,log)
        require('-JinCiChijiaoBank' in log and 'JC_CHIJIAO_END frames=580 entered=1 clue=0' in log and
                'LogExit: Exiting.' in log and ('-nullrhi' in log)!=shots and not re.search(
                    r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|'
                    r'JC_SAVE |JC_LOAD |JC_LIANGQUAN_START ',log),'interrupted bank route or changed save')
        require(('-JinCiLiyuanStudy' in log)==margins, 'wrong pond-end study')
        require(('-JinCiYehuStudy' in log)==curved, 'wrong flank study')
        if curved:
            path=flank_run(name,log)
            require(flank is None or np.allclose(flank,path,atol=.1,rtol=0),'flank path changed')
            flank=path
        if margins:
            probe=lamp_run(name,log)
            require(lead is None or np.allclose(lead,probe,atol=.1,rtol=0),'lamp camera changed')
            lead=probe
        rows=re.findall(r'JC_CHIJIAO_RUN site=(\d) i=(\d+) x=([-.\d]+) y=([-.\d]+) '
                        r'z=([-.\d]+) yaw=([-.\d]+) ready=(\d) goal=\[(.*?)\]',log)
        require(len(rows)==580,'incomplete approach')
        data=np.array([r[:-1] for r in rows],float)
        require(np.isfinite(data).all() and (reference is None or np.allclose(reference,data,atol=.1,rtol=0)),
                'walk or camera changed')
        reference=data
        for site,key in enumerate('DA'):
            span=slice(site*290,(site+1)*290)
            s,i,x,y,z,yaw,ready=data[span].T
            goals=[r[-1] for r in rows[span]]
            along=y if site==0 else -y
            require(np.array_equal(i,np.arange(290)) and np.all(s==site) and
                    np.all(abs(x[:101]+10185.)<.1) and abs(along[10]-740.)<.1 and
                    np.all(np.diff(along[40:69])< -19.) and np.all(abs(along[75:269]-46.55)<.2) and
                    np.all(np.diff(x[110:248])>19.) and abs(x[268]+7211.55)<.2 and
                    np.ptp(z[:270])<12. and abs(yaw[30])==180 and yaw[100]==0,
                    'blocked by lamp or wrong approach')
            require(ready[268] and all(('按 E' in g)==bool(r) for g,r in zip(goals,ready)) and
                    (not site or (abs(x[-1]+4200.)<.1 and 500<z[-1]<506)), 'wrong E transfer')
            if margins or name=='after':
                require(all('先回中轴' in g and f'按 {key} ' in g for g in goals[28:59]) and
                        '按 S ' in goals[71] and all('按 W ' in g for g in goals[100:248]),
                        'wrong strafe or ring prompt')
            else:
                require('直行至献殿' in goals[30],'wrong baseline')
            print(name,site,goals[30],goals[71],goals[100],goals[268],x[-1])
    if shots:
        for site in (0,1):
            if curved:
                for step in (5,19,49):
                    a,b=[view(base/name/'Saved/Guihuan'/f'Flank_{site}_{step:03d}.png')
                         for name in ('before','after')]
                    require(min(a.std(),b.std())>12,'empty flank render')
                    if step==5:
                        delta=abs(a-b).mean(axis=2)>16
                        require(delta[54:95,910:1248].sum()>250,'missing flank prompt')
            if margins:
                for step in (5,19,26,30,34):
                    a,b=[view(base/name/'Saved/Guihuan'/f'Lamp_{site}_{step:03d}.png')
                         for name in ('before','after')]
                    require(min(a.std(),b.std())>12,'empty lamp render')
                    delta=abs(a-b).mean(axis=2)>16
                    print('lamp',site,step,'change',int(delta.sum()))
                    if not curved and step==5:
                        require(delta[54:95,910:1248].sum()>250,'missing lamp prompt')
                    if curved and step==30:
                        leaves=delta[274:448,535:932] if site==0 else delta[270:490,166:585]
                        old,new=leaf_light(a,site),leaf_light(b,site)
                        print('blades',site,int(leaves.sum()),'green percentiles',old,new)
                        if site==0:
                            require(new[3]<old[3]-8 and new[1]>=old[1]*.8,'lost sunlight variation')
                        else:
                            require(new[1]>=old[1]*.8 and new[2]-new[0]>75,'lost shaded detail')
                        require(leaves.sum()>1500 and delta[500:625,469:530].sum()<300,
                                'broad leaves unchanged or runner obscured')
                    elif step==30:
                        # Focus on the angular soil shoulders spotted from the lamp,
                        # excluding the water, main shrub, runner and HUD.
                        soil=delta[426:486,628:825] if site==0 else delta[350:548,145:456]
                        require(soil.sum()>1000 and delta[500:625,469:530].sum()<300,
                                'exposed soil corner unchanged or runner obscured')
            for step in (10,21,30,46,70,98,160,246,277):
                a,b=[view(base/name/'Saved/Guihuan'/f'Bank_{site}_{step:03d}.png')
                     for name in ('before','after')]
                require(min(a.std(),b.std())>12,'empty bank render')
                delta=abs(a-b).mean(axis=2)>16
                print('bank',site,step,'waterfront',delta[165:610,:].sum(),'all',delta.sum())
                if margins and step==10:
                    edge=delta[355:665,:400] if site==0 else delta[355:665,645:]
                    print('edge',site,int(edge.sum()))
                    require(edge.sum()>1200 and delta[430:622,464:540].sum()<300,
                            'missing soil edge or obscured runner')
                elif step==10:
                    # Waterline masks exclude the HUD, reflection beyond the
                    # bank, stone lamp and central character.
                    shore=delta[294:420,406:750] if site==0 else delta[290:408,375:723]
                    print('shore',site,int(shore.sum()))
                    require(shore.sum()>1800 and delta[430:622,464:540].sum()<300,
                            'missing bank growth or obscured runner')
                if not margins and step==30:
                    require(delta[54:95,910:1248].sum()>250,'no new prompt')
                if step>=160:
                    require(delta.sum()<500,'change near the hall')


def views(base):
    for side in ('north','south'):
        names=(side+'base',side)
        paths=[]
        for name in names:
            data,log=replay(base,name)
            inspect(name,log)
            curved=base.parent.name=='Yehu'
            margins=curved or base.parent.name=='Liyuan'
            require(('-JinCiYehuStudy' in log)==curved, 'wrong gate planting')
            require(('-JinCiLiyuanStudy' in log)==margins, 'wrong gate study')
            paths.append(data[:,1:])
        require(np.allclose(*paths,atol=.1,rtol=0),'route or camera changed')
        for i in sorted((32,100,*range(136,213,4),250,325,*range(340,461,10),435,472)):
            a,b=[view(base/n/'Saved/Guihuan'/f'Walk_{i:04d}.png') for n in names]
            require(min(a.std(),b.std())>12,'empty render')
            diff=abs(a-b).mean(axis=2)>16
            print(side,i,'left',int(diff[:,:445].sum()),'centre',int(diff[:,445:735].sum()),
                  'right',int(diff[:,735:].sum()))
            if margins and i in (152,164,176,184,196):
                # Both beds change. At entry and exit one side can be
                # partly offscreen, so require both in the shared field of view.
                left,right=diff[:,:445].sum(),diff[:,735:].sum()
                require(left+right>250 and diff[340:660,440:575].sum()<300,
                        'missing gate growth or obstructed player')
                if i in (164,176,184):
                    require(min(left,right)>150,'missing one of the two margins')
            elif not margins and i in (152,176,184,196):
                shore=diff[:,:445] if side=='north' else diff[:,735:]
                require(shore.sum()>150 and diff[340:660,440:575].sum()<300,
                        'distant bank missing or obstructed player')
            if i in (400,435,472):
                require(diff.sum()<500,'unrelated change near the hall')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','bank','views','timing'))
    args=parser.parse_args()
    if args.mode in ('keys','bank'):
        bank(args.base,args.mode=='bank')
        if args.mode=='keys':
            for name in ('northside','southside'):
                _,log=replay(args.base,name)
                inspect(name,log)
    elif args.mode=='views':
        views(args.base)
    else:
        for name in ('Base01','New02','New03','Base04'):
            inspect(name,(args.base/(name+'.log')).read_text(errors='replace'))
        timing(args.base)
    print('PASS',args.mode)

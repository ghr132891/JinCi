"""Walk back from both pond ends, then compare the two gate approaches."""
import argparse
from pathlib import Path
import re

import numpy as np

from check_playtest import (inspect_guihuan, inspect_mendao, inspect_mencai, inspect_dengsha,
                            inspect_xianfang, inspect_shicong, inspect_chijiao, inspect_liyuan, inspect_yehu,
                            inspect_chiwen, inspect_shilu, require)
from chiwen_check import view
from yuyin_check import read_capture_file
from guihuan_check import replay, timing


def inspect(name,log,*,cenci=False):
    require(('-JinCiCenciStudy' in log)==cenci, 'wrong lamp study')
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
    water='-JinCiTanwenStudy' in log
    cluster='-JinCiTingliStudy' in log
    beds='-JinCiJieyinStudy' in log
    if cenci:
        require(beds and '-JinCiOldJieyin' not in log and ('-JinCiOldCenci' in log)!=active,
                'wrong lamp leaf control')
        active=True  # Both runs use the same paving and gate guidance.
    if beds:
        require(cluster and ('-JinCiOldJieyin' in log)!=active,'wrong paving control')
        inspect_shilu(name,log,beds=active)
    if cluster:
        require(water and ('-JinCiOldTingli' in log)!=(active or beds),'wrong shore rock control')
    extra=inspect_chijiao(name,log,active=active or margins,clustered=cluster and (active or beds))
    if margins:
        extra+=inspect_liyuan(name,log,active=active or curved)
    if curved:
        extra+=inspect_yehu(name,log,active=active or water)
    if water:
        require(curved and margins and ('-JinCiOldTanwen' in log)!=(active or cluster), 'wrong pool material control')
        inspect_chiwen(name,log,grouped=True,shelf=True,tanwen=active or cluster)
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
        if name=='after' or '-JinCiTanwenStudy' in log:
            require(all(('先回中轴' in g and '按 W ' in g) if pos>200 else '前往金环' in g
                        for pos,g in zip(along,goals)), 'interrupted return to axis')
        else:
            require('直行至献殿' in goals[5], 'wrong flank baseline')
        print('flank',name,site,goals[5],goals[49],along[-1])
    return data


def shore_run(name,log):
    rows=re.findall(r'JC_TANWEN_RUN site=(\d) i=(\d+) x=([-.\d]+) y=([-.\d]+) '
                    r'z=([-.\d]+) yaw=([-.\d]+) goal=\[(.*?)\]',log)
    require(len(rows)==144,'missing long bank approach')
    data=np.array([r[:-1] for r in rows],float)
    for site,key in enumerate('DA'):
        span=slice(site*72,(site+1)*72)
        s,i,x,y,z,yaw=data[span].T
        goals=[r[-1] for r in rows[span]]
        along=y if site==0 else -y
        require(np.array_equal(i,np.arange(72)) and np.all(s==site) and
                np.all(abs(x+10358.45)<.1) and np.all(abs(along[:7]-1453.45)<.1) and
                np.all(np.diff(along[16:46])< -19.) and np.all(abs(along[48:]-740.)<.1) and
                np.ptp(z)<1 and np.all(abs(yaw[:51])==180) and abs(yaw[-1]-yaw[-2])<.1,
                'bank collision, drift or unexpected turn')
        cluster='-JinCiTingliStudy' in log
        if cluster:
            # UE smooths mouse samples. Check the actual turn and the endpoint
            # of the suggested movement, not the requested mouse delta.
            direction=1 if site==0 else -1
            require(np.all(direction*np.diff(yaw[50:71])<0.) and abs(yaw[-1])<22.5 and
                    60.<direction*yaw[60]<120.,'missing or reversed mouse sweep')
            end=abs(y[-1]+(-10185.-x[-1])*np.tan(np.radians(yaw[-1])))
            safe=abs(yaw[-1])<=5. and 700.<=end<=755.
            turn='右' if yaw[-1]<0 else '左'
            expected='按 W ' if safe else f'向{turn}转 {round(abs(yaw[-1]))}°'
            require(expected in goals[71],'incorrect correction after mouse sweep')
            if '-JinCiOldTingli' in log:
                require(any('向右转' in g for g in goals[52:69]) and
                        any('向左转' in g for g in goals[52:69]), 'wrong sweep control')
            else:
                require(all(g=='绕过石灯' for g in goals[52:69]),'directions flashing during camera sweep')
        require('绕过石灯' in goals[46] and '按 S ' in goals[48] and
                (cluster or (abs(yaw[-1])<.1 and '按 W ' in goals[71])) and all('按 E' not in g for g in goals), 'interrupted handoff at stone lamp')
        if name=='after' or cluster:
            # The study cuts from the flank to the shore at frame zero.
            quiet=2 if cluster and '-JinCiOldTingli' not in log else 0
            require(all(g=='沿池去石灯' for g in goals[:quiet]) and
                    all('沿池去石灯' in g and f'按 {key} ' in g and f'{(p-740)/100:.1f} m' in g
                        for p,g in zip(along[quiet:46],goals[quiet:])), 'wrong distance or strafe along bank')
        else:
            require('直行至献殿' in goals[5], 'wrong long bank baseline')
        print('shore',name,site,goals[5],goals[45],goals[48],goals[60],goals[71])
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
        for frame,(px,goal) in enumerate(zip(x,goals)):
            if (frame<2 and '-JinCiTingliStudy' in log and '-JinCiOldTingli' not in log):
                require(goal=='绕过石灯','key flicker during camera realignment')
            elif px< -10205:
                require(('绕过石灯' in goal and '按 W ' in goal) if name=='after' or '-JinCiYehuStudy' in log else
                        '直行至献殿' in goal, 'wrong plinth clearance prompt')
        print('lamp',name,site,goals[5],x[24],goals[24])
    return data


def shore_views(base,site):
    previous=None
    cluster=base.parent.name in ('Tingli','Jieyin','Cenci')
    turns=(54,60,66) if cluster else ()
    finish=(70,71) if cluster else (70,)
    for step in (5,17,26,37,47,48,49,50,*turns,*finish):
        a,b=[view(base/name/'Saved/Guihuan'/f'Shore_{site}_{step:03d}.png')
             for name in ('before','after')]
        require(min(a.std(),b.std())>12,'empty waterline render')
        delta=abs(a-b).mean(axis=2)
        hud=(delta[54:95,910:1248]>16).sum()
        if base.parent.name=='Jieyin' and step in (60,71):
            # Exclude the sky, upper HUD and lower hint. Measure the contact
            # falloff in the affected pixels, separately from the player.
            region=np.s_[150:653,:]
            dark=(a[region]-b[region]).mean(axis=2)>10
            require(dark.sum()>8000 and (delta[445:620,471:525]>10).sum()<150,
                    'missing bed shadow or obscured route')
            old,new=a[region][dark],b[region][dark]
            print('paving',site,step,'pixels',dark.sum(),'means',old.mean(),new.mean())
            require(new.mean()>old.mean()*.66 and (new<8).mean()<.01,'crushed paving detail')
        if step in finish:
            if step==71:
                require(hud<100,'keys not restored after turning')
            continue
        if step in turns:
            require(hud<100 if base.parent.name in ('Jieyin','Cenci') else hud>250,'wrong camera sweep prompt')
            continue
        if step<47:
            require(hud<100 if cluster else hud>250,'wrong bank goal')
        # Remove the moving character from the near strip. The strip includes
        # both stone and water. Check distant reflections independently.
        near=np.stack([a[375:500,100:1210],b[375:500,100:1210]])
        mask=np.ones(near.shape[1:3],bool)
        mask[45:,320:520]=False
        samples=near[:,mask]
        change=abs(samples[1]-samples[0]).mean(axis=1)
        count=int((change>8).sum())
        print('waterline',site,step,'changed',count,'mean',samples.mean(axis=(1,2)))
        require((delta[145:288,513:770]>8).sum()<500 and (delta[465:616,460:538]>16).sum()<300,
                'change outside near water')
        if step in (26,48) and base.parent.name not in ('Jieyin','Cenci'):
            require(count>800 and change.mean()<15,'waterline unchanged or unstable')
        if step in (49,50):
            movement=abs(samples-previous).mean(axis=(1,2))
            print('shore temporal',site,step,movement)
            require(0<movement[1]<movement[0]*2+1,'unstable near water at rest')
        previous=samples


def bank(base,shots,*,timed=False):
    reference=lead=flank=shore_path=None
    cluster=base.parent.name in ('Tingli','Jieyin','Cenci')
    water=cluster or base.parent.name=='Tanwen'
    curved=water or base.parent.name=='Yehu'
    margins=curved or base.parent.name=='Liyuan'
    names=('Base01','New02','New03','Base04') if timed else ('before','after')
    for name in names:
        log=(base/(name+'.log')).read_text(errors='replace')
        inspect(name,log,cenci=base.parent.name=='Cenci')
        require('-JinCiChijiaoBank' in log and 'JC_CHIJIAO_END frames=580 entered=1 clue=0' in log and
                'LogExit: Exiting.' in log and ('-nullrhi' in log)!=(shots or timed) and not re.search(
                    r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|'
                    r'JC_SAVE |JC_LOAD |JC_LIANGQUAN_START ',log),'interrupted bank route or changed save')
        require(('-JinCiLiyuanStudy' in log)==margins, 'wrong pond-end study')
        require(('-JinCiYehuStudy' in log)==curved, 'wrong flank study')
        require(('-JinCiTanwenStudy' in log)==water,'wrong long bank study')
        require(('-JinCiTingliStudy' in log)==cluster,'wrong cluster study')
        require(('-JinCiJieyinStudy' in log)==(base.parent.name in ('Jieyin','Cenci')),'wrong bank paving')
        if water:
            route=shore_run(name,log)
            require(shore_path is None or np.allclose(shore_path,route,atol=.1,rtol=0),'bank path changed')
            shore_path=route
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
            if base.parent.name=='Cenci':
                turning=goals[76:98]
                if name=='after':
                    require(all(g=='前往金环' for g in turning) and '按 W ' in goals[98],
                            'ring key flicker or late restoration')
                else:
                    require(any('向右转' in g for g in turning) and any('向左转' in g for g in turning),
                            'missing alternating directions in control')
            print(name,site,goals[30],goals[71],goals[100],goals[268],x[-1])
    if shots:
        for site in (0,1):
            if water:
                shore_views(base,site)
            if curved:
                for step in (5,19,49):
                    a,b=[view(base/name/'Saved/Guihuan'/f'Flank_{site}_{step:03d}.png')
                         for name in ('before','after')]
                    require(min(a.std(),b.std())>12,'empty flank render')
                    if step==5 and not water:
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
                    if base.parent.name=='Cenci' and step==30:
                        old,new=leaf_light(a,site),leaf_light(b,site)
                        leaves=delta[274:448,535:932] if site==0 else delta[270:490,166:585]
                        print('lamp blades',site,int(leaves.sum()),old,new)
                        if not site:
                            require(new[3]<old[3]-5, 'repeated bright shoots')
                        require(leaves.sum()>1000 and new[1]>=old[1]*.8 and new[2]-new[0]>75,
                                'unchanged or darkened lamp leaves')
                        require(delta[500:625,469:530].sum()<300,'obscured player by lamp')
                    if water:
                        continue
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
            sweep=(78,86,94) if base.parent.name=='Cenci' else ()
            for step in (10,21,30,46,70,*sweep,98,160,246,277):
                a,b=[view(base/name/'Saved/Guihuan'/f'Bank_{site}_{step:03d}.png')
                     for name in ('before','after')]
                require(min(a.std(),b.std())>12,'empty bank render')
                delta=abs(a-b).mean(axis=2)>16
                print('bank',site,step,'waterfront',delta[165:610,:].sum(),'all',delta.sum())
                if step in sweep:
                    require(delta[54:95,910:1248].sum()>250,'missing ring turn HUD change')
                if base.parent.name=='Tingli' and site==1 and step==30:
                    # Follow the dark patch from open water to the edge of
                    # the right-hand fan, against the same bright reflection.
                    old,new=[(v[458:470,1069:1079].mean(axis=2)<90).sum() for v in (a,b)]
                    near_old,near_new=[(v[458:470,1081:1091].mean(axis=2)<90).sum() for v in (a,b)]
                    print('isolated stone',old,new,'root edge',near_old,near_new)
                    require(old>50 and new<15 and near_new>near_old+20,'isolated pebble or absent root edge')
                if water and step==10:
                    require(delta[430:622,464:540].sum()<300,'obscured bank runner')
                elif margins and step==10:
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


def shore_time(base):
    require(base.parent.name=='Tingli','wrong study for waterline timing')
    bank(base,False,timed=True)
    reference=None
    for name in ('Base01','New02','New03','Base04'):
        log=(base/(name+'.log')).read_text(errors='replace')
        files=list((base/name/'Saved/Profiling/CSV').glob('Profile*.csv'))
        require(len(files)==1 and files[0].name in log and 'Tracing Screenshot' not in log and
                '-csvGpuStats' in log, 'invalid waterline capture')
        cols,rows=read_capture_file(files[0],990)
        frames=re.findall(r'\[\s*(\d+)\]LogTemp: Display: JC_TANWEN_RUN site=(\d) i=(\d+) ',log)
        idx=np.array([int(r[0]) for r in frames])
        require(len(idx)==144 and idx[-1]<len(rows) and (np.diff(idx)>0).all(),'missing shore frames')
        fields=('FrameTime','GPUTime','GPU/Basepass','GPU/ShadowDepths','View/PosX','View/PosY','View/PosZ')
        values=np.array([[float(rows[i][cols.index(k)]) for k in fields] for i in idx])
        require(np.isfinite(values).all() and values[:,:2].min()>0 and
                (reference is None or np.allclose(reference,values[:,4:],atol=.25,rtol=0)),
                'unmatched waterline camera or invalid clock')
        reference=values[:,4:]
        for site in (0,1):
            for phase,start,stop in (('shore',7,46),('turn',51,71)):
                section=values[72*site+start:72*site+stop,:4]
                stats=np.percentile(section,[50,95],axis=0).T.round(2).tolist()
                print(name,site,phase,'frame / gpu / base / shadow median and p95',stats,
                      'over33ms',int((section[:,0]>33.33).sum()),'max',round(section[:,0].max(),2))


def views(base):
    beds=base.parent.name in ('Jieyin','Cenci')
    for side in ('north','south'):
        names=(side+'base',side)
        paths=[]
        for name in names:
            data,log=replay(base,name)
            inspect(name,log,cenci=base.parent.name=='Cenci')
            cluster=base.parent.name in ('Tingli','Jieyin','Cenci')
            water=cluster or base.parent.name=='Tanwen'
            require(('-JinCiTingliStudy' in log)==cluster,'wrong gate cluster')
            require(('-JinCiJieyinStudy' in log)==beds,'wrong gate paving')
            require(('-JinCiTanwenStudy' in log)==water, 'wrong gate water')
            curved=water or base.parent.name=='Yehu'
            margins=curved or base.parent.name=='Liyuan'
            require(('-JinCiYehuStudy' in log)==curved, 'wrong gate planting')
            require(('-JinCiLiyuanStudy' in log)==margins, 'wrong gate study')
            paths.append(data[:,1:])
        require(np.allclose(*paths,atol=.1,rtol=0),'route or camera changed')
        water_pixels=0
        turn=(305,311,314,320,330) if beds else ()
        for i in sorted((32,100,*range(136,213,4),250,*turn,325,*range(340,461,10),435,472)):
            a,b=[view(base/n/'Saved/Guihuan'/f'Walk_{i:04d}.png') for n in names]
            require(min(a.std(),b.std())>12,'empty render')
            diff=abs(a-b).mean(axis=2)>16
            print(side,i,'left',int(diff[:,:445].sum()),'centre',int(diff[:,445:735].sum()),
                  'right',int(diff[:,735:].sum()))
            if base.parent.name=='Cenci':
                if i in (176,188):
                    require(diff[140:670,:445].sum()>150 and diff[140:670,735:].sum()>150,
                            'missing gate bed changes')
                    require(diff[445:620,471:525].sum()<100,'obstructed player at gate')
                if i in (311,314,320,330):
                    require(diff[54:95,910:1248].sum()<100,'changed gate turn guidance')
            elif beds:
                if i in (176,188):
                    dark=(a[140:670]-b[140:670]).mean(axis=2)>10
                    require(dark.sum()>1800 and min(dark[:,:471].sum(),dark[:,525:].sum())>150,
                            'missing contact on one side of the court')
                    require(diff[445:620,471:525].sum()<100,'obstructed player at gate')
                if i in (311,314,320):
                    require(diff[54:95,910:1248].sum()>250,'missing turn prompt')
                if i==330:
                    require(diff[54:95,910:1248].sum()<100,'missing forward key')
            elif water and 152<=i<=196:
                bank_side=slice(None,445) if side=='north' else slice(735,None)
                water_pixels+=int((abs(a[:,bank_side]-b[:,bank_side]).mean(axis=2)>8).sum())
                require(diff[340:660,440:575].sum()<300,'obstructed player at gate')
            elif margins and i in (152,164,176,184,196):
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
        if water and not beds:
            print(side,'distant water changes',water_pixels)
            require(water_pixels>30,'missing distant water at gate')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('keys','bank','views','timing','shoretime'))
    args=parser.parse_args()
    if args.mode in ('keys','bank'):
        bank(args.base,args.mode=='bank')
        if args.mode=='keys':
            for name in ('northside','southside'):
                _,log=replay(args.base,name)
                inspect(name,log,cenci=args.base.parent.name=='Cenci')
    elif args.mode=='shoretime':
        shore_time(args.base)
    elif args.mode=='views':
        views(args.base)
    else:
        for name in ('Base01','New02','New03','Base04'):
            inspect(name,(args.base/(name+'.log')).read_text(errors='replace'),
                    cenci=args.base.parent.name=='Cenci')
        timing(args.base)
    print('PASS',args.mode)

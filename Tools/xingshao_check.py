"""Compare listening court foliage, reflections or the reed fringe from fixed viewpoints."""
from pathlib import Path
import argparse
import re
import numpy as np
from PIL import Image
import check_playtest as qa

parser=argparse.ArgumentParser()
group=parser.add_mutually_exclusive_group()
group.add_argument('--xingying',action='store_true')
group.add_argument('--anpu',action='store_true')
group.add_argument('--xingmu',action='store_true')
group.add_argument('--jianye',action='store_true')
group.add_argument('--lianmai',action='store_true')
group.add_argument('--puji',action='store_true')
group.add_argument('--pusui',metavar='STUDY')
group.add_argument('--suibo',metavar='STUDY')
group.add_argument('--yeying',metavar='STUDY')
group.add_argument('--jiebai',metavar='STUDY')
args=parser.parse_args()
stairs=args.jiebai is not None
foliage=stairs or args.yeying is not None
mirror=foliage or args.suibo is not None
spikes=args.pusui is not None or mirror
study=args.jiebai if stairs else args.yeying if foliage else args.suibo if mirror else args.pusui
if spikes and not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}',study):
    parser.error('Expected a study label')
foot=args.puji or spikes
pads=args.lianmai
trim=args.jianye
layers=args.xingmu
pond,bank=args.xingying,args.anpu or pads or foot
series='Puji' if foot else 'Lianmai' if pads else 'Jianye' if trim else 'Xingmu' if layers else 'Anpu' if bank else 'Xingying' if pond else 'Xingshao'
base=Path(__file__).resolve().parents[1]/'Saved'/series
if stairs: series='Jiebai'
if spikes: base=base.parent/(series if stairs else 'Yeying' if foliage else 'Suibo' if mirror else 'Pusui')/study
eyes=[(-16090.682,5617.680,3766.247),(-15759,5510,3841),(-15404,5067,3950),
      (-13550,3860,3780),(-15800,-5310,3790)]
if pond:
    eyes=[(-11150,4130,3733),(-12390,4290,3777),(-12010,3850,3768),
          (-12900,3840,3750),(-14210,-4130,3725)]
if bank:
    eyes=[(-14490.028,5410.557,3884.130),(-13692,4540,3660),(-13326,3466,3690),
          (-11150,4130,3733),(-14210,-4130,3725)]
if pads: eyes[2]=(-13080,3420,3676)
if stairs:
    eyes=[(-16430.874,4668.348,3856.724),(-16210,5490,3790),(-15760,5960,3788),
          (-15210,6170,3734),(-15800,-5310,3790)]
beds={}
far={}
for side in ('before','after'):
    new=trim or layers or pond or bank or side=='after'
    spread=stairs and side=='after'
    tall=mirror or (spikes and side=='after')
    stones=spikes or (foot and side=='after')
    young=foot or (pads and side=='after')
    fringe=foot or pads or trim or layers or (bank and side=='after')
    log=(base/(side+'.log')).read_text(errors='replace')
    assert f'JC_{series.upper()}_END frames=360 control=1' in log and 'LogExit: Exiting.' in log
    assert not re.search(r'JC_FAIL|: Error:|Fatal error:|Failed to compile Material',log)
    assert 'JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=14600 ao=68' in log
    if spikes:
        from yuyin_check import check_water
        check_water(log)
        startup='casts=17 deferred=9' if stairs else 'casts=16 deferred=11'
        assert 'JC_YUYIN staged=1 '+startup in log
        if stairs:
            saved=56000 if spread else 52640
            assert f'JC_YUANCUI enabled=1 far=6 beds=10 saved={saved} changed=7 reset=1 x=-15800 y=-5310' in log
        assert 'JC_QUANTING_LILIES count=45 mesh=SM_QuantingLily collision=0' in log
    if mirror:
        from suibo_rays import verify_stalks
        verify_stalks(log)
    qa.inspect_tingwa(side,log,tongqin=True)
    qa.inspect_xingying(side,log,enabled=trim or layers or bank or (pond and side=='after'),anpu=fringe,lianmai=young,suibo=foliage or (mirror and side=="after"),
                       yeying=stairs or (foliage and side=="after"))
    qa.inspect_range(side,log)
    qa.inspect_walls(side,log)
    qa.inspect_springs(side,log,edition='Qiuying',xingmu=layers and side=='after')
    qa.inspect_quanyi(side,log)
    qa.inspect_chengyan(side,log)
    qa.inspect_garden(side,log,('walk',),yeju=True,baishao=True,rongtai=True,xingshao=new,anpu=fringe,lianmai=young,puji=stones,pusui=tall,jiebai=spread)
    qa.inspect_grass(side,log,puying=True,yeju=True,rongtai=True,pusui=tall)
    assert f'JC_QINGLU_CHECK moving={617954 if tall else 616649 if stones else 612489 if fringe else 600393} moss=27828 invalid=0' in log
    assert f'JC_SHUYING bark={172660 if spread else 170352 if new else 168672} invalid=0' in log
    assert f'JC_LINTING_CROWN evergreen={15960 if spread else 15120} gold=6720 invalid=0' in log
    lod='verts=136080 far=90720 near=181440' if spread else 'verts=131040 far=87360 near=174720'
    assert re.search(rf'JC_YUANCUI_CHECK beds=10 {lod} .* invalid=0',log)
    far[side]=re.search(r'JC_YUANCUI_CHECK [^\r\n]+ hash=(\w+) invalid=0',log)[1]
    if trim or pads or foot:
        cuts=re.findall(r'JC_JIANYE clipped=(\d+) invalid=(\d+)',log)
        assert cuts==([('45360' if spread else '43680','0')] if foot or pads or side=='after' else []),cuts
    mesh=re.findall(r'JC_BED_CHECK walk (\d+) verts=(\d+) indices=(\d+) hash=(\w+) .*collision=0',log)
    beds[side]={int(i):(int(v),int(k),h) for i,v,k,h in mesh}
    assert len(mesh)==40 and set(beds[side])==set(range(40))
    assert beds[side][28][:2]==((105189,369522) if tall else (103884,363258) if stones else (99724,345978) if young else (93676,312282) if fringe else (80548,256218))
    assert beds[side][29][:2]==((66043,213468) if stones else (60187,182364) if new else (41147,135324))
    if stairs:
        assert beds[side][34][:2]==((35280,94080) if spread else (27720,73920))
        assert beds[side][35][:2]==((18027,77916) if spread else (16335,70992))
        assert 'JC_BAIYIN_TREES count=20 nonblocking=20' in log
    if foliage:
        # The eight projections came from these two mesh buffers. A later
        # change to both sides of the study can still make the atlas stale.
        assert (beds[side][28][2],beds[side][29][2])==('a6da8415','e19d0989'), "Recheck north bank bake"
    assert beds[side][30][:2]==(27720,73920)
    assert beds[side][31][:2]==((18575,76032) if new else (16335,70992))
    shots=re.findall(rf'JC_{series.upper()}_VIEW shot=(\d) eye=X=([-\d.]+) Y=([-\d.]+) Z=([-\d.]+) gauges=1',log)
    assert len(shots)==len(eyes)
    for i,(shot,x,y,z) in enumerate(shots):
        assert int(shot)==i and all(abs(float(a)-b)<.01 for a,b in zip((x,y,z),eyes[i])),shots
    qa.PROOF=base/side
    stamp=(qa.PROOF/'started').stat().st_mtime_ns
    assert len({qa.inspect_frame(f'{series}_{i:04d}',stamp,(1280,800)) for i in range(360)})==360
    qa.inspect_frame('South',stamp,(1280,800))


def read(side,name):
    with Image.open(base/side/(name+'.png')) as im:
        return np.asarray(im.convert('RGB'),dtype=np.int16)


changed=[i for i in range(40) if beds['before'][i]!=beds['after'][i]]
if stairs: assert far['before']!=far['after']
elif foot or pads or layers or trim: assert far['before']==far['after']
assert changed==([34,35] if stairs else [] if mirror else list(range(2,40,4)) if trim else [28] if spikes else [28,29] if foot else [28] if bank else [] if pond or layers else [29,30,31]),changed
print('changed batches',changed)
south=(abs(read('before','South')-read('after','South')).max(axis=2)>=10).mean()
assert south<(.01 if layers or trim else .001),south
if layers or trim:
    for shot,label in enumerate(('path','crown','under','pond')):
        samples=[]
        for i in range(90):
            frame=f'{series}_{shot*90+i:04d}'
            diff=abs(read('before',frame)-read('after',frame))
            samples.append((diff.mean(),(diff.max(axis=2)>=10).mean()))
        avg,peak=np.mean(samples,axis=0),np.max(samples,axis=0)
        print(label,'mean',avg,'worst',peak)
        assert peak[0]<1.0 and peak[1]<.02
    print(series,'passed, 720 frames and 2 south controls')
    raise SystemExit(0)
labels=('path','stair','slide','under') if stairs else ('path','waterline','slide','across') if bank else ('pond','reflection','pan','close') if pond else ('approach','crown','underneath','across')
for shot,label in enumerate(labels):
    diffs=[]
    sway=[]
    reflections=[]
    indices=range(90) if mirror or (spikes and shot==1) else (5,29,45,61,83)
    for index in indices:
        frame=f'{series}_{shot*90+index:04d}'
        old,new=(read(side,frame) for side in ('before','after'))
        changed=abs(old-new).max(axis=2)>=10
        if stairs:
            if shot==0:
                assert changed[256:399,990:1128].mean()<.002  # Listening stele.
                assert changed[419:454,866:1082].mean()<.002  # Tiles.
                assert changed[500:680,420:620].mean()<.002  # Player.
                assert changed[120:326,608:908].mean()>.05
        elif foliage:
            if shot==0:
                assert changed[:180].mean()<.001 and changed[675:].mean()<.001
            if shot==1:
                assert changed[:280].mean()<.0001  # Stele, sky and top half of the stalks.
                assert changed[610:642,899:973].mean()<.001  # Centre of the opaque pad.
            if shot==2:
                assert changed[:310].mean()<.0001
            if shot==3:
                assert changed[:350].mean()<.001 and changed[476:722,410:725].mean()<.001
        elif mirror:
            if shot==0:
                assert changed[:130].mean()<.001 and changed[675:].mean()<.001
            if shot==1:
                assert changed[:515].mean()<.0001  # Stems and stele above the water.
                assert changed[595:656,862:990].mean()<.001  # Opaque lily pad.
                centres=[]
                for x in (459,651):
                    y,u=changed[655:719,x-58:x+58].nonzero()
                    assert len(u)>150, f"Lost reflected stem in {frame}"
                    centres.append(float(u.mean()))
                reflections.append(centres)
            if shot==2:
                assert changed[:375].mean()<.0001  # Sliding camera, wall and leaves.
            if shot==3:
                assert changed[:350].mean()<.001  # The far trees and roof.
                assert changed[476:722,410:725].mean()<.001  # Central reflection.
        elif spikes:
            if shot==0:
                assert changed[:130].mean()<.001 and changed[675:].mean()<.001
            if shot==1:
                assert changed[57:172,809:876].mean()<.001  # Listening stele.
                assert changed[618:772,783:1122].mean()<.005  # Pads.
                assert changed[30:430,300:780].mean()>.01  # Stems and heads.
                assert changed[:32,300:780].mean()<.001, f"Clipped seed head in {frame}"
                # Above the leaves, isolate the two new heads by subtracting
                # the matching old shot. Both must remain visible in the wind.
                centres=[]
                for x in (390,679):
                    window=np.s_[:175,x-42:x+42]
                    mask=abs(old[window]-new[window]).max(axis=2)>20
                    y,u=mask.nonzero()
                    assert len(u)>850 and min(y)>32, frame
                    centres.append(float(u.mean()))
                sway.append(centres)
            if shot==3:
                assert changed[476:722,410:725].mean()<.001  # Central reflection.
        elif foot:
            if shot==0:
                assert changed[:130].mean()<.001 and changed[675:].mean()<.001
            if shot==1:
                assert changed[57:172,809:876].mean()<.001  # Listening stele.
                assert changed[434:570,333:756].mean()>.35
                assert changed[618:772,783:1122].mean()<.005  # Floating pads.
            if shot==2:
                assert changed[475:570,120:1160].mean()>.06
                assert changed[:245].mean()<.001
            if shot==3:
                assert changed[476:722,410:725].mean()<.001
        elif pads:
            if shot==0:
                assert changed[:130].mean()<.001 and changed[675:].mean()<.001
            if shot==1:
                assert changed[57:172,809:876].mean()<.01  # Listening stele.
                assert changed[434:538,333:756].mean()<.01  # Reed roots.
                assert changed[618:772,783:1122].mean()>.05
            if shot==2:
                assert .16<changed.mean()<.50
                if index==45:
                    # Open water between the pads, then all three vein hubs.
                    for x,y in ((500,310),(331,300),(630,501),(957,358)):
                        patch=np.s_[y-5:y+5,x-5:x+5]
                        assert new[patch].mean()>old[patch].mean()+20
                    assert changed[660:720,120:185].mean()<.01
            if shot==3:
                assert changed[476:722,410:725].mean()<.001  # Central reflection.
        elif bank:
            if shot==0:
                assert changed[:130].mean()<.001
                assert changed[675:].mean()<.001  # Interaction and keyboard hints.
                assert changed[405:460,445:572].mean()>.05
            if shot==1:
                assert changed[57:172,809:876].mean()<.01  # Listening stele.
                assert changed[434:592,333:756].mean()>.15  # Root contact on the water.
                assert changed[618:772,783:1122].mean()>.20  # Young pads.
            if shot==3:
                assert changed[:290].mean()<.001
                assert changed[476:722,410:725].mean()<.001  # Central ginkgo reflection.
                assert changed[423:529,56:293].mean()>.025  # Foreground bank.
        elif pond:
            if shot==0:
                assert changed[:380].mean()<.001
                assert changed[478:750,420:825].mean()>.045
            elif shot==1:
                assert changed[:135].mean()<.001
                assert changed[292:684,352:838].mean()>.05
        elif shot==0:
            assert changed[:110,907:].mean()<.001  # Objective panel.
            assert changed[:380,373:865].mean()>.18
        elif shot==3:
            assert changed[479:626,269:358].mean()<.005  # Listening stele.
        diffs.append(changed.mean())
    if reflections:
        span=np.ptp(reflections,axis=0)
        jump=np.max(abs(np.diff(reflections,axis=0)),axis=0)
        print("stem reflections, span and maximum frame step in pixels",np.round(span,2),np.round(jump,2))
        assert np.all((span>1)&(span<50)&(jump<12)),(span,jump)
    if sway:
        span=np.ptp(sway,axis=0)
        print('horizontal motion in pixels',np.round(span,2))
        assert np.all((span>2)&(span<35)),span
    print(label,'changed',np.round([min(diffs),max(diffs)] if spikes else diffs,5))
    if foliage:
        delta=np.max(abs(np.diff(diffs)))
        print(label,'largest step in changed fraction',round(delta,6))
        if stairs:
            assert min(diffs)>.004 and max(diffs)<.7 and delta<.05
        elif shot in (1,2):
            assert min(diffs)>.001 and max(diffs)<.24 and delta<.025
        else:
            assert max(diffs)<.015
    elif mirror:
        assert max(diffs)<.05
        if shot in (1,2):
            assert min(diffs)>.0001, "No visible reflection in close-up"
    elif spikes:
        if shot in (0,3):
            assert 0 < min(diffs) and max(diffs)<.01
        else:
            assert .005<min(diffs) and max(diffs)<.18
    elif foot:
        if shot in (0,3):
            assert .0005<min(diffs) and max(diffs)<.005
        elif shot==1:
            assert .04<min(diffs) and max(diffs)<.11
        else:
            assert .015<min(diffs) and max(diffs)<.25
    elif pads:
        if shot in (0,3):
            assert .0004<min(diffs) and max(diffs)<.004
        elif shot==1:
            assert .08<min(diffs) and max(diffs)<.18
    elif bank:
        assert min(diffs)>(.03 if shot in (1,2) else .0005)
    elif pond:
        assert min(diffs)>.005
    else:
        assert min(diffs)>(.10 if shot==2 else .01)
print(series if stairs else 'Yeying' if foliage else 'Suibo' if mirror else 'Pusui' if spikes else series,'passed, 720 frames and 2 south controls')

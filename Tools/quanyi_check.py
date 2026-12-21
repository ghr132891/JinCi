"""Check each gauge view, the northern control, coverage, and temporal variation."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image
import check_playtest as qa

parser=argparse.ArgumentParser(description=__doc__)
group=parser.add_mutually_exclusive_group()
group.add_argument('--lianyao',type=Path,help='drifting and static leaves in the south pools')
group.add_argument('--lianpan',type=Path,help='individual south pads compared with Puqing')
group.add_argument('--puqing',type=Path,help='south-only material compared with the full Pujing graph')
group.add_argument('--pujing',type=Path,help='paired mesh reflection study folder, compared to Puwen')
group.add_argument('--puwen',type=Path,help='paired reed study folder, compared to Lianxi')
parser.add_argument('--reference',type=Path,help='after.log from the preceding study')
group.add_argument('--lianxi',type=Path,help='paired lily study folder, compared to Quanyi')
parser.add_argument('--bench',type=Path,nargs='+')
args=parser.parse_args()
pads=args.lianpan or args.lianyao
mesh=args.pujing or args.puqing or pads
paired=args.lianxi or args.puwen or mesh
base=paired or Path(__file__).resolve().parents[1]/'Saved/Quanyi'
series=next((key.capitalize() for key in ('lianyao','lianpan','puqing','pujing','puwen','lianxi')
             if getattr(args,key)),'Quanyi')
beds=[]
paths={}
eyes=[(-16313.217,-4558.284,3863.609),(-15420,-5870,3802),(-13230,-6800,3720),
      (-12472,-6210,3733),(-14380,3980,3770)]
if pads:
    eyes[1:4]=[(-14567,-6528,3750),(-12408,-6434,3658),(-11194,-6472,3814)]
elif mesh:
    eyes[1:4]=[(-14634,-6550,3680),(-12536,-6350,3658),(-11494,-6350,3722)]
for side in ('before','after'):
    log=(base/(side+'.log')).read_text(errors='replace')
    assert f'JC_{series.upper()}_END frames=360 control=1' in log and 'LogExit: Exiting.' in log
    assert not re.search(r'JC_FAIL|: Error:|Fatal error:|Failed to compile Material',log)
    assert 'JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=14600 ao=68' in log
    assert 'JC_LIANGQUAN cups=SM_Liangquan water=M_LiangquanWater' in log
    qa.inspect_range(side,log)
    qa.inspect_springs(side,log,edition='Qiuying')
    if paired:
        from baiyu_check import bench, one, state
        cmd=one(r'LogInit: Command Line: (.+)',log).split()
        assert (f'-JinCiOld{series}' in cmd)==(side=='before')
        assert all(flag in cmd for flag in ('-JinCiQuanyiStudy',f'-JinCi{series}Study','-JinCiVerifyBeds','-fps=30'))
        qa.inspect_quanyi(side,log,lianxi=bool(args.puwen or mesh) or side=='after',
                          pujing=bool(args.puqing or (args.pujing and side=='after')),
                          puqing=bool(args.lianpan or (args.puqing and side=='after')),
                          lianpan=bool(args.lianyao or (args.lianpan and side=='after')),
                          lianyao=bool(args.lianyao) and side=='after')
        if args.lianyao:
            qa.inspect_pad_motion(side,log,enabled=side=='after')
            assert ('JC_LIANYAO_CHECK hubs=42 vertices=24570' in log)==(side=='after')
        if args.puwen or mesh:
            moving=765336 if mesh or side=='after' else 751656
            assert f'JC_QINGLU_CHECK moving={moving} moss=42512 invalid=0' in log
            assert 'JC_PUYING tufts=225 blades=2475 sheaths=900 heads=174' in log
        assert 'JC_QUANTING_LILIES count=45 mesh=SM_QuantingLily collision=0' in log
        geometry=re.findall(r'JC_BED_CHECK walk ([^\r\n]+)',log)
        assert [x.split()[0] for x in geometry]==list(map(str,range(40)))
        beds.append((geometry,state(log),one(r'JC_YUANCUI_CHECK ([^\r\n]+)',log)))
    else:
        qa.inspect_quanyi(side,log,enabled=side=='after')
    shots=re.findall(rf'JC_{series.upper()}_VIEW shot=(\d) eye=X=([-\d.]+) Y=([-\d.]+) Z=([-\d.]+) gauges=1',log)
    assert len(shots)==len(eyes)
    for i,(shot,x,y,z) in enumerate(shots):
        assert int(shot)==i and all(abs(float(a)-b)<.01 for a,b in zip((x,y,z),eyes[i]))
    paths[side]=base/side/'Saved'/series/side if paired else base/side
    qa.PROOF=paths[side]
    stamp=(base/side/'started').stat().st_mtime_ns
    assert len({qa.inspect_frame(f'{series}_{i:04d}',stamp,(1280,800)) for i in range(360)})==360
    qa.inspect_frame('North',stamp,(1280,800))


def read(side,name):
    with Image.open(paths[side]/(name+'.png')) as im:
        return np.asarray(im.convert('RGB'),dtype=np.int16)


if args.puwen:
    before,after=beds
    assert before[1:]==after[1:], 'tree or shadow state changed'
    assert [i for i,(a,b) in enumerate(zip(before[0],after[0])) if a!=b]==[36]
    assert before[0][36].startswith('36 verts=146782 indices=539304 hash=')
    assert after[0][36].startswith('36 verts=160462 indices=597192 hash=')
    if args.reference:
        reference=args.reference.read_text(errors='replace')
        assert 'JC_LIANXI_END frames=360 control=1' in reference
        qa.inspect_quanyi('reference',reference,lianxi=True)
        assert before==(re.findall(r'JC_BED_CHECK walk ([^\r\n]+)',reference),state(reference),
                        one(r'JC_YUANCUI_CHECK ([^\r\n]+)',reference))
        print('all 40 baseline beds matched 1.188, only ground 36 changed')
elif args.lianyao:
    assert beds[0]==beds[1], 'rest geometry, LOD or shadows changed'
    assert beds[0][0][36].startswith('36 verts=183226 indices=725712 hash=f2ea6293 ')
    if args.reference:
        reference=args.reference.read_text(errors='replace')
        assert 'JC_LIANPAN_END frames=360 control=1' in reference
        qa.inspect_quanyi('reference',reference,lianpan=True)
        assert beds[0]==(re.findall(r'JC_BED_CHECK walk ([^\r\n]+)',reference),state(reference),
                         one(r'JC_YUANCUI_CHECK ([^\r\n]+)',reference))
        print('matched 1.192 geometry, LOD and shadow state')
elif args.lianpan:
    before,after=beds
    assert before[1:]==after[1:], 'shadow or LOD changed'
    assert [k for k,(a,b) in enumerate(zip(before[0],after[0])) if a!=b]==[36]
    assert before[0][36].startswith('36 verts=160462 indices=597192 hash=0565c4e2 ')
    assert after[0][36].startswith('36 verts=183226 indices=725712 hash=f2ea6293 ')
    if args.reference:
        reference=args.reference.read_text(errors='replace')
        assert 'JC_PUQING_END frames=360 control=1' in reference
        qa.inspect_quanyi('reference',reference,puqing=True)
        assert before[0]==re.findall(r'JC_BED_CHECK walk ([^\r\n]+)',reference)
        assert before[2]==one(r'JC_YUANCUI_CHECK ([^\r\n]+)',reference)
        print('matched 1.191 baseline, only bed 36 changed')
elif mesh:
    assert beds[0]==beds[1], 'geometry, shadow or LOD changed'
    assert beds[0][0][36].startswith('36 verts=160462 indices=597192 hash=0565c4e2 ')
    if args.reference and args.puqing:
        reference=args.reference.read_text(errors='replace')
        assert 'JC_PUJING_END frames=360 control=1' in reference
        qa.inspect_quanyi('reference',reference,pujing=True)
        assert beds[0]==(re.findall(r'JC_BED_CHECK walk ([^\r\n]+)',reference),state(reference),
                         one(r'JC_YUANCUI_CHECK ([^\r\n]+)',reference))
        print('matched 1.190 beds, shadows and LOD')
    elif args.reference:
        reference=args.reference.read_text(errors='replace')
        assert 'JC_PUWEN_END frames=360 control=1' in reference
        qa.inspect_quanyi('reference',reference,lianxi=True)
        # Only shot 0 shares a camera with the historical capture. Compare
        # full LOD transitions within this pair and static meshes across builds.
        assert beds[0][0]==re.findall(r'JC_BED_CHECK walk ([^\r\n]+)',reference)
        assert beds[0][2]==one(r'JC_YUANCUI_CHECK ([^\r\n]+)',reference)
        assert state(log.split('JC_PUJING_VIEW shot=0')[0])==state(reference.split('JC_PUWEN_VIEW shot=0')[0])
        print('all 40 beds matched 1.189 in both sets')
elif args.lianxi:
    assert beds[0]==beds[1], 'geometry, shadow or LOD changed'
def leaf_track(im):
    # The fixed east camera sees six complete blades. Leave out the clipped
    # seventh blade so the image boundary cannot mask a vertical displacement.
    rows=[]
    for x0,y0,x1,y1 in [(515,65,700,227),(277,160,520,375),(530,234,804,480),
                         (757,159,910,286),(813,340,1023,530),(603,494,859,742)]:
        r,g,b=im[y0:y1,x0:x1].transpose(2,0,1)
        # Water is cyan. Split the two diagonally adjacent regions through
        # the empty channel between their edges, away from the moving rims.
        mask=(g>b+16)&(r>37)
        if x0 in (530,757):
            yy,xx=np.ogrid[y0:y1,x0:x1]
            mask&=(yy>1.28*(xx-770)+276) if x0==530 else (yy<1.28*(xx-770)+276)
        y,x=np.nonzero(mask)
        assert len(x)>7000 and x.min()>0 and y.min()>0 and x.max()<x1-x0-1 and y.max()<y1-y0-1
        rows.append((x.mean(),y.mean(),len(x)))
    return np.array(rows)


def check_tracks(tracks):
    old,new=np.array(tracks).transpose(1,0,2,3)
    span=lambda a:np.linalg.norm(np.ptp(a[:,:,:2],axis=0),axis=1)
    speed=np.linalg.norm(np.diff(new[:,:,:2],axis=0),axis=2)
    area=new[:,:,2]
    print('six pad centre ranges px',span(old).round(2),'->',span(new).round(2),
          'peak step %.3f, area range %.4f'%(speed.max(),(np.ptp(area,axis=0)/area.mean(axis=0)).max()))
    assert span(old).max()<1. and 2.<span(new).min() and span(new).max()<16.
    assert speed.max()<2. and (np.ptp(area,axis=0)/area.mean(axis=0)).max()<.06
    assert np.ptp(new[:,1,0]-new[:,3,0])>2., 'identical phases across the group'


north=abs(read('before','North')-read('after','North'))
print('North, fraction >=10',(north.max(axis=2)>=10).mean())
assert (north.max(axis=2)>=10).mean()<.001
regions=[
    ('walk',np.s_[332:346,510:663]),('basins',np.s_[464:590,116:588]),
    ('lotus',np.s_[376:734,156:490]),('shore',np.s_[500:725,10:294])]
if pads:
    regions[1:]=[('west',np.s_[245:565,345:935]),('centre',np.s_[240:565,240:1040]),
                 ('east',np.s_[150:650,325:955])]
elif mesh:
    regions[1:]=[('west',np.s_[434:704,579:967]),('centre',np.s_[468:750,315:965]),
                 ('east',np.s_[474:715,290:962])]
for j,(name,region) in enumerate(regions):
    values=[]
    detail=[]
    motion=[]
    prior=None
    prev=None
    for i in range(90*j,90*j+90):
        a,b=[read(s,f'{series}_{i:04d}') for s in ('before','after')]
        delta=abs(a-b).max(axis=2)
        # The copper cups and the visible parts of the three steles are
        # foreground geometry, separate from their distorted reflections.
        if j==0:
            assert (delta[274:389,:312]>=10).mean()<.001
            for tile in (np.s_[265:320,468:526],np.s_[265:310,657:703],np.s_[265:302,789:818]):
                assert (delta[tile]>=10).mean()<.001
        if j==1 and not mesh:
            assert (delta[280:381,:810]>=10).mean()<.001
        if args.lianxi and j==2:
            # The bud stalk meets the water near (680,529).
            flowers=np.stack([im[447:581,518:903] for im in (a,b)])
            if prior is not None:
                motion.append(abs(flowers-prior).mean(axis=(1,2,3)))
            prior=flowers
            crops=[im[527:540,663:698].mean() for im in (a,b)]
            detail.append([*crops,delta[447:581,518:903].mean(),
                           (delta[380:680,82:315]>=10).mean()])
        if args.puwen and j==3:
            # The foreground brown spike moves through this crop. Track
            # coverage as well as RGB variation to catch sudden loss of tips.
            heads=np.stack([im[304:440,634:728] for im in (a,b)])
            r,g,blue=heads.transpose(3,0,1,2)
            count=((r>g+30)&(g>blue+8)&(r>93)).sum(axis=(1,2))
            detail.append([*count,(delta[170:600,314:985]>=10).mean()])
            if prior is not None:
                motion.append(abs(heads-prior).mean(axis=(1,2,3)))
            prior=heads
        if args.lianyao and j==3:
            detail.append([leaf_track(a),leaf_track(b)])
        if mesh and j:
            water=np.stack([im[region] for im in (a,b)])
            if prior is not None:
                motion.append(abs(water-prior).mean(axis=(1,2,3)))
            prior=water
        pixels=b[region]
        change=0 if prev is None else abs(pixels-prev).mean()
        prev=pixels
        values.append([delta[region].mean(),(delta[region]>=8).mean(),change,
                       (delta[:275]>=10).mean(),(delta>=10).mean()])
    v=np.array(values)
    print(name,'delta, fraction >=8, motion, top, whole',v.mean(axis=0),'motion p95',np.percentile(v[:,2],95))
    if mesh:
        if args.puqing:
            print('worst frame, region mean delta %.5f, whole fraction >=10 %.7f'%
                  (v[:,0].max(),v[:,4].max()))
            assert v[:,0].max()<.5 and v[:,4].max()<.001, 'visible change in optimised material'
        if j:
            a95,b95=np.percentile(motion,95,axis=0)
            print('water motion p95 %.3f -> %.3f, peak %.3f -> %.3f'%
                  (a95,b95,*np.max(motion,axis=0)))
            if args.lianyao:
                if j==3:
                    check_tracks(detail)
                assert v[:,1].mean()>.003 and .01<b95 and np.max(motion,axis=0)[1]<2.5*b95
            elif args.lianpan:
                assert v[:,1].mean()>.08 and b95>.01
                assert max(x[1] for x in motion)<2.5*b95
            elif args.puqing:
                assert .97*a95<b95<1.03*a95
            else:
                assert v[:,1].mean()>.02 and .01<b95<1.7*a95
            if not pads:
                assert max(x[1] for x in motion)<2.5*a95
        else:
            assert v[:,4].max()<.001
    elif args.puwen:
        if j==2:
            assert v[:,4].max()<.001, 'lily shot changed'
        if j==3:
            counts=np.asarray(detail)
            a95,b95=np.percentile(motion,95,axis=0)
            print('spike pixels mean',counts[:,:2].mean(axis=0),'min',counts[:,:2].min(axis=0),
                  'motion p95',a95,b95,'bank delta',counts[:,2].mean())
            assert counts[:,:2].min()>1500 and counts[:,2].min()>.18
            assert np.abs(np.diff(counts[:,1])).max()<450
            assert .05<b95<1.6*a95 and max(x[1] for x in motion)<2.5*a95
    elif args.lianxi:
        if detail:
            old,new,change,outside=np.mean(detail,axis=0)
            print('stem RGB mean %.3f -> %.3f, lily delta %.3f, open water fraction %.6f'%
                  (old,new,change,outside))
            assert new>old+2 and change>1 and outside<.005
            a95,b95=np.percentile(motion,95,axis=0)
            print('lily motion p95 %.3f -> %.3f'%(a95,b95))
            assert .01<b95<1.25*a95 and max(x[1] for x in motion)<2*a95
        assert v[:,4].max()<(.09 if j==2 else .03)
    else:
        assert v[:,0].mean()>2. and v[:,1].mean()>.04
    assert .01<v[1:,2].mean()<(35 if mesh and j==2 else 12)
    if j==0 or (j==1 and not pads): assert v[:,3].max()<.003
    if j==0: assert v[:,4].max()<.025

if args.bench:
    assert paired
    bench(args.bench,study=series)

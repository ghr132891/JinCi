"""Check each gauge view, the northern control, coverage, and temporal variation."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image
import check_playtest as qa

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--lianxi',type=Path,help='paired lily study folder, compared to Quanyi')
parser.add_argument('--bench',type=Path,nargs='+')
args=parser.parse_args()
base=args.lianxi or Path(__file__).resolve().parents[1]/'Saved/Quanyi'
series='Lianxi' if args.lianxi else 'Quanyi'
beds=[]
paths={}
eyes=[(-16313.217,-4558.284,3863.609),(-15420,-5870,3802),(-13230,-6800,3720),
      (-12472,-6210,3733),(-14380,3980,3770)]
for side in ('before','after'):
    log=(base/(side+'.log')).read_text(errors='replace')
    assert f'JC_{series.upper()}_END frames=360 control=1' in log and 'LogExit: Exiting.' in log
    assert not re.search(r'JC_FAIL|: Error:|Fatal error:|Failed to compile Material',log)
    assert 'JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=14600 ao=68' in log
    assert 'JC_LIANGQUAN cups=SM_Liangquan water=M_LiangquanWater' in log
    qa.inspect_range(side,log)
    qa.inspect_springs(side,log,edition='Qiuying')
    if args.lianxi:
        from baiyu_check import bench, one, state
        cmd=one(r'LogInit: Command Line: (.+)',log).split()
        assert ('-JinCiOldLianxi' in cmd)==(side=='before')
        assert all(flag in cmd for flag in ('-JinCiQuanyiStudy','-JinCiLianxiStudy','-JinCiVerifyBeds','-fps=30'))
        qa.inspect_quanyi(side,log,lianxi=side=='after')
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
    paths[side]=base/side/'Saved'/series/side if args.lianxi else base/side
    qa.PROOF=paths[side]
    stamp=(base/side/'started').stat().st_mtime_ns
    assert len({qa.inspect_frame(f'{series}_{i:04d}',stamp,(1280,800)) for i in range(360)})==360
    qa.inspect_frame('North',stamp,(1280,800))


def read(side,name):
    with Image.open(paths[side]/(name+'.png')) as im:
        return np.asarray(im.convert('RGB'),dtype=np.int16)


if args.lianxi:
    assert beds[0]==beds[1], 'geometry, shadow or LOD changed'
north=abs(read('before','North')-read('after','North'))
print('North, fraction >=10',(north.max(axis=2)>=10).mean())
assert (north.max(axis=2)>=10).mean()<.001
for j,(name,region) in enumerate([
    ('walk',np.s_[332:346,510:663]),('basins',np.s_[464:590,116:588]),
    ('lotus',np.s_[376:734,156:490]),('shore',np.s_[500:725,10:294])]):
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
        if j==1:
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
        pixels=b[region]
        change=0 if prev is None else abs(pixels-prev).mean()
        prev=pixels
        values.append([delta[region].mean(),(delta[region]>=8).mean(),change,
                       (delta[:275]>=10).mean(),(delta>=10).mean()])
    v=np.array(values)
    print(name,'delta, fraction >=8, motion, top, whole',v.mean(axis=0),'motion p95',np.percentile(v[:,2],95))
    if args.lianxi:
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
    assert .01<v[1:,2].mean()<12
    if j in (0,1): assert v[:,3].max()<.003
    if j==0: assert v[:,4].max()<.025

if args.bench:
    assert args.lianxi
    bench(args.bench,lianxi=True)

"""Match gameplay turn, wind and west gallery travel across both UE captures."""
from pathlib import Path
import re
import sys

import numpy as np
from PIL import Image
import check_playtest as qa

yunbai='--yunbai' in sys.argv
zhiya=yunbai or '--zhiya' in sys.argv
xiye=zhiya or '--xiye' in sys.argv
genpan='--genpan' in sys.argv or xiye
cezhi='--cezhi' in sys.argv or genpan
series='Yunbai' if yunbai else 'Zhiya' if zhiya else 'Xiye' if xiye else 'Genpan' if genpan else 'Cezhi' if cezhi else 'Xibai'
base=Path(__file__).resolve().parents[1]/'Saved'/series
poses=[]
for side in ('before','after'):
    log=(base/(side+'.log')).read_text(errors='replace')
    assert not re.search(r'JC_FAIL|: Error:|Fatal error:|Failed to compile Material',log)
    assert 'JC_XIBAI_END frames=270 shadows=6' in log and 'LogExit: Exiting.' in log
    assert 'JC_READY 13 linked pieces' in log
    assert 'JC_LIGHT region=court sun=9.05 yaw=34.0 csm=13800 ao=68' in log
    qa.inspect_grove(side,log)
    qa.inspect_outer_crowns(side,log,yunbai and side=='after')
    qa.inspect_west(side,log,enabled=cezhi or side=='after',cezhi=genpan or (cezhi and side=='after'))
    qa.inspect_fenting(side,log,genpan=xiye or (genpan and side=='after'),xiye=zhiya or (xiye and side=='after'),zhiya=yunbai or (zhiya and side=='after'))
    qa.inspect_court_shadows(side,log)
    qa.inspect_bank(log,huitan=True,split=True)
    rows=re.findall(r'JC_XIBAI_VIEW frame=(\d+) pos=X=([-\d.]+) Y=([-\d.]+) Z=([-\d.]+) yaw=([-\d.]+)',log)
    assert len(rows)==270,(side,len(rows))
    for i,(frame,x,y,z,yaw) in enumerate(rows):
        assert int(frame)==i
        t=i%90/89
        t=t*t*(3-2*t)
        if i<90:
            assert abs(float(yaw)+39*t)<.01,(side,i,yaw)
        else:
            expected=(-3840,-1780,868) if i<180 else (-2530-530*t,-3190,359)
            if genpan and i<180:
                expected=(-4090,-4300,246) if xiye else (-3980-180*t,-4210+180*t,267)
            if yunbai and i<180:
                expected=(-5350,-3400,964)
            assert all(abs(float(a)-b)<.01 for a,b in zip((x,y,z),expected)),(side,i,x,y,z)
    poses.append(rows)
    qa.PROOF=base/side
    start=(qa.PROOF/'started').stat().st_mtime_ns
    assert len({qa.inspect_frame(f'{series}_{i:04d}',start,(1280,800)) for i in range(270)})==270
assert poses[0]==poses[1]


def read(side,i):
    with Image.open(base/side/f'{series}_{i:04d}.png') as im:
        return np.asarray(im.convert('L'),dtype=np.int16)


def shrub_light(side):
    # Interior of the same foreground shrub in the 41-degree close shot.
    # Report the warm highlights alongside visible green to catch darkening.
    stats=[]
    for i in range(90,180,3):
        with Image.open(base/side/f'{series}_{i:04d}.png') as im:
            patch=np.asarray(im.convert('RGB'),np.int16)[110:620,350:790]
        r,g,b=patch.transpose(2,0,1)
        stats.append([((r>171)&(g>154)&(b+29<g)).mean(),((g>r+10)&(g>b+12)).mean()])
    return np.mean(stats,axis=0)


if zhiya and not yunbai:
    prior,updated=map(shrub_light,('before','after'))
    print('warm highlights and green coverage',prior,updated)
    assert 0<prior[0] and updated[0]<prior[0] and updated[1]>.90*prior[1]>0


for j,shot in enumerate(('turn','canopy' if yunbai else 'leaves' if xiye else 'roots' if genpan else 'fork','gallery')):
    values=[]
    for i in range(j*90,j*90+90):
        delta=abs(read('after',i)-read('before',i))
        values.append([delta.mean(),(delta>=10).mean(),(delta>=40).mean()])
    a=np.asarray(values)
    print(shot,'mean, fraction >=10, fraction >=40',a.mean(axis=0).round(7),'peak',a.max(axis=0).round(7))
    if not cezhi:
        assert a[:,0].max()<1. and a[:,1].max()<.015 and a[:,2].max()<.003
    elif shot=='turn':
        # Same unobstructed view through the gate before the player turns.
        assert a[0,1]<.001 and a[:,1].max()<.10
    elif shot=='canopy':
        assert .045<a[:,1].mean()<.95 and a[:,0].max()<90
        for side in ('before','after'):
            still=read(side,135)
            assert 10<still.mean()<220 and still.std()>15
            motion=np.array([(abs(read(side,i)-read(side,i+15))>=10).mean() for i in range(90,165,5)])
            print(side,'crown motion',motion.mean(),motion.max())
            if side=='after': assert .001<motion.mean()<.75
    elif shot=='leaves':
        assert .035<a[:,1].mean()<.9 and a[:,0].max()<68
        for side in ('before','after'):
            crop=read(side,135)[100:700,250:1030]
            assert 10<crop.mean()<175 and crop.std()>8
        for side in ('before','after'):
            motion=np.array([(abs(read(side,i)-read(side,i+15))>=10).mean() for i in range(90,165,5)])
            print(side,'15-frame motion',motion.mean(),motion.max())
            if zhiya or side=='after': assert motion.mean()>.004 and motion.max()<.65
    elif shot=='roots':
        assert .03<a[:,1].mean()<.85 and a[:,0].max()<65
        for side in ('before','after'):
            for i in (90,135,179):
                crop=read(side,i)[190:680,300:980]
                assert 10<crop.mean()<155 and crop.std()>8
    elif shot=='fork':
        assert .08<a[:,1].mean()<.93 and a[:,0].max()<55
        for side in ('before','after'):
            still=read(side,90)
            assert 16<still.mean()<145 and still.std()>12
    else:
        assert .001<a[:,1].mean()<.32 and a[:,0].max()<21
for side in (('after',) if xiye and not zhiya else ('before','after')):
    assert (abs(read(side,90)-read(side,160))>=10).mean()>.001

if yunbai:
    # Keep the white wall clear below the new moving crowns throughout the dolly.
    for side in ('before','after'):
        gaps=[]
        for i in range(180,270):
            wall=read(side,i)[380:536,485:620]
            gaps.append((wall<44).sum())
        print(side,'west wall dark pixels, max',max(gaps))
        assert max(gaps)==0

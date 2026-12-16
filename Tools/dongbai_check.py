"""Compare the playable entrance, the wall canopy, and the hall skyline."""
from pathlib import Path
import re

import numpy as np
from PIL import Image
import check_playtest as qa

base=Path(__file__).resolve().parents[1]/'Saved/Dongbai'
poses=[]
for side in ('before','after'):
    log=(base/(side+'.log')).read_text(errors='replace')
    assert not re.search(r'JC_FAIL|: Error:|Fatal error:|Failed to compile Material',log)
    assert 'JC_XIBAI_END frames=270 shadows=6' in log and 'LogExit: Exiting.' in log
    assert 'JC_READY 13 linked pieces' in log
    assert 'JC_LIGHT region=court sun=9.05 yaw=34.0 csm=13800 ao=68' in log
    qa.inspect_grove(side,log)
    qa.inspect_outer_crowns(side,log,True,east=side=='after')
    qa.inspect_west(side,log,cezhi=True)
    qa.inspect_fenting(side,log,zhiya=True)
    qa.inspect_court_shadows(side,log)
    qa.inspect_bank(log,huitan=True,split=True,xilan=True,chuiman=True,wangchi=True,qingwu=True)
    qa.inspect_stairs(side,log)
    cameras=re.findall(r'JC_ART_CAMERA eye=([^\r\n]+)',log)
    assert cameras==['X=5550.000 Y=-3550.000 Z=2200.000 target=X=7150.000 Y=-3550.000 Z=2952.000 fov=68.0',
                     'X=1500.000 Y=2570.000 Z=1610.000 target=X=4700.000 Y=980.000 Z=1980.000 fov=71.0'],cameras
    rows=re.findall(r'JC_XIBAI_VIEW frame=(\d+) pos=X=([-\d.]+) Y=([-\d.]+) Z=([-\d.]+) yaw=([-\d.]+)',log)
    assert len(rows)==270,(side,len(rows))
    for i,(frame,x,y,z,yaw) in enumerate(rows):
        assert int(frame)==i
        t=(i%90)/89
        t=t*t*(3-2*t)
        eye=((-4593.923,84,673.609),(5550,-3550,2200),(1500,2570-1230*t,1610))[i//90]
        assert all(abs(float(a)-b)<.01 for a,b in zip((x,y,z),eye)),(side,i,x,y,z)
        if i<90: assert abs(float(yaw))<.01
    poses.append(rows)
    qa.PROOF=base/side
    start=(qa.PROOF/'started').stat().st_mtime_ns
    assert len({qa.inspect_frame(f'Dongbai_{i:04d}',start,(1280,800)) for i in range(270)})==270
assert poses[0]==poses[1]


def read(side,i):
    with Image.open(base/side/f'Dongbai_{i:04d}.png') as im:
        return np.asarray(im.convert('L'),dtype=np.int16)


for j,shot in enumerate(('entrance','canopy','roof')):
    values=[]
    entrance=[]
    for i in range(j*90,j*90+90):
        delta=abs(read('after',i)-read('before',i))
        if j==0:
            # Crop the skyline separately from the plaque and open water.
            entrance.append([(delta[78:140,438:784]>=10).mean(),delta[253:288,590:675].max(),
                             delta[350:417,345:800].max()])
        values.append([delta.mean(),(delta>=10).mean(),(delta>=40).mean(),(delta[420:]>=10).mean()])
    a=np.asarray(values)
    print(shot,'mean, fraction >=10, fraction >=40, lower >=10',a.mean(axis=0),'peak',a.max(axis=0))
    if j==0:
        assert a[:,1].max()<.12 and a[:,3].max()<.025
        region=np.array(entrance)
        print('skyline fraction >=10, plaque peak, water peak',region[:,0].mean(),*region[:,1:].max(axis=0))
        assert region[:,0].mean()>.04 and region[:,1:].max()<10
    elif j==1:
        assert .045<a[:,1].mean()<.95 and a[:,0].max()<90
        for side in ('before','after'):
            still=read(side,135)
            assert 10<still.mean()<220 and still.std()>15
            motion=np.array([(abs(read(side,i)-read(side,i+15))>=10).mean() for i in range(90,165,5)])
            print(side,'canopy motion',motion.mean(),motion.max())
            if side=='after': assert .001<motion.mean()<.75
    else:
        assert .001<a[:,1].mean()<.6

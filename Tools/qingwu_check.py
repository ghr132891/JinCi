"""Check the water at the entrance, during the glide, and through drawdown."""
from pathlib import Path
import re

import numpy as np
from PIL import Image
import check_playtest as qa

base=Path(__file__).resolve().parents[1]/'Saved/Qingwu'
poses=[]
for side in ('before','after'):
    log=(base/(side+'.log')).read_text(errors='replace')
    assert not re.search(r'JC_FAIL|: Error:|Fatal error:|Failed to compile Material',log)
    assert 'JC_QINGWU_END frames=270' in log and 'LogExit: Exiting.' in log
    assert 'JC_READY 13 linked pieces' in log and '-JinCiMistProbe' not in log
    assert 'JC_LIGHT region=court sun=9.05 yaw=34.0 csm=13800 ao=68' in log
    qa.inspect_grove(side,log)
    qa.inspect_outer_crowns(side,log,True)
    qa.inspect_west(side,log,cezhi=True)
    qa.inspect_fenting(side,log,zhiya=True)
    qa.inspect_court_shadows(side,log)
    qa.inspect_bank(log,huitan=True,split=True,xilan=True,chuiman=True,wangchi=True,qingwu=side=='after')
    qa.inspect_stairs(side,log)
    cameras=re.findall(r'JC_ART_CAMERA eye=([^\r\n]+)',log)
    assert cameras==['X=-3710.000 Y=0.000 Z=625.000 target=X=2500.000 Y=0.000 Z=235.000 fov=79.0',
                     'X=-3410.000 Y=-475.000 Z=770.000 target=X=1120.000 Y=840.000 Z=26.000 fov=70.0'],cameras
    rows=re.findall(r'JC_QINGWU_VIEW frame=(\d+) shot=(\d) eye=X=([-\d.]+) Y=([-\d.]+) Z=([-\d.]+) tide=([-\d.]+) wet=([-\d.]+) surface=(\S+)',log)
    assert len(rows)==270,(side,len(rows))
    for i,(frame,shot,x,y,z,tide,wet,surface) in enumerate(rows):
        assert int(frame)==i and int(shot)==i//90
        assert surface==('M_QingwuPool' if side=='after' else 'M_XilanPool'),(side,i,surface)
        t=(i%90)/89
        eye=((-4593.923,84,673.609),(-3710+1170*t,0,625-80*t),(-3410,-475,770))[i//90]
        assert all(abs(float(a)-b)<.01 for a,b in zip((x,y,z),eye)),(side,i,x,y,z)
        level=125.-(955.*t*t*(3-2*t) if i>=180 else 0.)
        assert abs(float(tide)-level)<.01 and abs(float(wet)-level)<.01,(i,tide,wet,level)
    poses.append([row[:-1] for row in rows])
    qa.PROOF=base/side
    start=(qa.PROOF/'started').stat().st_mtime_ns
    assert len({qa.inspect_frame(f'Qingwu_{i:04d}',start,(1280,800)) for i in range(270)})==270
assert poses[0]==poses[1]


def read(side,i):
    with Image.open(base/side/f'Qingwu_{i:04d}.png') as im:
        return np.asarray(im.convert('L'),dtype=np.int16)


for j,shot in enumerate(('entrance','glide','drain')):
    delta=[]
    for i in range(90*j,90*(j+1)):
        d=abs(read('before',i)-read('after',i))
        delta.append([d.mean(),(d>=10).mean(),d[:295].mean(),d[355:419,335:800].mean()])
    a=np.array(delta)
    print(shot,'mean, fraction >=10, top, water',a.mean(axis=0),'peak',a.max(axis=0))
    assert a[:,0].max()<12 and a[:,1].max()<.35
    if j==0: assert a[:,3].mean()>.7 and a[:,2].mean()<.5
    if j==2: assert a[-1,0]<.7

# Measure spatially coherent edges separate from local changes in the ripples.
metrics=[]
for side in ('before','after'):
    water=np.stack([read(side,i)[358:417,335:800] for i in range(90)])
    average=water.mean(axis=0)
    change=abs(water[:-15]-water[15:]).mean()
    grad=np.diff(average,axis=0)
    print(side,'mean, change over 0.5s, strongest median row step (380-396), largest 8-row transition',
          water.mean(),change,abs(np.median(grad[22:39],axis=1)).max(),
          abs(average[8:]-average[:-8]).mean(axis=1)[18:36].max())
    adjacent=abs(np.diff(water,axis=0))
    print(side,'adjacent mean and p99',adjacent.mean(),np.percentile(adjacent,99))
    metrics.append((water.mean(),change,abs(average[8:]-average[:-8]).mean(axis=1)[18:36].max()))
    assert .2<change<35 and 35<water.mean()<180
    assert adjacent.mean()<2 and np.percentile(adjacent,99)<16
before,after=metrics
assert abs(before[0]-after[0])<5 and after[1]>before[1] and after[2]<before[2]

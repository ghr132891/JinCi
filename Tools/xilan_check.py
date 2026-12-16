"""Match the playable turn, high-water reflections and falling tide."""
from pathlib import Path
import re
import sys

import numpy as np
from PIL import Image
import check_playtest as qa

vines='--chuiman' in sys.argv
series='Chuiman' if vines else 'Xilan'
base=Path(__file__).resolve().parents[1]/'Saved'/series
poses=[]
for side in ('before','after'):
    log=(base/(side+'.log')).read_text(errors='replace')
    assert not re.search(r'JC_FAIL|: Error:|Fatal error:|Failed to compile Material',log)
    assert 'JC_XILAN_END frames=270' in log and 'LogExit: Exiting.' in log
    assert 'JC_READY 13 linked pieces' in log
    assert 'JC_LIGHT region=court sun=9.05 yaw=34.0 csm=13800 ao=68' in log
    qa.inspect_grove(side,log)
    qa.inspect_outer_crowns(side,log,True)
    qa.inspect_west(side,log,cezhi=True)
    qa.inspect_fenting(side,log,zhiya=True)
    qa.inspect_court_shadows(side,log)
    qa.inspect_bank(log,huitan=True,split=True,xilan=vines or side=='after',chuiman=vines and side=='after')
    qa.inspect_stairs(side,log)
    cameras=re.findall(r'JC_ART_CAMERA eye=([^\r\n]+)',log)
    assert cameras==['X=-2370.000 Y=-2625.000 Z=213.500 target=X=-2046.000 Y=-2950.000 Z=171.000 fov=56.0',
                     'X=-2210.000 Y=-2450.000 Z=380.000 target=X=-2080.000 Y=-2900.000 Z=20.000 fov=63.0']
    rows=re.findall(r'JC_XILAN_VIEW frame=(\d+) pos=X=([-\d.]+) Y=([-\d.]+) Z=([-\d.]+) yaw=([-\d.]+) tide=([-\d.]+) wet=([-\d.]+) surface=(\S+)',log)
    assert len(rows)==270,(side,len(rows))
    for i,(frame,x,y,z,yaw,tide,wet,surface) in enumerate(rows):
        assert int(frame)==i and surface==('M_XilanPool' if vines or side=='after' else 'M_HuitanPool'),(side,i,surface)
        t=(i%90)/89
        t=t*t*(3-2*t)
        expected=((-4200,0,502.15),(-2370,-2625,213.5),(-2210,-2450,380))[i//90]
        assert all(abs(float(a)-b)<.01 for a,b in zip((x,y,z),expected)),(side,i,x,y,z)
        if i<90: assert abs(float(yaw)+39*t)<.01
        level=125.-(955.*t if i>=180 else 0.)
        assert abs(float(tide)-level)<.01 and abs(float(wet)-level)<.01,(i,tide,wet,level)
    poses.append([row[:-1] for row in rows])
    qa.PROOF=base/side
    start=(qa.PROOF/'started').stat().st_mtime_ns
    assert len({qa.inspect_frame(f'{series}_{i:04d}',start,(1280,800)) for i in range(270)})==270
assert poses[0]==poses[1]


def read(side,i):
    with Image.open(base/side/f'{series}_{i:04d}.png') as im:
        return np.asarray(im.convert('L'),dtype=np.int16)


for j,shot in enumerate(('turn','high','drain')):
    delta=[]
    for i in range(90*j,90*(j+1)):
        difference=abs(read('before',i)-read('after',i))
        delta.append([difference.mean(),(difference>=10).mean(),difference[:315].mean(),difference[535:].mean()])
    a=np.array(delta)
    print(shot,'mean, fraction >=10, top, bottom',a.mean(axis=0),'peak',a.max(axis=0))
    if vines:
        if shot=='drain':
            assert a[:,2].mean()>.6 and a[:,3].mean()<.5
            for side in ('before','after'):
                motion=[np.mean(abs(read(side,i)[:315]-read(side,i+15)[:315])) for i in range(210,255,5)]
                print(side,'leaf 15-frame change',np.mean(motion))
                assert .03<np.mean(motion)<15
        elif shot=='high':
            # At eye level the vine below the first rush occupies the lower left.
            bank=[abs(read('before',i)-read('after',i))[490:645,:340].mean() for i in range(90,180,5)]
            print('high bank patch mean',np.mean(bank))
            assert np.mean(bank)>1 and a[:,2].mean()<.5 and a[:,1].max()<.35
        else:
            assert a[:,0].max()<4 and a[:,1].max()<.08
    elif shot=='high':
        assert a[:,3].mean()>.4 and a[:,2].mean()<.5 and a[:,1].mean()<.37
        for side in ('before','after'):
            assert read(side,135)[535:].std()>8
            movement=[np.mean(abs(read(side,i)[535:]-read(side,i+15)[535:])) for i in range(90,165,5)]
            print(side,'15-frame ripple change',np.mean(movement))
            assert .2<np.mean(movement)<50
    elif shot=='drain':
        assert a[:25,0].mean()>.08 and a[-1,0]<1.
    else:
        assert a[:,0].max()<4 and a[:,1].max()<.08

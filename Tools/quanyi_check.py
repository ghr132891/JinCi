"""Check each gauge view, the northern control, coverage, and temporal variation."""
from pathlib import Path
import re

import numpy as np
from PIL import Image
import check_playtest as qa

base=Path(__file__).resolve().parents[1]/'Saved/Quanyi'
eyes=[(-16313.217,-4558.284,3863.609),(-15420,-5870,3802),(-13230,-6800,3720),
      (-12472,-6210,3733),(-14380,3980,3770)]
for side in ('before','after'):
    log=(base/(side+'.log')).read_text(errors='replace')
    assert 'JC_QUANYI_END frames=360 control=1' in log and 'LogExit: Exiting.' in log
    assert not re.search(r'JC_FAIL|: Error:|Fatal error:|Failed to compile Material',log)
    assert 'JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=14600 ao=68' in log
    assert 'JC_LIANGQUAN cups=SM_Liangquan water=M_LiangquanWater' in log
    qa.inspect_range(side,log)
    qa.inspect_springs(side,log,edition='Qiuying')
    qa.inspect_quanyi(side,log,enabled=side=='after')
    shots=re.findall(r'JC_QUANYI_VIEW shot=(\d) eye=X=([-\d.]+) Y=([-\d.]+) Z=([-\d.]+) gauges=1',log)
    assert len(shots)==len(eyes)
    for i,(shot,x,y,z) in enumerate(shots):
        assert int(shot)==i and all(abs(float(a)-b)<.01 for a,b in zip((x,y,z),eyes[i]))
    qa.PROOF=base/side
    stamp=(qa.PROOF/'started').stat().st_mtime_ns
    assert len({qa.inspect_frame(f'Quanyi_{i:04d}',stamp,(1280,800)) for i in range(360)})==360
    qa.inspect_frame('North',stamp,(1280,800))


def read(side,name):
    with Image.open(base/side/(name+'.png')) as im:
        return np.asarray(im.convert('RGB'),dtype=np.int16)


north=abs(read('before','North')-read('after','North'))
print('North, fraction >=10',(north.max(axis=2)>=10).mean())
assert (north.max(axis=2)>=10).mean()<.001
for j,(name,region) in enumerate([
    ('walk',np.s_[332:346,510:663]),('basins',np.s_[464:590,116:588]),
    ('lotus',np.s_[376:734,156:490]),('shore',np.s_[500:725,10:294])]):
    values=[]
    prev=None
    for i in range(90*j,90*j+90):
        a,b=[read(s,f'Quanyi_{i:04d}') for s in ('before','after')]
        delta=abs(a-b).max(axis=2)
        # The copper cups and the visible parts of the three steles are
        # foreground geometry, separate from their distorted reflections.
        if j==0:
            assert (delta[274:389,:312]>=10).mean()<.001
            for tile in (np.s_[265:320,468:526],np.s_[265:310,657:703],np.s_[265:302,789:818]):
                assert (delta[tile]>=10).mean()<.001
        if j==1:
            assert (delta[280:381,:810]>=10).mean()<.001
        pixels=b[region]
        change=0 if prev is None else abs(pixels-prev).mean()
        prev=pixels
        values.append([delta[region].mean(),(delta[region]>=8).mean(),change,
                       (delta[:275]>=10).mean(),(delta>=10).mean()])
    v=np.array(values)
    print(name,'delta, fraction >=8, motion, top, whole',v.mean(axis=0),'motion p95',np.percentile(v[:,2],95))
    assert v[:,0].mean()>2. and v[:,1].mean()>.04
    assert .01<v[1:,2].mean()<12
    if j in (0,1): assert v[:,3].max()<.003
    if j==0: assert v[:,4].max()<.025

"""Validate gallery transforms, inspect the former gap and protect gauge readability."""
from pathlib import Path
import re

import numpy as np
from PIL import Image
import check_playtest as qa

base=Path(__file__).resolve().parents[1]/'Saved/Chengyan'
eyes=[(-16313.217,-4558.284,3863.609),(-15420,-5870,3802),(-14400,-8050,4115),
      (-17000,-8850,4020),(-14380,3980,3770)]
for side in ('before','after'):
    log=(base/(side+'.log')).read_text(errors='replace')
    assert 'JC_CHENGYAN_END frames=360 control=1' in log and 'LogExit: Exiting.' in log
    assert not re.search(r'JC_FAIL|: Error:|Fatal error:|Failed to compile Material',log)
    assert 'JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=14600 ao=68' in log
    assert 'JC_LIANGQUAN cups=SM_Liangquan water=M_LiangquanWater' in log
    qa.inspect_range(side,log)
    qa.inspect_walls(side,log)
    qa.inspect_springs(side,log,edition='Qiuying')
    qa.inspect_quanyi(side,log)
    qa.inspect_chengyan(side,log,enabled=side=='after')
    shots=re.findall(r'JC_CHENGYAN_VIEW shot=(\d) eye=X=([-\d.]+) Y=([-\d.]+) Z=([-\d.]+) gauges=1',log)
    assert len(shots)==len(eyes)
    for i,(shot,x,y,z) in enumerate(shots):
        assert int(shot)==i and all(abs(float(a)-b)<.01 for a,b in zip((x,y,z),eyes[i]))
    qa.PROOF=base/side
    stamp=(qa.PROOF/'started').stat().st_mtime_ns
    assert len({qa.inspect_frame(f'Chengyan_{i:04d}',stamp,(1280,800)) for i in range(360)})==360
    qa.inspect_frame('North',stamp,(1280,800))


def read(side,name):
    with Image.open(base/side/(name+'.png')) as im:
        return np.asarray(im.convert('RGB'),dtype=np.int16)


north=abs(read('before','North')-read('after','North'))
assert (north.max(axis=2)>=10).mean()<.001
for j,name in enumerate(('walk','basins','brackets','rafters')):
    values=[]
    for i in range(90*j,90*j+90):
        a,b=[read(side,f'Chengyan_{i:04d}') for side in ('before','after')]
        delta=abs(a-b).max(axis=2)
        coverage=(delta>=10).mean()
        if j<2:
            # Count formerly bright background pixels now covered by dark
            # framing. Exclude sky, stone path, copper cups and pond surfaces.
            region=np.s_[180:257,:780] if j==0 else np.s_[206:305,:730]
            closed=((a[region].min(axis=2)>90)&(b[region].max(axis=2)<80)).sum()
            assert closed>700 and coverage<.035,(name,i,closed,coverage)
            assert (delta[324:]>=10).mean()<.002 and (delta[:110]>=10).mean()<.002
            if j==0:
                assert (delta[270:385,:310]>=10).mean()<.001
            values.append(closed)
        else:
            assert coverage>.18,(name,i,coverage)
            values.append(coverage)
    metric='covered gap pixels' if j<2 else 'changed fraction'
    print(name,metric,'min/mean/max',min(values),np.mean(values),max(values))

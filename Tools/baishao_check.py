"""Validate both canopy levels, undergrowth and unchanged beds at the south juniper."""
from pathlib import Path
import re
import argparse

import numpy as np
from PIL import Image
import check_playtest as qa

parser=argparse.ArgumentParser()
parser.add_argument('--rongtai',action='store_true')
ground=parser.parse_args().rongtai
series='Rongtai' if ground else 'Baishao'
base=Path(__file__).resolve().parents[1]/'Saved'/series
eyes=[(-16313.217,-4558.284,3863.609),(-15800,-5310,3790),(-15435,-5020,3847),
      (-14820,-5165,3730),(-14380,3980,3770)]
if ground:
    eyes[2:4]=[(-15303,-4910,3662),(-14976,-4962,3644)]
beds={}
for side in ('before','after'):
    log=(base/(side+'.log')).read_text(errors='replace')
    assert f'JC_{series.upper()}_END frames=360 control=1' in log and 'LogExit: Exiting.' in log
    assert not re.search(r'JC_FAIL|: Error:|Fatal error:|Failed to compile Material',log)
    assert 'JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=14600 ao=68' in log
    assert 'JC_LIANGQUAN cups=SM_Liangquan water=M_LiangquanWater' in log
    qa.inspect_range(side,log)
    qa.inspect_walls(side,log)
    qa.inspect_springs(side,log,edition='Qiuying')
    qa.inspect_quanyi(side,log)
    qa.inspect_chengyan(side,log)
    new=side=='after'
    pine=ground or new
    moss=ground and new
    qa.inspect_garden(side,log,('walk',),yeju=True,baishao=pine,rongtai=moss)
    qa.inspect_grass(side,log,puying=True,yeju=True,rongtai=moss)
    moving,loam=(600393,27828) if moss else (590913,25668)
    assert f'JC_QINGLU_CHECK moving={moving} moss={loam} invalid=0' in log
    assert 'JC_SHUYING bark=168672 invalid=0' in log
    assert f'JC_LINTING_CROWN evergreen={15120 if pine else 14560} gold=6720 invalid=0' in log
    far=87360 if pine else 85120
    assert re.search(rf'JC_YUANCUI_CHECK beds=10 verts={far*3//2} far={far} near={2*far} .* invalid=0',log)
    mesh=re.findall(r'JC_BED_CHECK walk (\d+) verts=(\d+) indices=(\d+) hash=(\w+) .*collision=0',log)
    beds[side]={int(i):(int(v),int(k),h) for i,v,k,h in mesh}
    assert len(mesh)==40 and set(beds[side])==set(range(40))
    assert beds[side][26][:2]==((32760,87360) if pine else (27720,73920))
    assert beds[side][24][:2]==((90678,283236) if moss else (78138,245406))
    shots=re.findall(rf'JC_{series.upper()}_VIEW shot=(\d) eye=X=([-\d.]+) Y=([-\d.]+) Z=([-\d.]+) gauges=1',log)
    assert len(shots)==len(eyes)
    for i,(shot,x,y,z) in enumerate(shots):
        assert int(shot)==i and all(abs(float(a)-b)<.01 for a,b in zip((x,y,z),eyes[i]))
    qa.PROOF=base/side
    stamp=(qa.PROOF/'started').stat().st_mtime_ns
    assert len({qa.inspect_frame(f'{series}_{i:04d}',stamp,(1280,800)) for i in range(360)})==360
    qa.inspect_frame('North',stamp,(1280,800))


def read(side,name):
    with Image.open(base/side/(name+'.png')) as im:
        return np.asarray(im.convert('RGB'),dtype=np.int16)


north=abs(read('before','North')-read('after','North'))
assert (north.max(axis=2)>=10).mean()<.001
changed=[i for i in range(40) if beds['before'][i]!=beds['after'][i]]
assert changed==([24] if ground else [26]),changed
print('changed walk batches',changed)
for j,name in enumerate(('walk','pool','orbit','moss' if ground else 'branches')):
    values=[]
    prev=None
    for i in range(90*j,90*j+90):
        a,b=[read(side,f'{series}_{i:04d}') for side in ('before','after')]
        delta=abs(a-b).max(axis=2)
        if j==0:
            assert (delta[:445,:970]>=10).mean()<.001
            assert (delta[450:600,1060:1155]>=10).mean()<.01
            region=np.s_[405:485,1040:] if ground else np.s_[135:400,1020:]
        elif j==1:
            region=np.s_[604:780,393:884] if ground else np.s_[95:525,390:942]
            if ground: assert (delta[:475]>=10).mean()<.002
        else:
            region=np.s_[295:765,110:1170] if ground else np.s_[100:640,225:1055]
        leaf=b[region]
        motion=abs(leaf-prev).mean() if prev is not None else 0.
        prev=leaf
        values.append([(delta[region]>=10).mean(),(delta>=10).mean(),motion])
    stats=np.asarray(values)
    print(name,'region/overall/motion',stats.mean(axis=0),'min coverage',stats[:,0].min())
    minimum=(.012,.045,.06,.08)[j] if ground else .045
    assert stats[:,0].min()>minimum and stats[1:,2].mean()>.04
    if j==0: assert stats[:,1].max()<.07

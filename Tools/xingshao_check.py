"""Compare the listening court ginkgo from the path, below its crown and across the pool."""
from pathlib import Path
import argparse
import re
import numpy as np
from PIL import Image
import check_playtest as qa

parser=argparse.ArgumentParser()
parser.add_argument('--xingying',action='store_true')
pond=parser.parse_args().xingying
series='Xingying' if pond else 'Xingshao'
base=Path(__file__).resolve().parents[1]/'Saved'/series
eyes=[(-16090.682,5617.680,3766.247),(-15759,5510,3841),(-15404,5067,3950),
      (-13550,3860,3780),(-15800,-5310,3790)]
if pond:
    eyes=[(-11150,4130,3733),(-12390,4290,3777),(-12010,3850,3768),
          (-12900,3840,3750),(-14210,-4130,3725)]
beds={}
for side in ('before','after'):
    new=pond or side=='after'
    log=(base/(side+'.log')).read_text(errors='replace')
    assert f'JC_{series.upper()}_END frames=360 control=1' in log and 'LogExit: Exiting.' in log
    assert not re.search(r'JC_FAIL|: Error:|Fatal error:|Failed to compile Material',log)
    assert 'JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=14600 ao=68' in log
    qa.inspect_tingwa(side,log,tongqin=True)
    qa.inspect_xingying(side,log,enabled=pond and side=='after')
    qa.inspect_range(side,log)
    qa.inspect_walls(side,log)
    qa.inspect_springs(side,log,edition='Qiuying')
    qa.inspect_quanyi(side,log)
    qa.inspect_chengyan(side,log)
    qa.inspect_garden(side,log,('walk',),yeju=True,baishao=True,rongtai=True,xingshao=new)
    qa.inspect_grass(side,log,puying=True,yeju=True,rongtai=True)
    assert 'JC_QINGLU_CHECK moving=600393 moss=27828 invalid=0' in log
    assert f'JC_SHUYING bark={170352 if new else 168672} invalid=0' in log
    assert 'JC_LINTING_CROWN evergreen=15120 gold=6720 invalid=0' in log
    assert re.search(r'JC_YUANCUI_CHECK beds=10 verts=131040 far=87360 near=174720 .* invalid=0',log)
    mesh=re.findall(r'JC_BED_CHECK walk (\d+) verts=(\d+) indices=(\d+) hash=(\w+) .*collision=0',log)
    beds[side]={int(i):(int(v),int(k),h) for i,v,k,h in mesh}
    assert len(mesh)==40 and set(beds[side])==set(range(40))
    assert beds[side][29][:2]==((60187,182364) if new else (41147,135324))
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
assert changed==([] if pond else [29,30,31]),changed
print('changed batches',changed)
assert (abs(read('before','South')-read('after','South')).max(axis=2)>=10).mean()<.001
labels=('pond','reflection','pan','close') if pond else ('approach','crown','underneath','across')
for shot,label in enumerate(labels):
    diffs=[]
    for index in (5,29,45,61,83):
        frame=f'{series}_{shot*90+index:04d}'
        old,new=(read(side,frame) for side in ('before','after'))
        changed=abs(old-new).max(axis=2)>=10
        if pond:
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
    print(label,'changed',np.round(diffs,4))
    if pond:
        assert min(diffs)>.005
    else:
        assert min(diffs)>(.10 if shot==2 else .01)
print(series,'passed, 720 frames and 2 south controls')

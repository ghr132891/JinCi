"""Compare north court footsteps at the same camera positions and input timings."""
from pathlib import Path
import argparse
import re
import numpy as np
from PIL import Image
import check_playtest as qa

parser=argparse.ArgumentParser()
parser.add_argument('--tongqin',action='store_true')
aged=parser.parse_args().tongqin
series='Tongqin' if aged else 'Tingwa'
base=Path(__file__).resolve().parents[1]/'Saved'/series
views={}
walks={}
for side in ('before','after'):
    new=side=='after'
    log=(base/(side+'.log')).read_text(errors='replace')
    assert 'JC_TINGWA_END frames=360 control=1' in log and 'LogExit: Exiting.' in log
    assert not re.search(r'JC_FAIL|: Error:|Fatal error:|Failed to compile Material',log)
    assert 'JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=14600 ao=68' in log
    qa.inspect_range(side,log)
    qa.inspect_walls(side,log)
    qa.inspect_springs(side,log,edition='Qiuying')
    qa.inspect_quanyi(side,log)
    qa.inspect_chengyan(side,log)
    qa.inspect_tingwa(side,log,enabled=new or aged,tongqin=new and aged)
    qa.inspect_garden(side,log,('walk',),yeju=True,baishao=True,rongtai=True)
    views[side]=re.findall(r'JC_TINGWA_VIEW shot=(\d) eye=([^\r\n]+)',log)
    assert [int(v[0]) for v in views[side]]==list(range(5))
    walks[side]=re.findall(r'JC_TINGWA_WALK shot=(\d) quiet=(\d) x=([-\d.]+) y=([-\d.]+)',log)
    assert len(walks[side])==2
    for j,(shot,slow,x,y) in enumerate(walks[side]):
        assert int(shot)==j+1 and int(slow)==j and float(x)>-15921 and abs(float(y)-5869)<1
    steps=re.findall(r'JC_TINGWA_STEP cell=(\d+) quiet=(\d) gain=([\d.]+) pitch=([\d.]+)',log)
    expected=[(str(i+5),str(j),gain,f'{.908+.052*i:.3f}')
              for j,gain in enumerate(('0.78','0.16')) for i in range(5)]
    assert steps==(expected if new or aged else []),steps
    qa.PROOF=base/side
    stamp=(qa.PROOF/'started').stat().st_mtime_ns
    assert len({qa.inspect_frame(f'{series}_{i:04d}',stamp,(1280,800)) for i in range(360)})==360
    qa.inspect_frame('North',stamp,(1280,800))

assert views['before']==views['after'] and walks['before']==walks['after']
# Compare only the white text in the objective, independent of scenery and tile hue.
def objective(i):
    with Image.open(base/'after'/f'{series}_{i:04d}.png') as image:
        return np.asarray(image.convert('RGB'))[61:82,920:1160].min(axis=-1)>137


states=[]
for first,last in ((90,180),(111,123),(225,246),(160,269)):
    mask=objective(first)
    assert mask.sum()>250 and (mask!=objective(last)).sum()<120
    assert all((mask!=prior).sum()>250 for prior in states)
    states.append(mask)

for i in (45,115,225,312,None):
    name=f'{series}_{i:04d}.png' if i is not None else 'North.png'
    def read(side):
        with Image.open(base/side/name) as im:
            return np.asarray(im.convert('RGB'),dtype=np.int16)
    old,new=read('before'),read('after')
    delta=abs(new-old).max(axis=2)>=10
    changed=delta.mean()
    print(name, f'{changed:.2%} changed')
    if aged:
        if i in (45,115,225):
            assert delta[:380].mean()<.001  # No changes to the skyline, garden or objective.
            if i==45:
                assert delta[391:452,575:812].mean()>.18
            else:
                assert changed>.02
        else:
            # Test the colour distribution only where the previous bronze was visible.
            copper=(old[:,:,0]-old[:,:,1]>28)&(old[:,:,1]-old[:,:,2]>24)&(old[:,:,0]>112)
            exposed=(new[:,:,0]-new[:,:,1]>18)&(new[:,:,1]-new[:,:,2]>18)
            oxide=new[:,:,1]>new[:,:,0]+5
            assert changed>.15 and copper.sum()>50000
            assert .32<exposed[copper].mean()<.8 and .09<oxide[copper].mean()<.5
    else:
        assert changed>(.10 if i is None else .001)
print(series,'passed, 5+5 key-driven contacts, 720 frames and 2 close-ups')

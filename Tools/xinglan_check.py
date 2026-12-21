"""Check the matched B2 routes in Tools/xinglan_study.sh (30 Hz, Mac Metal)."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image


def study(base,side,material):
    log=(base/(side+'.log')).read_text(errors='replace')
    assert 'JC_XINGLAN_END frames=270' in log and 'LogExit: Exiting.' in log
    assert 'JC_YINQU water='+material+' collision=0' in log
    assert not re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material',log)
    hits=re.findall(r'JC_XINGLAN_STEP frame=(\d+) quiet=(\d) x=([-.\d]+) y=([-.\d]+) z=([-.\d]+)',log)
    expected=[(37,0),(49,0),(61,0)]+[(157+12*i,1) for i in range(5)]
    # The first footfall on the raised stone path consumes a stride silently.
    expected.extend((289+12*i,int(i>=2)) for i in range(5))
    assert [(int(h[0]),int(h[1])) for h in hits]==expected,hits
    for _,_,x,y,z in hits:
        assert abs(float(x)-440)<.1 and abs(float(y))<800 and 0<float(z)<12
    folder=base/side/'Saved/Xinglan'
    assert len(list(folder.glob('Xinglan_*.png')))==270
    return folder,hits


def pixels(folder,i):
    with Image.open(folder/f'Xinglan_{i:04d}.png') as im:
        assert im.size==(1280,800)
        return np.array(im.convert('RGB'),dtype=np.int16)


def compare(base):
    old,baseline=study(base,'before','M_YinquWater')
    new,contacts=study(base,'after','M_XinglanWater')
    assert baseline==contacts,'Movement or sensing changed between material variants'
    changes=[]
    for i in range(270):
        delta=np.abs(pixels(new,i)-pixels(old,i)).max(axis=2)
        # Ignore text and side panels. The first two views have no HUD.
        if i>=180:
            delta=delta[235:685,300:780]
        changes.append(np.count_nonzero(delta>8))
    counts=np.asarray(changes)
    for name,lo,hi in [('walk',14,42),('quiet',108,150),('player',203,217),
                       ('player_quiet',225,245),('settled',78,90),('dry_bank',182,197)]:
        sample=counts[lo:hi]
        print(name,'pixels over 8 RGB levels, median / peak',np.median(sample),sample.max())
    assert np.median(counts[14:42])>np.median(counts[108:150])>25
    assert np.median(counts[203:217])>100 and np.median(counts[225:245])>15
    assert np.median(counts[78:90])<35 and np.median(counts[182:197])<35
    print('PASS 270 paired frames,',len(contacts),'matched contacts, quiet and standard movement')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path,help='Saved/Xinglan/<label>')
    compare(parser.parse_args().base)

"""Check the 30 fps B2 camera pair and the actual puzzle panel."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image


def inspect(base,side):
    log=(base/(side+'.log')).read_text(errors='replace')
    assert 'JC_LIUZHAN_END frames=210 solved=1' in log and 'LogExit: Exiting.' in log
    assert not re.search(r'JC_FAIL|: Error:|Fatal error:|Failed to compile Material|Ensure condition failed',log)
    assert 'JC_LIUZHAN bowls='+('0' if side=='before' else '2') in log
    steps=re.findall(r'JC_LIUZHAN_STEP key=(\d) large=(\d) small=(\d) solved=(\d)',log)
    assert [''.join(step) for step in steps]==['1500','5230','4200','5020','1520','5431']
    frames=sorted((base/side/'Saved/Liuzhan').glob('Pool_*.png'))
    assert len(frames)==210
    data=[]
    for i,path in enumerate(frames):
        assert path.name==f'Pool_{i:03d}.png'
        with Image.open(path) as image:
            assert image.size==(1280,800)
            a=np.asarray(image.convert('RGB'),dtype=np.int16)
        # Inside the two rims, outside the menu. Count blue-green liquid.
        row=[]
        for area in (a[209:425,106:365],a[270:455,953:1136]):
            r,g,b=area.transpose(2,0,1)
            row.append(np.count_nonzero((g>r+23)&(g>50)&(b>36)))
        data.append(row)
    data=np.asarray(data)
    sample=data[[18,53,82,111,141,172,201]]
    print(side,'visible liquid pixels',sample.tolist())
    if side=='before':
        assert (np.ptp(sample,axis=0)<500).all()
    else:
        big,small=sample.T
        assert max(big[0],big[4],small[0],small[1],small[3])<500
        assert big[1]>29000 and 10000<big[2]<22000 and small[2]>13500
        assert 7500<small[4]<small[2]-2000 and big[5]>29000
        # The game camera returns to the player when the final move resolves.
        if side=='after':
            assert big[2]<big[6]<big[1] and small[6]>15000
        # First transfer must show intermediate states in both bowls.
        transfer=data[60:75]
        assert ((transfer[:,0]>20000)&(transfer[:,0]<30000)&(transfer[:,1]>1500)).sum()>=2


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pair',type=Path)
    parser.add_argument('--play',type=Path)
    args=parser.parse_args()
    for view in ('before','after','play'):
        inspect(args.play if view=='play' and args.play else args.pair,view)

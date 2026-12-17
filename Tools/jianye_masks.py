"""Check that both trimmed triangles stay outside the two source leaf masks."""
from pathlib import Path
import re
import tempfile

import numpy as np
from PIL import Image
import baiyin_scales
import linting_fan

root=Path(__file__).resolve().parents[1]
source=(root/'Source/JinCi/GardenLife.cpp').read_text()
cuts={int(k):(float(p),float(g)) for k,p,g in
      re.findall(r'if \(Corner==(\d)\) return Pine \? (\.\d+) : (\.\d+);',source)}
assert set(cuts)=={2,6}
# UV0 goes from 1 at the root to 0 at the tip. At the middle row the
# outer points stay fixed. At the edge the two triangles taper linearly.
with tempfile.TemporaryDirectory() as tmp:
    for i,module in enumerate((baiyin_scales,linting_fan)):
        path=Path(tmp)/(module.__name__+'.png')
        module.bake(path)
        with Image.open(path) as im:
            assert im.size==(1024,1024)
            alpha=im.getchannel('A')
        base=1.-cuts[2][i]
        tip=cuts[6][i]
        assert 0.<base<.5 and 0.<tip<.5
        for power in range(11):
            n=1024>>power
            pixels=np.asarray(alpha.resize((n,n),Image.Resampling.BOX))
            # 0.36 clip with a maximum 0.0648 positive mip correction.
            y,x=np.where(pixels>=73)
            u,v=(x+.5)/n,(y+.5)/n
            assert np.all(u>=tip*(1.-2.*v)) and np.all(1.-u>=base*(2.*v-1.)),(path,n)
        print(module.__name__, '11 source levels, UV area removed %.2f%%'%((base+tip)*25))

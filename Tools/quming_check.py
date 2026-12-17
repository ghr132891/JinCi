"""Verify matched UE views and both strokes around the gauge bevel."""
from pathlib import Path
import argparse
import re
import numpy as np
from PIL import Image
from check_playtest import inspect_quming, inspect_channels, require


def check(base):
    views=['Play','Prompt','Claim','Read','Bank','Ink','Cap','Side']
    cameras=[]
    for side in ('before','after'):
        log=(base/(side+'.log')).read_text()
        require('JC_QUMING_END frames=8' in log and ('-JinCiOldQuming' in log)==(side=='before'),side)
        inspect_quming(side,log,enabled=side=='after')
        inspect_channels(side,log)
        require(re.findall(r'JC_RUBBING id=(\d+) count=(\d+) new=(\d+)',log)==
                [('0','1','1'),('0','1','0')],side+' repeat changed inventory')
        require(re.findall(r'JC_LIUMO_PAPER id=(\d+) ink=(\d+) visible=(\d+)',log)==
                [('0','1','1')],side+' missing or repeated impression')
        states=re.findall(r'JC_QUMING_VIEW shot=Gauge(\w+) pages=(\d+) notice=(-?\d+)',log)
        expected=[(v,str(int(i>=2)),'0' if i in (2,3) else '-1') for i,v in enumerate(views)]
        require(states==expected,side+' wrong page, notice or view order')
        cameras.append(re.findall(r'JC_ART_CAMERA eye=[^\r\n]+',log))
    require(len(cameras[0])==4 and cameras[0]==cameras[1],'camera mismatch')
    for view in views:
        frames=[]
        for side in ('before','after'):
            path=base/side/'Saved/Screenshots/MacEditor'/('Gauge'+view+'.png')
            with Image.open(path) as im:
                require(im.size==(1400,850),str(path))
                frames.append(np.asarray(im.convert('RGB'),dtype=np.int16))
        old,new=frames
        change=(abs(old-new).mean(axis=2)>12).sum()
        require(change>1500,view+' missing visual change')
        print(view,'changed',change)
        if view=='Ink':
            # Projected front, bevel and side. Restrict to the two ink bands
            # away from the pins and compare against adjacent stone in each strip.
            luma=new.mean(axis=2)
            for x in range(360,1060,20):
                col=luma[:,x:x+12].mean(axis=1)
                a=310+col[310:410].argmin()
                b=455+col[455:605].argmin()
                contrast=col[a+40:b-40].mean()-max(col[a-4:a+5].mean(),col[b-4:b+5].mean())
                require(110<b-a<210 and contrast>30,f'broken strokes at {x}, {a}, {b}, {contrast:.1f}')
    print('Gate gauge OK')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('base',type=Path)
    check(parser.parse_args().base)

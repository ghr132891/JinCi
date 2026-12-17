"""Check the Liumo bridge interaction and six matched physical scrolls."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image
from check_playtest import inspect_liumo, require


def frame(base,side,name):
    path=base/side/'Saved/Screenshots/MacEditor'/f'Ink{name}.png'
    with Image.open(path) as im:
        require(im.size==(1400,850),str(path))
        return np.asarray(im.convert('RGB'),dtype=np.int16)


def check(base):
    for side in ('before','after'):
        new=side=='after'
        log=(base/(side+'.log')).read_text()
        require('JC_LIUMO_END frames=10' in log and ('-JinCiOldLiumo' in log)!=new,side)
        require(re.findall(r'JC_RUBBING id=(\d+) count=(\d+) new=(\d+)',log)==
                [('3','1','1'),('3','1','0')],side+' repeat awarded a page')
        actual=re.findall(r'JC_LIUMO_VIEW shot=Ink(\w+) pages=(\d+) notice=(-?\d+)',log)
        notice='3' if new else '-1'
        expected=[('Blank','0','-1'),('Claim','8',notice),('Read','8',notice),('Clear','0','-1')]
        require(actual==expected+[(f'Desk{i}','63','-1') for i in range(6)],side+' wrong state')
        if new:
            inspect_liumo(side,log)
            changes=re.findall(r'JC_LIUMO_PAPER id=(\d+) ink=(\d+) visible=(\d+)',log)
            require(changes==[('3','1','1'),('3','0','1')]+
                    [(str(i),'1',str(int(i<2))) for i in range(6)],'paper state differs from journal')
    for shot in ('Blank','Claim','Read','Clear'):
        old,now=[frame(base,side,shot) for side in ('before','after')]
        # The right half of the paper is visible beside the third-person character.
        delta=(old-now)[507:526,601:628].mean()
        badge=now[154:224,446:550]
        gold=((badge[:,:,0]>170)&(badge[:,:,0]-badge[:,:,2]>45)).sum()
        if shot in ('Blank','Clear'):
            require(abs(delta)<3 and gold<30,shot+' retained ink')
        else:
            require(5<delta<40 and gold>450,shot+' blank, placeholder, or missing card')
        print(shot,round(float(delta),2),int(gold))

    # Use the six source silhouettes as competing templates. The original
    # camera is perpendicular enough to the desk to match at coarse scale.
    with Image.open('Saved/Liumo/T_Liumo.png') as im:
        alpha=np.asarray(im.getchannel('A'))
    tiles=[alpha[i//4*512:i//4*512+512,i%4*512:i%4*512+512] for i in range(6)]
    def blocks(data):
        y,x=np.where(data)
        require(x.size>10000,'empty impression')
        regions=np.array_split(data[y.min():y.max()+1,x.min():x.max()+1],16)
        return np.array([a.mean() for region in regions for a in np.array_split(region,20,axis=1)])
    source=[blocks(tile>96) for tile in tiles]
    for i in range(6):
        old,now=[frame(base,side,f'Desk{i}') for side in ('before','after')]
        diff=(old-now).mean(axis=2)
        require((abs(diff[130:690,:270])>24).mean()<.005,'ink on roller')
        mark=blocks(diff[220:642,356:1040]>24)
        scores=[np.corrcoef(mark,template)[0,1] for template in source]
        print(i,[round(float(s),2) for s in scores])
        require(np.argmax(scores)==i and scores[i]>.5,f'wrong ink design at desk {i}')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('label')
    args=parser.parse_args()
    require(re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}',args.label),'Invalid label')
    check(Path('Saved/Liumo')/args.label)

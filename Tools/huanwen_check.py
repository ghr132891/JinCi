"""Validate the offering-hall inlay and compare entry readiness on three paths."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import require, inspect_tingjing

FRAMES=tuple(90*site+i for site in range(3) for i in (8,20,32,40,56,80))
ROW=re.compile(r'JC_XIANFANG_EDGE i=(\d+) x=([-.\d]+) y=([-.\d]+) z=([-.\d]+) '
               r'walk=(\d) ready=(\d) goal=\[(.*?)\]')


def route(text,active,views):
    require('LoadMap(/Game/Maps/L_JinCi_Detail)' in text and '-UserDir=' in text and
            '-JinCiHuanwenStudy' in text and '-JinCiXianfangEdge' in text and
            ('-nullrhi' in text.lower())!=views and ('-JinCiOldHuanwen' in text)!=active and
            'JC_XIANFANG_END frames=270 entered=1 clue=0' in text and 'LogExit: Exiting.' in text and
            not re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|JC_SAVE |JC_LOAD ',text),
            'incorrect map, branch, transfer or exit')
    inspect_tingjing('gate',text,active=True)
    expected='JC_HUANWEN radius=265.0 stone=1152 brass=1536 materials=M_WenjinStone,M_WenjinBrass collision=0'
    require(text.count('JC_HUANWEN ')==text.count(expected)==int(active),'inlay geometry or materials')
    shots=re.findall(r'Tracing Screenshot "Edge_(\d+)" taken with size: 1400 x 850',text)
    require(tuple(map(int,shots))==(FRAMES if views else ()),'capture sequence')
    rows=ROW.findall(text)
    require(len(rows)==270,'missing steps')
    pose=np.array([row[:-1] for row in rows],float)
    i,x,y,z,walk,ready=pose.T
    inside=(i<251)&((x+7000.)**2+y*y+(z-3690.)**2<265.**2)
    first=np.flatnonzero(np.diff(ready,prepend=0)>0)
    prompt=np.array(['按 E 入献殿' in row[-1] for row in rows])
    early=int(np.sum(prompt&~inside))
    print('new' if active else 'old','ready',first.tolist(),'premature E',early,'landing',pose[-1,1:4].tolist())
    require(np.isfinite(pose).all() and np.array_equal(i,np.arange(270)) and
            np.array_equal(walk,i<251) and np.array_equal(inside,ready) and
            first.tolist()==[49,139,199] and np.allclose(y[::90],[-395,395,0],atol=.05,rtol=0) and
            np.allclose(x[::90],[-7840,-7840,-6670],atol=.05,rtol=0) and
            np.all(abs(x[251:]+4200.)<.1) and np.all(abs(y[251:])<.1) and 500<z[-1]<506,
            'unexpected entry radius, positions or landing')
    if active:
        require(np.array_equal(inside,prompt) and all('朱门前' in rows[j][-1] for j in (8,20,98,110)),
                'incorrect prompt')
    else:
        require(early>0,'control no longer reproduces edge case')
    return pose


def main(folder,views):
    a,b=[route((folder/(name+'.log')).read_text(errors='replace'),name=='after',views)
         for name in ('before','after')]
    require(np.allclose(a,b,atol=.05,rtol=0),'different path')
    if views:
        for step in FRAMES:
            def frame(name):
                with Image.open(folder/name/'Saved/Guihuan'/f'Edge_{step:03d}.png') as im:
                    rgb=np.asarray(im.convert('RGB'),dtype=np.int16)
                    require(rgb.shape==(850,1400,3) and rgb.std()>8,'broken capture')
                    return rgb
            delta=abs(frame('after')-frame('before')).mean(axis=2)
            body=int((delta[160:715]>12).sum())
            print(step,'scene',body,'goal',int((delta[48:106,990:]>12).sum()))
            if step in (32,40,122,130):
                require(body>500,'missing stone and brass')
    print('PASS','views' if views else 'keys')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('mode',choices=['keys','views'])
    args=parser.parse_args()
    main(args.folder,args.mode=='views')

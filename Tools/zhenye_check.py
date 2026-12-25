"""Check paired south gallery runs and a quarter-turn mouse and keyboard retry."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image

import guosun_check as roof
import xizhen_check as fine
from check_playtest import require

SHOTS=(*fine.SHOTS,(39,50,60,211,261,311))


def paths(base,name):
    runs=fine.paths(base,name)
    text=(base/f'{name}.log').read_text(errors='replace')
    require('-JinCiZhenyeStudy' in text,'missing side approach')
    rows=[r for r in roof.RUN.findall(text) if r[1]=='4']
    require([int(r[2]) for r in rows]==list(range(30,360)),'quarter turn steps')
    def goal(i):
        return rows[i-30][-2]
    old='-JinCiOldZhenye' in text
    for i,direction in ((39,'左'),(50,'右')):
        cue='对准南机关' if old else f'鼠标向{direction}转  ·  再按住 W 助跑'
        require(cue in goal(i),'mouse correction')
    for i,cue in ((60,'按住 A 助跑'),(185,'按 D 退回'),(211,'按 D 退回'),(231,'按住 A 助跑'),
                  (261,'现在按空格'),(278,'越过断口'),(311,'按 A')):
        require(cue in goal(i),f'strafe goal {i}')
    route=np.array([[r[2],*(v for xyz in r[3:6] for v in xyz.split(',')),*r[6:11]]
                    for r in rows],float)
    # A side-on view changes the camera and at most 0.5 cm of lateral drift
    # from quantized mouse input. The landing tick must stay unchanged.
    require(np.isfinite(route).all() and
            np.allclose(route[30:,[1,3,7,9]],runs[-1][:,[1,3,7,9]],atol=.06,rtol=0) and
            np.array_equal(route[30:,10:],runs[-1][:,10:]) and
            np.max(abs(route[:,2]+3500))<.5 and abs(route[30,5]+3882.5)<1,
            'side approach changed jump or landing')
    print(name,goal(39),goal(50),goal(211),goal(231),'land',*route[265,:4])
    return [*runs,route]


def compare(base):
    a,b=(paths(base,name) for name in ('before','after'))
    require(all(np.allclose(x,y,atol=.06,rtol=0) for x,y in zip(a,b)),'route or camera drift')
    dirs=[base/side/'Saved/Guosun' for side in ('before','after')]
    names=[f'Xizhen_{i}_{n:03}.png' for i,steps in enumerate(SHOTS) for n in steps]
    for folder in dirs:
        require(set(names)=={p.name for p in folder.glob('*.png')},'capture inventory')
    for name in names:
        pair=[]
        for directory in dirs:
            with Image.open(directory/name) as im:
                require(im.size==(1280,800) and np.asarray(im.convert('L')).std()>8,name)
                pair.append(np.asarray(im.convert('RGB'),np.int16))
        mask=abs(pair[0]-pair[1]).max(axis=2)>10
        scene=int(mask[127:725].sum())
        left=int(mask[127:600,:460].sum())
        hud=int(mask[54:93,910:1244].sum())
        print(name,scene,left,hud)
        if name.startswith('Xizhen_1_'):
            require(scene>3000,'missing branch response')
        if name=='Xizhen_0_148.png':
            require(left>300,'missing crown in playable view')
            require(mask[333:525,490:735].sum()<300,'changed takeoff lane')
        if name in ('Xizhen_4_039.png','Xizhen_4_050.png'):
            require(hud>300,'missing mouse cue')
        if name in ('Xizhen_0_340.png','Xizhen_3_231.png'):
            require(hud<60,'switch or jump cue changed')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('views','timing','keys'))
    args=parser.parse_args()
    if args.mode=='views':
        compare(args.base)
    elif args.mode=='keys':
        for name in ('keys','drift'):
            paths(args.base,name)
    else:
        for name in ('Base01','New02','New03','Base04'):
            require('-JinCiZhenyeStudy' in (args.base/(name+'.log')).read_text(errors='replace'),
                    'wrong material comparison')
        roof.timings(args.base,langbai=True)
    print('PASS',args.mode)

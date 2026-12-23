"""Validate the exposed pond route through the timber supports and back to the bridge."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import require
from guilian_check import read, timing
from jiechu_check import startup

FRAMES = (0, 12, 20, 27, 32, 36, 40, 43, 47, 52, 57, 63, 68, 75, 82, 90, 95, 99, 104, 109, 113, 118, 125, 139, 160, 183, 218, 240, 279, 330, 380, 410)


def scene(base, name):
    log = read(base, name, True)
    new = name not in ('before','Base01','Base04')
    stone, sedge, wood = (14052,10008,8604) if new else (10812,4608,6276)
    require(('-JinCiOldChutai' in log) != new and
            log.count('JC_CHUTAI posts=6 pads=60 blades=270') == int(new) and
            f'JC_JIECHU stone={stone} sedge={sedge} ready=1' in log and
            f'JC_ZHEJIE wood={wood} fittings=17120 boxes=25 invalid=0' in log and
            'JC_ZEMAI bed=M_JieyiBed top=-700.0 walkable=1 bound=1' in log,
            f'{name} geometry, normals or collision')
    return log


def path(base, name):
    log = scene(base,name)
    require('-JinCiChutaiStudy' in log and 'JC_JIECHU_END frames=420 high=0 dry=1' in log and
            'JC_SAVE ' not in log and 'JC_LOAD ' not in log, 'route or save')
    rows = re.findall(r'JC_JIECHU_RUN i=(\d+) x=([-.\d]+) y=([-.\d]+) z=([-.\d]+) floor=(\d) marks=(\d) goal=\[(.*?)\]', log)
    require(len(rows)==420,'missing frames')
    data = np.asarray([r[:-1] for r in rows],float)
    i,x,y,z,ground,marks = data.T
    require(np.isfinite(data).all() and np.array_equal(i,np.arange(420)) and ground.all()
            and np.allclose(z[:160],-607.85,atol=1.) and marks[90] and not marks[-1], 'lost footing')
    require('上白阶' in rows[242][-1] and '走到桥中线' in rows[330][-1] and
            '过桥入殿' in rows[-1][-1] and abs(x[-1]-1450)<60 and abs(y[-1])<85 and abs(z[-1]-92)<1,
            f'{name} missed bridge {rows[-1]}')
    goal = rows[40][-1]
    if '-JinCiJiechuBlock' in log:
        east = name=='right'
        require(np.allclose(y[24:44],505,atol=1) and np.allclose(x[:44],1098 if east else 902,atol=1),
                'post collision')
        expected = dict(block='绕开柱础  ·  按 A',before='沿木阶下方  ·  对准柱间空隙',
                        left='斜退绕开柱础  ·  按 S+A',right='斜退绕开柱础  ·  按 S+D')
        require(goal==expected[name],f'{name} {goal}')
        require(np.max(abs(x[65:160]-1000))<25 and '穿过阶下双柱' in rows[70][-1]
                and y[164]>1840,'failed recovery')
    elif name=='side':
        require(np.allclose(x[:160],730,atol=1) and '沿木阶外侧' in goal,'outside')
    else:
        require(np.allclose(x[:160],1000,atol=1) and '穿过柱间' in rows[0][-1] and
                '穿过阶下双柱' in goal and '白阶入口' in rows[150][-1],'central')
    print(name,goal,'lane',x[70],y[70],'bridge',x[-1],y[-1],z[-1])
    return data


def views(base):
    a,b = (path(base,n) for n in ('before','after'))
    require(np.allclose(a,b,rtol=0,atol=.1),'route drift')
    for i in FRAMES:
        pair = []
        for name in ('before','after'):
            with Image.open(base/name/'Saved/Guilian'/f'Guilian_{i:04d}.png') as im:
                require(im.size==(1280,800) and np.asarray(im.convert('L')).std()>8,'invalid frame')
                pair.append(np.asarray(im.convert('RGB'),dtype=np.int16))
        delta = np.abs(pair[1]-pair[0]).max(axis=2)>7
        feet = sum(delta[475:685,x:x+178].sum() for x in (287,575))
        print(i,'scene',delta[140:720].sum(),'seats',feet)
        if i in (40,104):
            require(feet>1000 and delta[145:455,300:735].sum()>3500,'missing post or base detail')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('views','keys','timing'))
    args=parser.parse_args()
    if args.mode=='views':
        views(args.base)
    elif args.mode=='keys':
        routes={n:path(args.base,n) for n in ('keys','side','block','before','left','right')}
        require(np.allclose(routes['before'],routes['left'],atol=.1,rtol=0),'replay drift')
    else:
        for name in ('Base01','New02','New03','Base04'):
            startup(args.base,name,scene(args.base,name))
        timing(args.base,keep_lotus=True,point='seats')
    print('PASS',args.mode)

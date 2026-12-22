"""Gallery shadow range and south feather traces. One route, plus the Shift branch."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from guilian_check import read, timing
from check_playtest import require


def inspect(base,name):
    log=read(base,name,True)
    new=name not in ('before','Base01','Base04')
    trials=1 if name.startswith(('New','Base')) else 2
    require(('-JinCiOldLiangyin' in log)!=new,'edition mismatch')
    for marker in ('JC_RAFTERS ready=1','JC_LINGXI slots=6 wings=2',
                   'JC_CHUISHOU pairs=3 triangles=15552 invalid=0 collision=0'):
        require(log.count(marker)==trials,marker)
    expected=[('2','5300','0') if new else ('4','17100','0')]*trials
    if name=='dodge':
        expected.extend([('1','4850','1'),('2','5300','0')])
    require(re.findall(r'JC_LIANGYIN cascades=(\d+) range=(\d+) fast=(\d)',log)==expected,
            'incorrect shadow profile')
    require('JC_LOFT_FALL' not in log and 'JC_SAVE ' not in log,'fall or save')
    return log


def route(base,name):
    log=inspect(base,name)
    dodge=name=='dodge'
    new=name!='before'
    length=555 if dodge else 480
    require(f'JC_CHUISHOU_END frames={length} gallery=1' in log,'return')
    require(re.findall(r'JC_KNOT id=(\d+) mask=(\d+)',log)==[('2','4')],'release count')
    require(log.count('JC_LIGHT region=court sun=9.05 yaw=34.0 csm=13800 ao=68')==1,'outdoor reset')
    rows=re.findall(r'JC_CHUISHOU_RUN i=(\d+) x=([.\d]+) y=([.\d]+) z=([.\d]+) '
                    r'floor=(\d) gallery=(\d) mask=(\d) hold=([.\d]+) active=(-?\d+) rain=([.\d]+) '
                    r'life=(\d+) goal=\[(.*?)\] prompt=\[(.*?)\]',log)
    wind=re.findall(r'JC_LIANGYIN_RUN i=(\d+) threat=([.\d]+) warning=([.\d]+) dodge=(\d) breath=([.\d]+)',log)
    data=np.array([r[:-2] for r in rows],float)
    cues=np.array(wind,float)
    for a in (data,cues):
        require(len(a)==length and np.isfinite(a).all() and np.array_equal(a[:,0],np.arange(length)),'cadence')
    step,x,y,z,floor,loft,mask,hold,active,rain,hp=data.T
    _,risk,warn,sliding,breath=cues.T
    require(np.all(floor[:440]) and np.all(floor[470:]) and np.allclose(z[:440],4692.15,atol=1) and
            np.array_equal(loft,(step<440)|(step>=462)),'floor or return')
    require(np.allclose([x[161],y[161],x[435],y[435]],[2753.45,3076.55,1800.,3950.],atol=2.),'route')
    release=227 if dodge else 226
    require(np.array_equal(mask,4*((step>=release)&(step<440))) and .25<hold[170]<.3 and hold[178]==0 and
            hold[195]==0 and abs(hold[release-1]-.767)<.001,'interruption, hold or restart')
    require(np.allclose(warn[150:195],np.arange(45,0,-1)/30.,atol=.0001) and risk[195]==0 and
            np.allclose(risk[150:191],warn[150:191]) and np.all(risk<=warn),'tracking')
    stripes=re.findall(r'JC_LIANGYIN_STRIPE id=(\d) age=([.\d]+) span=([.\d]+) width=([.\d]+) '
                       r'xy=([.\d]+) yaw=([.\d]+) collision=(\d)',log)
    if new:
        trace=np.array(stripes,float)
        require(len(stripes)==np.count_nonzero(warn) and np.all(trace[:,0]==1) and
                np.allclose(trace[:,2:],[420,140,0,0,0]) and np.allclose(trace[:,1],warn[warn>0]),
                'visual size, tracking or lifetime')
        for i,text in ((161,'预备 Shift'),(186,'风痕锁定'),(190,'立即闪避'),(213,'站定长按 E'),(435,'撤回平台')):
            require(text in rows[i][-1],f'prompt {i}')
        require('避开风痕' in rows[161][-2],'knot conflict')
    else:
        require(not stripes and '站定长按 E' in rows[161][-1],'legacy wind')
    if dodge:
        require(np.all(hp==100) and sliding[195] and breath[195]==75 and breath[190]==100,'dodge')
        require('JC_LIANGYIN_MENU i=510 paused=1 row=4 fast=1' in log and
                'JC_LIANGYIN_MENU i=530 paused=1 row=4 fast=0' in log and
                'JC_LIANGYIN_MENU i=550 paused=0 row=0 fast=0' in log,'quality switch')
    else:
        require(np.array_equal(hp,np.where(step<195,100,85)) and not sliding.any() and
                np.all(risk[364:372]==0) and np.all(warn[364:372]>0),'damage or stale wind')
    print(name,'PASS wind, hp',int(hp[-1]),'release',release,'retreat and re-entry')
    return np.column_stack((data,cues[:,1:]))


def views(base):
    old,new=[route(base,n) for n in ('before','after')]
    require(np.allclose(old,new,rtol=0.,atol=.01),'movement, attack or journal changed')
    folders=[base/n/'Saved/Guilian' for n in ('before','after')]
    for folder in folders:
        require(sorted(p.name for p in folder.glob('Guilian_*.png'))==
                [f'Guilian_{i:04d}.png' for i in range(480)],'incomplete capture')

    def frame(folder,i):
        with Image.open(folder/f'Guilian_{i:04d}.png') as image:
            require(image.size==(1280,800),'resolution')
            return np.asarray(image.convert('RGB'),np.int16)

    def hot(image):
        r,g,b=image[462:593,250:820].transpose(2,0,1)
        return ((r-g>42)&(r>142)&(r-b>68)).sum()

    for i in (7,18,60,87,115,145,162,179,187,192,194,198,223,293,398,425,449,476):
        a,b=[frame(folder,i) for folder in folders]
        scene=abs(a-b)[150:585].max(axis=2)
        print(i,'mean max delta',round(float(scene.mean()),3),'warm',hot(a),hot(b))
        if 150<=i<195:
            require(hot(b)>hot(a)+(7800 if i>=187 else 2600),'missing warning or lock')
        else:
            require(scene.mean()<1.5,'excessive change outside strike')
        if i==198:
            require(hot(b)<500,'lingering wind')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=['views','keys','dodge','timing','silk'])
    args=parser.parse_args()
    if args.mode in ('keys','dodge'):
        route(args.base,args.mode)
    elif args.mode=='views':
        views(args.base)
    else:
        for name in ('Base01','New02','New03','Base04'):
            inspect(args.base,name)
        timing(args.base,keep_lotus=True,point='silk' if args.mode=='silk' else 'wing')

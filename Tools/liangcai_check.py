"""Validate the upper pavilion trim and the stealth route at the north bell."""
from pathlib import Path
import argparse
import re

from PIL import Image
import numpy as np

from check_playtest import require
from zhusheng_check import RUN, route, timings


def check(base,name,timed=False,*,tingzhen=True,keep_beams=False):
    paths,text=route(base,name,timed,tingzhen=tingzhen,keep_columns=True)
    new=keep_beams or name in ('keys','after') or name.startswith('New')
    require('-JinCiLiangcaiStudy' in text and ('-JinCiOldLiangcai' in text)!=new,'pavilion switch')
    meshes=re.findall(r'JC_LIANGCAI side=(-?\d+) tris=(\d+) bottom=([\d.]+) top=([\d.]+) '
                      r'invalid=(\d+) collision=(\d+) shadow=(\d+)',text)
    require(len(meshes)==2*new and sorted(int(m[0]) for m in meshes)==[-1,1]*new,'two pavilions')
    for side,tris,low,high,bad,collision,shadow in meshes:
        require(0<int(tris)<=18000 and 1400<float(low)<1500 and abs(float(high)-(1606+91/2))<.1 and
                bad==collision==shadow=='0','invalid beam, navigation, clearance or shadow')
    if timed:
        return paths,text
    events=RUN.findall(text)
    prompts={(int(row[1]),int(row[2])):row[-2] for row in events}
    notices=re.findall(r'JC_LIANGCAI_CUE shot=(\d) step=(\d+) quiet=(\d) text=([^\r\n]*)',text)
    require(len(notices)==410,'missing approach steps')
    tips={(int(s),int(i)):v for s,i,q,v in notices}
    for shot,i,quiet,tip in notices:
        key=int(shot),int(i)
        if not new or quiet=='0':
            require(not tip,'hint outside stealth mode')
        if new:
            require(('已到阵卫背后' in tip)==('解开阵卫' in prompts[key]),'early or missing E cue')
    if new:
        require('按 A 或 D' in tips[1,60] and '按 A 或 D' in tips[3,60],'two open seals')
        require('按 A' in tips[1,70] and '按 D' in tips[3,70],'approach either side')
        require('按 D' in tips[1,96] and '按 A' in tips[3,96],'remaining side')
        require(not tips[1,157] and not tips[3,154],'stale notice after winch or restart')
    return paths,text


def views(base):
    old,new=[check(base,name)[0] for name in ('before','after')]
    for a,b in zip(old,new):
        require(np.allclose(a[:,1:],b[:,1:],atol=.05,rtol=0),'changed route, rings or combat')
    for name in ('before','after'):
        files=(base/name/'Saved/Zhusheng').glob('Zhusheng_*.png')
        require(sorted(f.name for f in files)==[f'Zhusheng_{n:04d}.png' for n in range(525)],'frame sequence')
    def frame(name,n):
        with Image.open(base/name/'Saved/Zhusheng'/f'Zhusheng_{n:04d}.png') as im:
            require(im.size==(1280,800),'size')
            return np.array(im.convert('RGB'),np.int16)
    def diff(i):
        return np.abs(frame('before',i)-frame('after',i)).max(axis=2)>14
    for i in [12,20,31,45,92,155,165,192,200,292,352,435]:
        a=diff(i)
        print(i,'upper, middle, lower',int(a[:310].sum()),int(a[310:675].sum()),int(a[675:].sum()))
    require(diff(20)[:270,300:900].sum()>3000,'missing painted ties')
    require(diff(92)[310:675].sum()<2000,'changed combat visibility')
    for i in (155,165,192,352):
        require(diff(i)[675:724,315:965].sum()>800,'no visible stealth prompt')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path)
    p.add_argument('mode',choices=('views','keys','timing'))
    args=p.parse_args()
    if args.mode=='timing':
        timings(args.base,tingzhen=True,sample_route=check)
    elif args.mode=='keys':
        check(args.base,'keys')
    else:
        views(args.base)
    print('PASS',args.mode)

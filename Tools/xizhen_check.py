"""Verify the western crown, a second take-off and the original switch and recovery routes."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image

import guosun_check as roof
import shupu_check as sedge
from check_playtest import require


SHOTS=((72,108,148,178,200,215,238,340,360),(32,76,120,148),(178,188,220),(155,181,201,231,248,281))


def landing(base):
    # Keep the water materials, planting and guide fixed. Only the western
    # crown and the retry prompt differ from the last landing replay.
    moves=[]
    def check(log,old):
        sedge.edition(log,False)
        roof.inspect_west('return',log,cezhi=True)
        mesh='Langbai' if old else 'Xizhen'
        require(('-JinCiOldXizhen' in log)==old and
                log.count(f'JC_LANGBAI mesh=SM_{mesh}_0_0 ')==1,'return crown variant')
        moves.append(sedge.run(log,False))
    names=sedge.bank.compare(base,check=check,old_guide=False)
    require(np.allclose(*moves,atol=.06,rtol=0),'return to the lift')
    names+=[f'Shupu_{i:03}' for i in (107,118,154,183,211,258,344)]
    for name,mask in sedge.bank.stone.ground.post.water.named_pairs(base,names):
        count=int(mask[127:725,:460].sum())
        print(name,int(mask.sum()),count)
        if name in ('Shupu_344','Shouyan_177','Jiye_205'):
            require(count>2000,'missing west crown from the landing '+name)
            require(mask[310:550,453:722].sum()<300,'changed run-up or landing '+name)
        if name.startswith('Biwen_'):
            require(mask[55:90,915:1242].sum()<40,'shore cue drift '+name)


def paths(base,name):
    runs,text=roof.route(base,name,langbai=True)
    require('-JinCiXizhenStudy' in text and '-JinCiOldMingliang' not in text,'wrong garden edition')
    old='-JinCiOldXizhen' in text
    rows=roof.RUN.findall(text)
    brink,=[r for r in rows if r[1:3]==('2','178')]
    require(brink[6]=='1' and ('按 S 退回' in brink[-2])!=old,'rim still grounded')
    retry=[r for r in rows if r[1]=='3']
    require([int(r[2]) for r in retry]==list(range(30,330)),'second run coverage')
    route=np.array([[*r[2:3],*(v for xyz in r[3:6] for v in xyz.split(',')),*r[6:11]]
                    for r in retry],float)
    t,x,y,z,_,_,_,vx,_,vz,floor,gust,slow,phase,trim=route.T
    def goal(i):
        return retry[i-30][-2]
    require(np.isfinite(route).all() and not phase.any() and not gust.any() and trim.all() and
            np.ptp(y)<.1 and slow[120] and not slow[136] and x[130]>-2400 and vx[130]==0.
            and x[171]<-2595. and vx[171]==0.,'quiet approach and back-up')
    require('按 S 退回' in goal(155) and ('按 S 退回' in goal(181))!=old and
            '按住 W 助跑' in goal(201) and '现在按空格' in goal(231) and
            '越过断口' in goal(248) and '南机关' in goal(281),'retry guidance')
    require(np.array_equal(t[floor==0],np.arange(235,265)) and vx[203]>=565. and
            -2460.<x[203]<-2210. and z.max()>1110. and x[235]>-1915. and
            abs(z[235]-992.15)<.1,'missed second take-off')
    print(name,brink[-2],goal(181),x[130],x[171],x[203],x[235],z[235])
    return [r[:,1:] for r in runs]+[route]


def compare(base):
    a,b=(paths(base,name) for name in ('before','after'))
    require(all(np.allclose(x,y,atol=.06,rtol=0) for x,y in zip(a,b)),'input or camera drift')
    folders=[base/side/'Saved/Guosun' for side in ('before','after')]
    names=[f'Xizhen_{i}_{n:03}' for i,steps in enumerate(SHOTS) for n in steps]
    for folder in folders:
        require(set(names)=={f.stem for f in folder.glob('*.png')},'incomplete capture')
    for name in names:
        pair=[]
        for folder in folders:
            with Image.open(folder/(name+'.png')) as im:
                require(im.size==(1280,800) and np.asarray(im.convert('L')).std()>8,name)
                pair.append(np.asarray(im.convert('RGB'),np.int16))
        mask=abs(pair[0]-pair[1]).max(axis=2)>12
        scene=int(mask[127:725].sum())
        left=int(mask[127:600,:460].sum())
        hud=int(mask[54:93,910:1244].sum())
        print(name,scene,left,hud)
        if name in ('Xizhen_0_108','Xizhen_0_148'):
            require(left>500,'missing near silhouette')
        if name in ('Xizhen_2_178','Xizhen_3_181'):
            require(hud>300,'missing takeoff cue')
        if name=='Xizhen_0_340':
            require(hud<60,'switch cue changed')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('views','timing','keys','landing'))
    args=parser.parse_args()
    if args.mode=='landing':
        landing(args.base)
    elif args.mode=='views':
        compare(args.base)
    elif args.mode=='keys':
        for name in ('keys','drift'):
            paths(args.base,name)
    else:
        for name in ('Base01','New02','New03','Base04'):
            require('-JinCiXizhenStudy' in (args.base/(name+'.log')).read_text(errors='replace'),
                    'missing timing study')
        roof.timings(args.base,langbai=True)
    print('PASS',args.mode)

"""Upper bell: collect once, inspect again, compare delayed motion and enter the loft."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import require
from guilian_check import read, archive, timing


def inspect(base,name):
    log=read(base,name,True)
    active=name not in ('before','Base01','Base04')
    require(('-JinCiOldYuling' in log)!=active and 'JC_LINGLAN_GROVE visible=SM_Linglan' in log,
            'incorrect deck edition')
    mesh='JC_YULING frame=12944 bell=8080 water=192 invalid=0 collision=0'
    require(log.count('JC_YULING frame=')==log.count(mesh)==int(active),'stand, bowl or bell')
    return log


def run(base,name):
    log=inspect(base,name)
    require('JC_LINGLAN_END frames=570 gallery=1' in log and 'JC_SAVE ' not in log,'journal or arrival')
    require(log.count('JC_FENGSUI_USE upper=1 seconds=2.65 signs=2')==1 and
            log.count('JC_RAFTERS ready=1')==1,'vent or gallery activated more than once')
    events=re.findall(r'JC_LINGLAN_RUN i=(\d+) x=([-.\d]+) y=([-.\d]+) z=([-.\d]+) '
                      r'floor=(\d) gust=(\d) gallery=(\d) goal=\[(.*?)\] prompt=\[(.*?)\]',log)
    bells=re.findall(r'JC_YULING_RUN i=(\d+) pages=(\d+) known=(\d) shown=(\d) '
                     r'pitch=([-.\d]+) image=([-.\d]+) wave=([-.\d]+)',log)
    require(len(events)==len(bells)==570,'missing samples')
    data=np.asarray([r[:-2] for r in events],float)
    samples=np.asarray(bells,float)
    for rows in (data,samples):
        require(np.isfinite(rows).all() and np.array_equal(rows[:,0],np.arange(570)),'unordered frames')
    step,x,y,z,floor,gust,loft=data.T
    require(np.all(gust[100:178]) and np.all(floor[182:491]) and np.all(floor[518:]) and
            np.array_equal(loft,step>=491) and np.max(abs(x[214:422]-2443.37))<1. and
            np.allclose(z[184:491],1492.15,atol=1.),'lost footing or wrong landing')
    require(re.findall(r'JC_RUBBING id=5 count=(\d+) new=(\d)',log)==
            [('1','1')]+[('1','0')]*3,'incorrect repeat collection')
    require(np.array_equal(samples[:,1],step>=225) and np.array_equal(samples[:,1],samples[:,2]),
            'page journal changed unexpectedly')
    for i,text in ((94,'乘风登上三层'),(211,'拓印  ·  上层风铃'),(247,'回看  ·  上层风铃'),
                   (477,'入梁廊'),(530,'撤回平台')):
        require(text in events[i][-1],f'missing prompt {i}')
    hits=np.asarray(re.findall(r'JC_YULING_HIT t=([.\d]+)',log),float)
    delay=np.asarray(re.findall(r'JC_YULING_ECHO dt=([.\d]+)',log),float)
    guards=re.findall(r'JC_YULING_GUARD i=(\d+) block=(\d) gap=([.\d]+)',log)
    require(len(guards)==2 and guards[0][:2]==('215',str(int(name!='before'))) and
            guards[1][:2]==('530','0'),'missing or stale stand collision')
    if name!='before':
        require(abs(float(guards[0][2])-83.)<.5,'desk approach clearance')
    if name=='before':
        require(len(hits)==len(delay)==0 and not samples[:,3:].any(),'legacy chime')
    else:
        for i,text in ((184,'风铃 2.6 m'),(211,'可拓印'),(230,'梁廊入口'),(530,'沿回廊解开三索')):
            require(text in events[i][-2],f'wrong objective {i}')
        require(len(hits)==len(delay)==3 and np.allclose(delay,.367,atol=.002),'duplicate or missed echo')
        require(np.all(samples[184:491,3]) and not samples[493:,3].any(),'incorrect show/hide')
        for hit,start in zip(hits,(226,276,357)):
            pitch,image,wave=samples[start:start+46,4:].T
            def swing(lag):
                age=np.arange(len(pitch))/30.-lag
                impulse=np.where(age<0.,0.,16.*np.sin(5.42*age)*np.exp(-1.51*age))
                return impulse+1.7*np.sin(2.38*(hit+age))
            require(np.max(abs(pitch-swing(0)))<.04,'bell movement')
            require(np.max(abs(image-np.sin(np.deg2rad(swing(.36)))))<.002,'reflection delay')
            require(np.all(wave[:11]>4.) and np.allclose(wave[11:],np.arange(11,46)/30.-.36,atol=.002),
                    'wave onset or cadence')
    print(name,'PASS W/E flight, four uses, one page, loft and no saves',delay)
    return data


def views(base):
    old,new=[run(base,name) for name in ('before','after')]
    require(np.allclose(old,new,atol=.1,rtol=0),'different movement path')
    folders=[base/name/'Saved/Guilian' for name in ('before','after')]
    for folder in folders:
        require(sorted(p.name for p in folder.glob('Guilian_*.png'))==
                [f'Guilian_{i:04d}.png' for i in range(570)],'incomplete capture')

    def frame(folder,i):
        with Image.open(folder/f'Guilian_{i:04d}.png') as image:
            require(image.size==(1280,800),'resolution')
            return np.asarray(image.convert('RGB'),dtype=np.int16)
    for i in (135,190,211,258,289,316,352,374,407,525):
        delta=abs(frame(folders[1],i)-frame(folders[0],i)).max(axis=2)>12
        scene=delta[145:705].sum()
        print(i,'changed scene pixels',scene)
        if i in (190,211,258,289,352,374):
            require(scene>3500,'missing bell or reflection')
        if i==525:
            require(scene<1500,'gallery occlusion')

    # Fixed overhead shot. Compare two disjoint crops with the last frame
    # before the strike, separately from the material parameter readback.
    still=frame(folders[1],355)
    early=abs(frame(folders[1],359)-still).max(axis=2)>12
    late=abs(frame(folders[1],374)-still).max(axis=2)>12
    bell=early[120:345,350:950].sum()
    water=early[450:710,350:950].sum()
    response=late[450:710,350:950].sum()
    require(bell>40000 and water<10000 and response>30000 and response>3*water,
            'bell and water must move on different beats')
    print('bell early, water early/late',bell,water,response)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=['views','keys','archive','timing'])
    args=parser.parse_args()
    if args.mode=='keys':
        run(args.base,'keys')
    elif args.mode=='views':
        views(args.base)
    elif args.mode=='archive':
        for name in ('Write','Resume'):
            inspect(args.base,name)
        archive(args.base)
    else:
        for name in ('Base01','New02','New03','Base04'):
            inspect(args.base,name)
        timing(args.base,keep_lotus=True,point='upper')

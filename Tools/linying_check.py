"""Check the actual reed LOD, high-water bridge and paused keyboard comparison."""
from pathlib import Path
import argparse
import re

from PIL import Image
import numpy as np

from check_playtest import require
from guiting_check import timings
from luochao_check import sample


def check(base,name,timed=False,*,piers=False):
    paths,log=sample(base,name,timed,keep_dial=True)
    new=name in ('keys','after') or name.startswith('New')
    require('-JinCiLinyingStudy' in log and ('-JinCiOldLinying' in log)!=new,'edition')
    meshes=re.findall(r'JC_LINYING patch=(\d+) far=(\d+) anchors=(\d+) invalid=(\d+) collision=(\d+)',log)
    require(len(meshes)==5*new,'bank and all four bed quadrants')
    for near,far,roots,invalid,collision in meshes:
        require(int(near)>int(far)>0 and int(roots)>500 and collision==invalid=='0','root, tip, mesh or collision')
    traces=re.findall(r'JC_LINYING_RANGE shot=(\d+) step=(\d+) visible=(\d+) far=(\d+) saved=(\d+)',log)
    ranges={(int(s),int(t)):tuple(map(int,(n,f,c))) for s,t,n,f,c in traces}
    saved=[int(n)-int(f) for n,f,*_ in meshes]
    require(ranges[0,30]==(1,int(new),sum(saved[:1])),'high-water bank sections')
    if piers:
        # The pier beds extend towards the centre. At the winch the
        # closest quadrant remains detailed until the camera turns.
        require(new and log.count('JC_ZHUJI q=')==8 and len(set(saved[1:]))==1,'pier sectors')
        require(ranges[0,160]==(5,4,sum(saved)-saved[1]) and
                ranges[0,250]==(5,5,sum(saved)),'pier bed distance')
    else:
        require(ranges[0,160]==(5,5*new,sum(saved)),'exposed bed sections')
    if new:
        print(name,'asset triangles',sum(int(x[0]) for x in meshes),sum(int(x[1]) for x in meshes),
              'omitted at winch',ranges[0,30][2],ranges[0,160][2])
    if timed:
        return paths,log
    require('JC_LINYING_END frames=555' in log,'menu incomplete')
    require(ranges[1,70]==(1,0,0),'near bank did not return')
    events=re.findall(r'JC_LINYING_MENU step=(\d+) p=([-.,\d]+) pause=(\d+) row=(\d+) held=(\d+) fast=(\d+) casts=(\d+) far=(\d+)',log)
    data=np.array([[t,*p.split(','),*values] for t,p,*values in events],float)
    t,x,y,z,pause,row,held,fast,cast,far=data.T
    require(np.array_equal(t,np.arange(30,220)),'missing menu steps')
    paused=(t>=39)&(t<162)
    require(np.array_equal(paused,pause) and np.all(row[(t>=56)&paused]==4),'F10 or menu navigation')
    require(np.array_equal(held,(t>=72)&(t<152)) and np.array_equal(fast,(t>=98)&(t<133)),'space and arrows')
    require(np.all(cast==4*(1.-fast*new)),'stale shadow flags')
    require(np.all(np.ptp(data[paused,1:4],axis=0)<.01) and y[-1]-y[0]>200. and np.ptp(z)<1.,'motion or jump')
    return paths,log


def views(base):
    old,new=[check(base,s)[0] for s in ('before','after')]
    for a,b in zip(old,new):
        require(np.allclose(a[:,1:],b[:,1:],atol=.05,rtol=0),'different paths')
    for side in ('before','after'):
        files=(base/side/'Saved/Guiting').glob('Guiting_*.png')
        require(sorted(p.name for p in files)==[f'Guiting_{i:04d}.png' for i in range(555)],'frame count')
    def frame(i,side='after'):
        with Image.open(base/side/'Saved/Guiting'/f'Guiting_{i:04d}.png') as im:
            require(im.size==(1280,800),'resolution')
            return np.asarray(im.convert('RGB'),np.int16)
    def changed(a,b):
        return np.count_nonzero(np.max(np.abs(a-b),axis=2)>12)
    # The start of a standalone capture may have a different water reflection.
    # Check the architecture and bridge separately until the water settles.
    for i in range(5):
        a,b=frame(i),frame(i,'before')
        fixed=sum(changed(a[area],b[area]) for area in
                  [np.s_[:204],np.s_[444:],np.s_[204:444,530:750]])
        require(fixed<1500,'startup camera or structure drift')
        print('opening frame',i,'total / fixed areas',changed(a,b),fixed)
    require(changed(frame(10),frame(10,'before'))<1500,'reflection did not converge')
    for label,indices in [('winch',(10,17,57)),('shore',(126,143,164)),('flight',(336,360,392))]:
        counts=[int(changed(frame(i),frame(i,'before'))) for i in indices]
        print(label,counts)
        require(max(counts)<15360,'check scene or lighting drift')
    # At steps 82, 114 and 144 space is held over the same frozen frame.
    def menu(step):
        return frame(460+(step-30)//2)
    first,low,high=map(menu,(82,114,144))
    region=np.s_[60:680,280:1000,:]
    # Read the shaded piers, clear of the HUD, moving water and wind shader.
    piers=np.s_[:210,430:1100,:]
    restored=changed(first[piers],high[piers])
    preview=changed(first[piers],low[piers])
    require(changed(menu(64)[region],first[region])>100000 and
            changed(menu(156)[region],high[region])>100000,'Space did not hide and restore menu')
    print('shadow change / restored difference',preview,restored)
    require(preview>600 and restored*2<preview,'preview not reversible')
    print('PASS near bank, normal route, pause preview and resume')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path)
    p.add_argument('mode',choices=('keys','views','timing'))
    args=p.parse_args()
    if args.mode=='keys':
        check(args.base,'keys')
        print('PASS keyboard, F10 resume and shadow state')
    elif args.mode=='timing':
        timings(args.base,check)
    else:
        views(args.base)

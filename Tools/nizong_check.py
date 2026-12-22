"""Validate grounded mud contacts, return stair movement and the wet/dry appearance."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image
from check_playtest import inspect_zemai, require


def route(base,name,new,timed=False):
    log=(base/f'{name}.log').read_text(errors='replace')
    require(not re.search('JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material',log),name)
    require('LogExit: Exiting.' in log and 'JinCiNizongStudy' in log,name)
    require(('-JinCiOldNizong' in log)!=new and ('-JinCiNizongTiming' in log)==timed,name)
    inspect_zemai(name,log,arch=True,tracks=new)
    pier="-JinCiZhujiStudy" in log
    pool="-JinCiChihenStudy" in log
    stamps=re.findall(r'JC_NIZONG_STEP id=(\d+) foot=(\d+) x=([-.\d]+) y=([-.\d]+) yaw=([-.\d]+) quiet=(\d+)',log)
    require(len(stamps)==((10 if timed else 13) if new else 0),f'{name}: unexpected stamp count {len(stamps)}')
    for i,(slot,foot,x,y,yaw,quiet) in enumerate(stamps):
        require(int(slot)==i%5 and int(foot)==(i%5)%2 and int(quiet)==int(i<10),'planted foot sequence')
        require(abs(float(yaw)-np.pi/2)<.28 and abs(float(x)-(2060 if pool and i<5 else 2390 if pier and i<5 else 2600 if i<10 else 1570))<15,'shoe position or facing')
        if i>=10:
            require(float(y)<-1850,'stamp continued onto a stone step')
    takes=[]
    for shot in range(2 if timed else 3):
        seq=re.findall(rf'\[\s*(\d+)\]LogTemp: Display: JC_NIZONG_RUN shot={shot} step=(\d+) xyz=([-.\d]+),([-.\d]+),([-.\d]+) speed=(\d+) quiet=(\d+) marks=(\d+)',log)
        end=111 if timed else ((210 if pier else 150) if shot==2 else 120)
        require([int(v[1]) for v in seq[:end-30]]==list(range(30,end)),f'{name}: missing steps')
        data=np.array(seq[:end-30],dtype=float)
        require(np.isfinite(data).all() and data[0,7]==0 and np.max(data[:,7])==int(new),'trail activation')
        if shot!=2:
            require(np.all(data[4:51,5:7]==[240,1]) and abs(data[-1,3]-(431 if pool and shot==0 else -484 if pier and shot==0 else -2164))<1,'Ctrl + W or stop')
            require(np.max(abs(data[:,4]+607.85))<.8,'left the floor')
        else:
            require(np.all(data[:25,5]==420) and np.all(data[25:29,5]==(600 if new else 420)),'first stair speed')
            require(np.all(data[-20:,7]==0) and abs(data[-1,4]-92.15)<.8,'deck arrival or fade')
        takes.append(data)
    if not timed:
        require(log.count('JC_RUBBING id=3 count=1 new=1')==1 and 'JC_LIUMO_PAPER id=3 ink=1 visible=1' in log,'bridge rubbing')
        count=360 if pier else 300
        require(f'JC_NIZONG_END frames={count} exposed=1 wet=0.00 high=0 page=1' in log,'terminal state')
        folder=base/name/'Saved/Nizong'
        require(sorted(p.name for p in folder.glob('Nizong_*.png'))==[f'Nizong_{i:04d}.png' for i in range(count)],'missing frames')
    return takes,log


def wavefront(log,frame):
    # Intersect close-view pixel rays with the -700 cm bed. Follow two real
    # ankle contacts through three disjoint annuli, outside the sole itself.
    require('eye=X=2800.000 Y=-2405.000 Z=-581.000 target=X=2600.000 Y=-2280.000 Z=-689.000 fov=59.0' in log,
            'recalibrate pond camera')
    eye=np.array([2800,-2405,-581])
    def unit(v):
        return v/np.linalg.norm(v)
    direction=unit(np.array([2600,-2280,-689])-eye)
    right=unit(np.cross([0,0,1],direction))
    up=np.cross(direction,right)
    y,x=np.mgrid[:800,:1280]
    rays=direction+((x-640)[:,:,None]*right+(400-y)[:,:,None]*up)*np.tan(np.deg2rad(29.5))/640
    world=eye+(-700-eye[2])*rays/rays[:,:,2:]
    close=log.split('JC_ART_CAMERA')[-1].split('JC_NIZONG_RUN shot=2')[0]
    contacts=re.findall(r'\[\s*(\d+)\]LogTemp: Display: JC_NIZONG_STEP id=[23] foot=\d x=([-.\d]+) y=([-.\d]+)',close)
    require(len(contacts)==2,'missing wet steps')
    for tick,px,py in contacts:
        radius=np.hypot(world[:,:,0]-float(px),world[:,:,1]-float(py)-5)
        bands=[(radius>=r)&(radius<r+6) for r in (12,24,36)]
        measurements=[]
        for elapsed in (4,11,17):
            # Frame 151 of the game is screenshot 90 after two pre-rolls.
            i=int(tick)-61+elapsed
            delta=np.abs(frame('before',i)-frame('after',i)).max(axis=2)
            measurements.append([int(np.count_nonzero((delta>8)&b)) for b in bands])
        print('Annulus response at tick',tick,measurements)
        require(np.array_equal(np.argmax(measurements,axis=1),[0,1,2]) and
                np.min(np.diag(measurements))>800,'no travelling wave')


def pictures(base):
    old,_=route(base,'before',False)
    new,log=route(base,'after',True)
    for a,b in zip(old[:2],new[:2]):
        require(np.allclose(a[:,1:7],b[:,1:7],atol=.05,rtol=0),'matched crossing diverged')
    require(new[2][-1,3]>old[2][-1,3]+25,'no gain leaving mud')
    print('Final bridge Y in cm',old[2][-1,3],new[2][-1,3])
    def frame(side,i):
        with Image.open(base/side/'Saved/Nizong'/f'Nizong_{i:04d}.png') as im:
            require(im.size==(1280,800),'resolution')
            return np.asarray(im.convert('RGB'),dtype=np.int16)
    def count(i):
        d=np.abs(frame('before',i)-frame('after',i)).max(axis=2)
        return np.count_nonzero(d>10)
    for start in (0,90):
        idle=count(start+2)
        active=[count(start+i) for i in range(19,62,3)]
        late=count(start+89)
        print('View',start//90,'changed pixels idle, active median, peak, settled:',idle,np.median(active),max(active),late)
        require(np.median(active)>idle+(200 if not start else 1200) and late<np.median(active)*.4,'footprint visibility or fade')
    wavefront(log,frame)
    print('PASS quiet walk, alternating shoes, travelling ripple, E rubbing, stair speed and bridge return')


def timings(base,sample_route=route):
    from yuyin_check import read_capture
    print('GPU ms (median / P95) player, near')
    anchor=None
    for name in ('Base01','New02','New03','Base04'):
        takes,log=sample_route(base,name,name.startswith('New'),True)
        require('Tracing Screenshot' not in log,'capture overhead')
        cols,rows=read_capture(log,user_dir=base/name,expected_frames=236)
        points=[]
        summary=[]
        for take in takes:
            # Omit the camera cut, pre-roll and idle tail. Same simulation
            # steps in all four captures, elapsed GPU times from Metal.
            sample=[rows[int(row[0])] for row in take[12:64]]
            points.extend([[float(r[cols.index('View/Pos'+axis)]) for axis in 'XYZ'] for r in sample])
            gpu=np.array([float(r[cols.index('GPUTime')]) for r in sample])
            require(np.isfinite(gpu).all() and np.min(gpu)>0,'invalid timing')
            summary.extend([np.median(gpu),np.sort(gpu)[49]])
        if anchor is None:
            anchor=points
        require(np.allclose(anchor,points,atol=.25,rtol=0),'camera diverged')
        print(name,*[round(float(x),2) for x in summary])


def tide(base):
    from shuye_check import shots
    shots(base,'Qianhen')
    for name in ('before','after'):
        require('JC_NIZONG_STEP' not in (base/f'{name}.log').read_text(),'false contact at rest')
    def frame(name,i):
        with Image.open(base/name/'Saved/Qianhen/after'/f'Qianhen_{i:04d}.png') as im:
            return np.asarray(im.convert('RGB'),dtype=np.int16)
    changed=[]
    for i in range(180,270):
        delta=np.abs(frame('after',i)-frame('before',i)).max(axis=2)
        changed.append(int(np.count_nonzero(delta>10)))
    print('Drain median and peak changed pixels',np.median(changed),max(changed))
    require(max(changed)<1280*800*.005,'idle shader changed drain appearance')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--timing',action='store_true')
    mode.add_argument('--tide',action='store_true')
    args=parser.parse_args()
    (timings if args.timing else tide if args.tide else pictures)(args.base)

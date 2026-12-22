"""Verify the east landing, the fight on the exposed steps and the dragon aisle."""
from pathlib import Path
import argparse
import re

import numpy as np
from PIL import Image

from check_playtest import require
from guilian_check import read
from xiyin_check import frames
from yuyin_check import read_capture


def walk(base, name, timed=False):
    log = read(base,name,True)
    new = name not in ('before','Base01','Base04')
    require('-JinCiRangzhuStudy' in log and ('-JinCiOldRangzhu' in log)!=new and
            'JC_HUITAN material=M_HuitanSteps_Jierong ' in log and
            log.count('JC_RANGZHU slots=5 pieces=7')==int(new) and
            'JC_SAVE ' not in log and 'JC_LOAD ' not in log, 'material, route or isolation')
    rows = re.findall(r'\[\s*(\d+)\]LogTemp: Display: JC_RANGZHU_RUN i=(\d+) p=([-.\d]+),([-.\d]+),([-.\d]+) '
                      r'eye=([-.\d]+),([-.\d]+),([-.\d]+) yaw=([-.\d]+) pitch=([-.\d]+) gate=(\d) '
                      r'wet=([-.\d]+) goal=\[(.*?)\] prompt=\[(.*?)\]',log)
    require(len(rows)>=441 if timed else len(rows)==450 and 'JC_RANGZHU_END frames=450' in log,'short capture')
    data = np.array([row[:-2] for row in rows],float)
    frame,i,x,y,z,ex,ey,ez,yaw,pitch,gate,wet=data.T
    require(np.isfinite(data).all() and np.array_equal(i,np.arange(len(i))) and
            np.array_equal(gate,i>=150) and not wet.any(),'timeline, gate or immersion')
    require('右侧深水 1.4 m' in rows[30][-1] and '浅水折返' in rows[49][-1] and
            '已回到岸上' in rows[60][-1] and abs(x[85]-3468.63)<.1,'landing or warning')
    require(abs(x[150]-2640.)<1 and abs(x[213]-3113.45)<1 and x[291]>3900 and
            abs(y[300]+945)<1 and y[417]>980 and np.max(abs(x[300:]-3390))<1,'threshold or aisle')
    reach = np.hypot(ex-x,ey-y)
    shift = np.linalg.norm(np.diff(data[:150,5:8],axis=0),axis=1)
    if new:
        require(min(reach[70:140])>190 and max(shift)<60 and min(reach[300:])>165,
                'shoulder view crushed or unstable')
        require(np.allclose(pitch[70:140],-38.) and np.allclose(pitch[265:290],-17.),'side or bridge pitch')
    else:
        require(max(reach[70:140])<70 and max(shift)>300,'missing closed door collision')
    print(name,'landing distance',round(reach[80],2),'max movement',round(max(shift),2))
    return data, [r[-2:] for r in rows], log


def compare(base, views):
    poses,shots,front=[],[],[]
    for name in ('before','after'):
        data,cues,_ = walk(base,name)
        if poses:
            require(cues==first,'objective or warning changed')
        else:
            first=cues
        poses.append(data[:,[1,2,3,4,8,10,11]])
        front.append(data[185,5:10])
        if views:
            shots.append(frames(base/name/'Saved/Rangzhu','Rangzhu',450))
    require(np.allclose(*poses,rtol=0,atol=.1),'movement, yaw or water changed')
    require(np.allclose(*front,rtol=0,atol=.1),'front camera changed')
    if not views:
        return
    for i in (30,65,80,150,185,213,251,277,310,345,375,408):
        pair=[]
        for files in shots:
            with Image.open(files[i]) as im:
                require(im.size==(1280,800) and np.asarray(im.convert('L')).std()>8,'invalid image')
                pair.append(np.asarray(im.convert('RGB'),dtype=np.int16)[155:690])
        changed=np.max(abs(pair[0]-pair[1]),axis=2)>8
        n=int(changed.sum())
        if i==185:
            # Same eye, pitch and yaw. Separate the material from the new camera.
            core=int(changed[230:460,420:590].sum())
            side=int(changed[25:525,800:1120].sum()+changed[25:525,:220].sum())
            require(core>10000 and side<1000,'missing or overbroad commander mask')
            print('torso',core,'outer strips',side)
        print(i,'changed pixels',n)
        if i in (65,80,213,375):
            require(n>100000,'missing view adjustment')

def timing(base):
    print('GPU median / P95 ms: closed door, turn, forward, aisle')
    ref=None
    cameras={}
    for name in ('Base01','New02','New03','Base04'):
        data, _, log = walk(base,name,True)
        require('Tracing Screenshot' not in log,'screenshot during timing')
        cols, rows = read_capture(log,user_dir=base/name,expected_frames=535)
        gpu=np.array([float(row[cols.index('GPUTime')]) for row in rows])[data[:441,0].astype(int)]
        poses=data[:441,[2,3,4,8,10,11]]
        if ref is None:
            ref=poses
        require(np.allclose(poses,ref,rtol=0,atol=.1),'timing paths differ')
        camera=data[:441,5:8]
        require(np.allclose(camera,cameras.setdefault(name[:3],camera),rtol=0,atol=.25),'different repeated cameras')
        stats=[]
        for lo,hi in ((55,146),(195,229),(248,290),(306,414)):
            times=gpu[lo:hi]
            require(np.isfinite(times).all() and times.min()>0,'invalid timing')
            stats.extend((np.median(times),np.sort(times)[int(np.ceil(.95*len(times)))-1]))
        print(name,*(round(float(v),2) for v in stats))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=['keys','views','timing'])
    args=parser.parse_args()
    if args.mode=='timing':
        timing(args.base)
    elif args.mode=='keys':
        walk(args.base,'keys')
    else:
        compare(args.base,True)

"""Read the north winch, southern bank and emergency return in matched UE sessions."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image
from check_playtest import require
from guiting_check import route, RUN, timings


def sample(base,name,timed=False,keep_dial=False):
    paths,log=route(base,name,timed,ebb=True)
    new=keep_dial or name in ('after','keys') or name.startswith('New')
    require('-JinCiLuochaoStudy' in log and ('-JinCiOldLuochao' in log)!=new,'edition')
    geometry=re.findall(r'JC_LUOCHAO face=(\d+) top=([.\d]+) water=(\d+) reeds=(\d+) invalid=(\d+) collision=(\S+) discs=3',log)
    require(len(geometry)==int(new),'failed to install')
    if new:
        face,top,water,reeds,bad,collision=geometry[0]
        require(902.<float(top)<907. and 0<int(face)<12000 and 0<int(water)<32000 and
                0<int(reeds)<54000 and bad=='0' and collision=='0/0/0/0','bounds, collision or complexity')
    triangles=33008+4*4*6*2 if new else 30896
    require(f'JC_MINGLIANG boards=120 bells=10 tris={triangles} ' in log,'deck joints')
    rows=re.findall(r'JC_LUOCHAO_RUN shot=(\d+) step=(\d+) tide=([-.\d]+) yaw=([-.\d]+) post=(\d) foam=(\d) z=([-.\d]+) bank=(\d)',log)
    cues={(int(r[1]),int(r[2])):r[-2] for r in RUN.findall(log)}
    for shot,path in enumerate(paths):
        samples=np.array([r for r in rows if int(r[0])==shot],float)
        if timed:
            samples=samples[:len(path)]
        require(np.array_equal(samples[:,1],path[:,2]),'missing dial steps')
        _,step,tide,yaw,post,foam,z,bank=samples.T
        require(np.all(bank==int(new)) and np.all(post==int(not new)),'legacy plinth or bank')
        if not new:
            require(not foam.any() and not yaw.any(),'legacy motion')
            continue
        fall=(125.-tide)/955.
        require(np.max(np.abs((yaw-fall*315.+180.)%360.-180.))<.005,'spindle rotation')
        active=(tide<124.)&(tide>=-706.)
        require(np.array_equal(active,foam) and np.allclose(z[active],tide[active],atol=.005),'foam/tide mismatch')
        if shot>=4:
            continue
        require(np.all(np.diff(tide)<=0.) and active.sum()>65 and tide[0]==125. and tide[-1]==-830.,'drain')
        for j in np.where(path[:,11]==2)[0]:
            message=cues[shot,int(step[j])]
            value=re.search(r'退水 (\d+)%',message)
            require(value and 0<=int(value[1])<=99 and abs(float(value[1])-100.*fall[j])<1.001,'water level cue')
    if not timed:
        require('JC_BRIDGE retracted after exit' in log and paths[2][-1,4]>3035. and not paths[2][-1,12],
                'did not reach safety')
        if new:
            require('横桥将收' in cues[0,60] and 'S 回北台' in cues[2,100] and '先回北台' in cues[2,151],
                    'missing return notice')
    return paths,log


def views(base):
    a,b=[sample(base,side)[0] for side in ('before','after')]
    for i,j in zip(a,b):
        require(np.allclose(i[:,1:],j[:,1:],atol=.05,rtol=0),'different path or state')
    for side in ('before','after'):
        paths=(base/side/'Saved/Guiting').glob('Guiting_*.png')
        require(sorted(p.name for p in paths)==[f'Guiting_{j:04d}.png' for j in range(460)],'missing image')
    def frame(side,index):
        with Image.open(base/side/'Saved/Guiting'/f'Guiting_{index:04d}.png') as im:
            require(im.size==(1280,800),'resolution')
            return np.asarray(im.convert('RGB'),np.int16)
    def diff(i):
        return np.max(np.abs(frame('after',i)-frame('before',i)),axis=2)>12
    face=int(diff(1)[490:800,220:810].sum())
    seam=int(diff(1)[348:388,420:720].sum())
    bank=int(diff(126)[130:346].sum())
    crest=int(diff(142)[409:645].sum())
    print('face, joint, bank and water pixels',face,seam,bank,crest)
    require(face>6000 and seam>1000 and bank>1300 and crest>1000,'missing visible change')
    print('PASS dial, tide, bridge retained until return, wind landing and lotus')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path)
    p.add_argument('mode',choices=('keys','views','timing'))
    args=p.parse_args()
    if args.mode=='keys':
        sample(args.base,'keys')
        print('PASS retreat, repeat E, landing, interruption and boundaries')
    elif args.mode=='timing':
        timings(args.base,sample)
    else:
        views(args.base)

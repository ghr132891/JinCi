"""Check the courtyard sky, exposed bridge crossing, rubbing and return to the deck."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image
from check_playtest import require
from yuyin_check import read_capture

FRAMES = (0, 4, 11, 16, 20, 25, 31, 40, 51, 62, 73, 89, 90, 99, 113, 132, 147, 163, 179, 180, 191, 195, 197, 204, 215, 230, 246, 265, 280, 302, 327, 359)
ACTIVE = 'JC_COURT_SKY active=1 size=128 mips=8 crc=75a4dbe6'


def scene(base, name, gravel=False):
    log=(base/f'{name}.log').read_text(errors='replace')
    baseline=name in ('before','Base01','Base04','CourtOld')
    old=baseline and not gravel
    active=not old and name!='Disabled' and '-nullrhi' not in log
    if gravel=='liying':
        require(('-JinCiOldLiying' in log)==baseline and ('JC_LIYING q=' in log)!=baseline and
                log.count('JC_LISHENG q=')==4,name+' wrong stone detail')
    elif gravel:
        require(('-JinCiOldLisheng' in log)==baseline and ('JC_LISHENG q=' in log)!=baseline,name+' wrong detail')
    require('LogExit: Exiting.' in log and not re.search(
        r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|JC_SAVE |JC_LOAD ',log),name)
    require('-JinCiCourt' in log and '-JinCiChuguangProbe' in log and
            ('-JinCiOldTingguang' in log)==old and 'JC_GATE_SKY active=' not in log and
            log.count(ACTIVE)==log.count('JC_COURT_SKY active=')==int(active),name+' wrong sky')
    return log


def path(base, name, gravel=False, headless=False):
    log=scene(base,name,gravel)
    back=name in ('back','right')
    tilt=name in ('left','right')
    require('-JinCiTingguangStudy' in log and 'JC_NIZONG_END frames=360 exposed=1 wet=0.00 high=0 page=1' in log and
            ('-JinCiZhujiReturn' in log)==back and ('-nullrhi' in log)==(back or tilt or headless) and
            ('-JinCiLishengTurn' in log)==tilt,'wrong route')
    rows=re.findall(r'JC_NIZONG_RUN shot=(\d+) step=(\d+) xyz=([-.\d]+),([-.\d]+),([-.\d]+) speed=(\d+) quiet=(\d+) marks=(\d+)',log)
    cues=re.findall(r'JC_TINGGEN_RUN shot=(\d+) step=(\d+) active=4 known=(\d+) goal=\[(.*?)\] prompt=\[(.*?)\]',log)
    data=np.array(rows,float)
    require(len(rows)==len(cues)==360 and np.isfinite(data).all(),'short route')
    for i,(shot,step,known,goal,prompt) in enumerate(cues):
        require((shot,step)==rows[i][:2] and int(shot)==min(i//90,2) and
                int(step)==i-90*int(shot)+30 and int(known)==int(i>=197),'wrong phase')
    lateral,through=('D','S') if back else ('A','W')
    tip='避开柱脚  ·  对准两柱之间' if name=='before' and not gravel else '移到柱间  ·  按 '+lateral
    if tilt:
        tip='鼠标右转  ·  对准柱间' if back else '鼠标左转  ·  对准柱间'
        require(all(c[-2]==tip for c in cues[:7]) and abs(data[89,2]-2040.)<2.,'mouse correction')
    require(cues[0][-2]==tip and cues[20][-2]=='穿过柱间  ·  按 '+through and
            cues[60][-2]=='绕至白阶前  ·  按 '+through,'failed alignment')
    x,y,z=data[:,2:5].T
    sign=-1 if back else 1
    require(np.max(abs(y[:20]))<=80. and np.all((x[20:90]>=1940)&(x[20:90]<=2140)) and
            np.all(np.diff(sign*y[:90])>=0) and sign*y[89]>800 and np.allclose(z[:90],-607.85,atol=1),'pillar collision')
    require('可拓印' in cues[195][-2] and '拓印  ·  飞梁桥墩' in cues[195][-1] and
            '回看' in cues[197][-1] and '上白阶' in cues[197][-2] and
            '过桥入殿' in cues[-1][-2] and z[-1]>90,'missed interaction or bridge')
    print(name,tip,'centre',x[20],'exit',y[89],'deck',x[-1],y[-1],z[-1])
    return data


def keys(base):
    a,b=(path(base,n) for n in ('before','after'))
    path(base,'back')
    require(np.allclose(a,b,rtol=0,atol=.1),'route drift')


def views(base):
    keys(base)
    for i in FRAMES:
        pair=[]
        for name in ('before','after'):
            with Image.open(base/name/'Saved/Nizong'/f'Nizong_{i:04d}.png') as im:
                require(im.size==(1280,800) and np.asarray(im.convert('L')).std()>8,'invalid capture')
                pair.append(np.asarray(im.convert('RGB'),dtype=np.int16))
        diff=np.abs(pair[1]-pair[0])
        scene_delta=diff[135:686]
        hud=(diff[46:99,900:].max(axis=2)>12).sum()
        print(i,'mean',round(float(scene_delta.mean()),4),'p95',np.percentile(scene_delta,95),'hud',hud)
        require(scene_delta.mean()<4. and np.percentile(scene_delta,95)<=12,'lighting drift')
        if i==0:
            require(hud>180,'missing cue')



def measure(base,name,gravel=False):
    log=scene(base,name,gravel)
    court=name.startswith('Court')
    target='JC_BENCH point=court pitch=-10 yaw=0' if court else 'JC_BENCH point=seats open=1'
    require(target+' input=0 save=0' in log and 'Tracing Screenshot' not in log and
            '-benchmark' not in log and '-ResX=1920 -ResY=1080' in log and '-novsync' in log and
            ('r.SkyLight.UsePreFiltered=0' in log)==(name=='Disabled'),'wrong profile')
    changes=re.findall(r'JC_CHUGUANG frame=(\d+) sky=(\d) shaders=(\d) textures=(\d) meshes=(\d)',log)
    require(changes and changes[-1][1]=='0','sky still pending')
    cols,rows=read_capture(log,user_dir=base/name,expected_frames=360)
    keys=('FrameTime','RenderThreadTime','GPUTime','Exclusive/RenderThread/RDG_Execute',
          'RDGCount/Passes','PSO/PSOMisses','View/PosX','View/PosY','View/PosZ')
    idx=[cols.index(k) for k in keys]
    data=np.array([[float(r[k]) for k in idx] for r in rows])
    samples=data[60:]
    require(np.isfinite(data).all() and samples[:,:3].min()>0 and
            np.allclose(samples[:,6:],samples[-1,6:],atol=1,rtol=0),'invalid data or camera')
    p=int(samples[:,0].argmax())
    last_busy=max((j for j,c in enumerate(changes) if c[1]=='1'),default=-1)
    print(name,'skyReady',changes[last_busy+1][0],'peak',p+60,'frame/render/gpu/rdg/passes/misses',
          *samples[p,:6].round(2),'startupPeak',round(float(data[1:60,0].max()),2))
    print(name,'stats',*np.percentile(samples[:,0],[50,95,100]).round(2),
          round(float(np.median(samples[:,2])),2),round(float(samples[:,3].max()),2),
          int(samples[:,4].max()),int((samples[:,0]>33.33).sum()))
    return samples[-1,6:]


def timing(base):
    cameras={}
    for name in ('Base01','New02','New03','Base04','CourtOld','CourtNew'):
        key=name.startswith('Court')
        position=measure(base,name)
        require(np.allclose(cameras.setdefault(key,position),position,atol=1,rtol=0),'view drift')


def bake(base):
    import gate_sky_check as sky
    for name in ('Court','Seats'):
        log=(base/f'{name}.log').read_text(errors='replace')
        data=(base/name/'Saved/GateSky/Capture.jcsky').read_bytes()
        crc=sky.validate(data)
        require('LogExit: Exiting.' in log and 'JC_LIGHT region=court' in log and
                'JC_COURT_SKY active=' not in log and 'JC_GATE_SKY active=' not in log and
                ('-JinCiJiechuBench' in log)==(name=='Seats') and
                f'JC_GATE_SKY saved={len(data)} crc={crc:08x}' in log,'invalid readback')
        print(name,'crc',f'{crc:08x}','brightness',sky.HEADER.unpack_from(data)[2])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('views','keys','timing','fallback','bake'))
    args=parser.parse_args()
    if args.mode=='fallback':
        measure(args.base,'Disabled')
    else:
        {'views':views,'keys':keys,'timing':timing,'bake':bake}[args.mode](args.base)
    print('PASS',args.mode)

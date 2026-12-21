"""Check the south cypress geometry, matched cameras, canopy motion and frame times."""
import argparse
from pathlib import Path
import re

import check_playtest as qa
from fangying_check import check_cast, summary
from frame_report import WARMUP, read_rows, read_view, view_drift
from helin_check import one, state
from yunbian_check import require
from zhenxi_check import series, sky_clear


EYES=[(-16313.217,-4558.284,3863.609),(-15800,-5310,3790),(-15435,-5020,3847),
      (-14820,-5165,3730),(-14380,3980,3770)]


def geometry(log,new,*,baimai=False):
    name='Baimai' if baimai else 'Baiyu'
    detailed=baimai and new
    split=baimai or new
    check_cast(log,True,walk_faces=1994124 if detailed else 1986130)
    require('LogExit: Exiting.' in log and f'JC_{name.upper()}_END frames=360 control=1' in log
            and 'JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=14600 ao=68' in log
            and 'JC_LIANGQUAN cups=SM_Liangquan water=M_LiangquanWater' in log
            and not re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material',log),
            'failed scene, light or south puzzle')
    args=one(r'LogInit: Command Line: (.+)',log).split()
    require((f'-JinCiOld{name}' in args)!=new and all(f in args for f in (
        '-JinCiVerifyBeds',f'-JinCi{name}Study','-JinCiBaishaoStudy','-benchmark','-fps=30')),
        'wrong camera study')
    require(one(r'JC_BAIYU ([^\r\n]+)',log)==
            f'split={int(split)} spurs=280 roots={1680 if split else 560} invalid=0',
            'wrong number of pinned roots')
    for line in ('JC_LINTING_CROWN evergreen=15960 gold=5880 invalid=0',
                 'JC_JIANYE clipped=43680 invalid=0',f'JC_SHUYING bark={192414 if detailed else 184420} invalid=0',
                 'JC_QINGLU_CHECK moving=751656 moss=42512 invalid=0'):
        require(line in log,'invalid tree, UV, bark or ground')
    far=one(r'JC_YUANCUI_CHECK beds=10 verts=131040 far=87360 near=174720 bytes=\d+ hash=(\w+) invalid=0',log)
    beds=re.findall(r'JC_BED_CHECK walk (\d+) (verts=\d+ indices=\d+ hash=\w+ [^\r\n]+collision=0)',log)
    require([int(k) for k,_ in beds]==list(range(40)) and
            beds[26][1].startswith('verts=32760 indices=87360 hash='),'bad vegetation section')
    wood='verts=20753 indices=94974' if detailed else 'verts=16335 indices=70992'
    require(beds[27][1].startswith(wood+' hash='),'bad trunk or bough count')
    views=re.findall(rf'JC_{name.upper()}_VIEW shot=(\d) eye=X=([-\d.]+) Y=([-\d.]+) Z=([-\d.]+) gauges=1',log)
    require(len(views)==len(EYES) and all(int(s)==i and tuple(map(float,xyz))==EYES[i]
            for i,(s,*xyz) in enumerate(views)),'camera shifted or gauges missing')
    require('JC_YUANCUI enabled=1 far=8 beds=10' in log and
            'JC_YUANCUI enabled=1 far=6 beds=10' in log and
            'JC_LIANJING trim=1 casts=14 total=40' in log,'missing LOD or shadow change')
    return [record for _,record in beds],far,state(log)


def compare(a,b,*,baimai=False):
    slot=27 if baimai else 26
    require(len(a[0])==len(b[0])==40 and
            [i for i,(x,y) in enumerate(zip(a[0],b[0])) if x!=y]==[slot],
            'unexpected planting changes')
    require(a[0][slot].split()[2]!=b[0][slot].split()[2] and (a[1]==b[1])==baimai,
            'unexpected near mesh or distant canopy change')
    require(a[2]==b[2],'LOD or shadow transitions changed')


def study(folder,*,baimai=False,reference=None):
    name='Baimai' if baimai else 'Baiyu'
    import numpy as np
    from PIL import Image
    trees=[]
    paths=[]
    for side in ('before','after'):
        text=(folder/(side+'.log')).read_text(errors='replace')
        trees.append(geometry(text,side=='after',baimai=baimai))
        paths.append(folder/side/'Saved'/name/side)
        qa.PROOF=paths[-1]
        stamp=(folder/side/'started').stat().st_mtime_ns
        require(len({qa.inspect_frame(f'{name}_{i:04d}',stamp,(1280,800)) for i in range(360)})==360,
                'duplicate frame')
        qa.inspect_frame('North',stamp,(1280,800))
    compare(*trees,baimai=baimai)
    if reference is not None:
        # A shared code change can affect both sides of a runtime switch.
        # Compare the baseline to an independent build of the last release.
        require(baimai,'use a 1.186 reference with --baimai')
        previous=geometry(reference.read_text(errors='replace'),True)
        require(previous==trees[0],'baseline differs from archived 1.186 beds, LOD or shadows')
        print('matched archived 1.186 beds, distant canopy, LOD and shadows')
    def read(path,name):
        with Image.open(path/(name+'.png')) as picture:
            return np.asarray(picture.convert('RGB'),dtype=np.int16)
    diff=abs(read(paths[0],'North')-read(paths[1],'North')).max(axis=2)
    print('changed bed',27 if baimai else 26,'far',trees[0][1],trees[1][1],'north_over10',int((diff>=10).sum()))
    require((diff>=10).mean()<.001,'north control changed')
    for shot,region in enumerate((np.s_[135:400,1020:],np.s_[95:525,390:942],
                                  np.s_[100:640,225:1055],np.s_[100:640,225:1055])):
        prev=None
        changes=[]
        motion=[]
        # A fixed screen crop, not a segmentation of the tree. Track the
        # bright end of the green channel separately from the frame delta.
        brightness=[]
        for frame in range(90*shot,90*shot+90):
            old,new=[read(path,f'{name}_{frame:04d}') for path in paths]
            delta=abs(old-new).max(axis=2)>=10
            if shot==1 and frame%6==0:
                sample=[]
                for image in (old,new):
                    r,g,b=image[region].transpose(2,0,1)
                    green=g[(g>r+9)&(g>b+9)]
                    require(green.size>0,'empty canopy colour sample')
                    sample.append((green.size,green.mean(),np.percentile(green,95)))
                brightness.append(sample)
            if shot==0:
                require(delta[:445,:970].mean()<.001 and delta[450:600,1060:1155].mean()<.01
                        and delta.mean()<.07,'inspect entrance path, cup or lamp')
            changes.append(delta[region].mean())
            if prev is not None:
                motion.append(abs(new[region]-prev).mean())
            prev=new[region]
        if brightness:
            for side,values in zip(('before','after'),np.mean(brightness,axis=0)):
                print(side,'green_pixels=%.0f green_mean=%.2f green_p95=%.2f'%tuple(values))
        print(shot,'change_mean=%.5f min=%.5f motion=%.4f'%(np.mean(changes),min(changes),np.mean(motion)))
        require(min(changes)>(.01 if baimai else .045) and np.mean(motion)>.04,'missing change or frozen view')


def bench(folders,*,study='Baiyu'):
    baseline=f'-JinCiOld{study}'
    old,new,flag,far={
        'Baiyu': (1986130,1986130,'Baishao',6),
        'Baimai': (1986130,1994124,'Baishao',6),
        'Lianxi': (1994124,1994124,'Lianxi',7),
        'Lianyao': (2056260,2056260,'Lianpan',7),
        'Lianpan': (2013420,2056260,'Lianpan',7),
        'Puqing': (2013420,2013420,'Pujing',7),
        'Pujing': (2013420,2013420,'Pujing',7),
        'Puwen': (1994124,2013420,'Puwen',7),
    }[study]
    camera='JC_ART_CAMERA eye='+{
        'Baishao': 'X=-15800.000 Y=-5310.000 Z=3790.000 target=X=-15058.000 Y=-4740.000 Z=3840.000 fov=60.0',
        'Lianxi': 'X=-13230.000 Y=-6800.000 Z=3720.000 target=X=-12200.000 Y=-7000.000 Z=3440.000 fov=53.0',
        'Lianpan': 'X=-12303.000 Y=-6434.000 Z=3658.000 target=X=-12303.000 Y=-6280.000 Z=3604.000 fov=53.0',
        'Pujing': 'X=-12236.000 Y=-6350.000 Z=3658.000 target=X=-12236.000 Y=-6110.000 Z=3596.000 fov=55.0',
        'Puwen': 'X=-12472.000 Y=-6210.000 Z=3733.000 target=X=-12291.000 Y=-6100.000 Z=3604.000 fov=57.0',
    }[flag]
    flag=f'-JinCi{flag}Bench'
    views=[]
    signature=None
    total={'Old':[],'New':[]}
    for folder in folders:
        require({p.stem for p in folder.glob('Gate*.csv')}==
                {'GateOld1','GateOld2','GateNew1','GateNew2'},'incomplete set')
        for key in total:
            runs=[]
            for i in (1,2):
                path=folder/f'Gate{key}{i}.csv'
                log=path.with_suffix('.log').read_text(errors='replace')
                check_cast(log,True,walk_faces=new if key=='New' else old)
                if study=='Lianyao':
                    qa.inspect_quanyi(path.stem,log,lianpan=True,lianyao=key=='New')
                    qa.inspect_pad_motion(path.stem,log,enabled=key=='New')
                elif study=='Lianpan':
                    qa.inspect_quanyi(path.stem,log,puqing=True,lianpan=key=='New')
                elif study=='Puqing':
                    qa.inspect_quanyi(path.stem,log,pujing=True,puqing=key=='New')
                elif study=='Pujing':
                    qa.inspect_quanyi(path.stem,log,lianxi=True,pujing=key=='New')
                elif study in ('Puwen','Lianxi'):
                    qa.inspect_quanyi(path.stem,log,lianxi=study=='Puwen' or key=='New')
                header,rows,meta=read_rows(path)
                cmd=one(r'LogInit: Command Line: (.+)',log).strip('" ')
                require(meta.get('[commandline]','').strip('" ').endswith(cmd) and
                        (baseline in cmd.split())==(key=='Old') and
                        all(x in cmd for x in (flag,'-JinCiBench','-novsync',
                            '-ResX=1920 -ResY=1080','t.MaxFPS 0','-RenderOffscreen')) and
                        camera in log
                        and 'JC_BENCH point=springs input=0 save=0' in log and
                        f'JC_YUANCUI enabled=1 far={far} beds=10' in log and 'LogExit: Exiting.' in log and
                        not re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed',log)
                        and sky_clear(log) is not None,'invalid benchmark '+path.name)
                if signature is None:
                    signature=state(log)
                require(signature==state(log),'inconsistent LOD or shadow count')
                views.extend(read_view(header,rows))
                times=series(header,rows,'FrameTime')
                require(min(times)>0,'bad frame time')
                print(folder.name,path.stem,'early_peak=%.2f'%max(times[1:WARMUP]),summary(times[WARMUP:]))
                runs.extend(times[WARMUP:])
            total[key].extend(runs)
            print(folder.name,key,summary(runs))
    require(not view_drift(views),'camera movement')
    for key in total:
        print('pooled',key,summary(total[key]))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pair',type=Path)
    parser.add_argument('--bench',type=Path,nargs='+')
    parser.add_argument('--baimai',action='store_true',help='compare bark while holding both canopy meshes fixed')
    parser.add_argument('--reference',type=Path,help='optional original 1.186 Baiyu after.log from the same platform')
    args=parser.parse_args()
    study(args.pair,baimai=args.baimai,reference=args.reference)
    if args.bench:
        bench(args.bench,study='Baimai' if args.baimai else 'Baiyu')

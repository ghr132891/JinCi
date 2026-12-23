"""West pool rushes, two lamp pairs and one uninterrupted approach to the paper puppet."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import inspect_mohui, inspect_shuyuan, inspect_tingjing, inspect_xianchu, require
from yuyin_check import read_capture_file

SHOTS=(40,58,74,86,95,108,119,141,174,217,258,288,322,354,404,436,450,494,526,540)


def read(root,name,edition='Puting'):
    text=(root/(name+'.log')).read_text(errors='replace')
    old=name.startswith('Base') or name=='before'
    require('LoadMap(/Game/Maps/L_JinCi_Detail)' in text and '-UserDir=' in text and
            'LogExit: Exiting.' in text and ('-JinCiOld'+edition in text)==old and
            not re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|JC_SAVE |JC_LOAD ',text),
            name+' map, version or exit')
    inspect_mohui(name,text,quchi=True,yingqu=True,huiguang=True)
    faces=2387504+inspect_shuyuan(name,text)+inspect_tingjing(name,text)+inspect_xianchu(name,text)
    require(f'JC_GARDEN_ZONE zone=walk batches=40 triangles={faces} ready=1' in text and
            'JC_PUYING tufts=225 blades=2475 sheaths=900 heads=174' in text,name+' growth budget')
    return text


def keys(root,edition='Puting'):
    axis=[]
    for name in ('before','after'):
        text=read(root,name,edition)
        require('-JinCiPutingKeys' in text and 'JC_YINGQU_END routes=9' in text,'incomplete keys')
        for route in range(9):
            rows=re.findall(rf'JC_YINGQU_RUN route={route} step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) '
                            r'wet=(\d) exit=(-?\d) pages=(\d) goal=([^\r\n]+)',text)
            require([int(r[0]) for r in rows]==list(range(30,410)),name+' key steps')
            require(all(r[6]=='0' for r in rows),'false rubbing')
            if route==6:
                original=[]
                for row in rows:
                    prompt=row[-1]
                    if re.fullmatch(r'沿石道靠近青衣纸偶  ·  [0-9.]+ 米',prompt):
                        prompt='沿石道靠近青衣纸偶' if float(row[1])<-20600 else '随纸偶试印，或从台下穿过'
                    original.append((*row[:-1],prompt))
                axis.append(original)
            xy=np.array([[float(r[1]),float(r[2])] for r in rows])
            if name=='before' and edition=='Puting':
                if route<2:
                    require(abs(xy[-1,0]+24158.65)<1 and np.ptp(xy[-30:,0])<1,'lamp no longer reproduced')
                continue
            prompts=[r[-1] for r in rows]
            require(('退到石灯前' in prompts[0])==(route in (2,3)),'wrong side of plinth')
            require(any('回石道去水镜台' in p for p in prompts)==(route!=6),'wrong approach')
            inside=xy[(xy[:,0]>-24000)&(xy[:,0]<-21100)]
            require(len(inside)>120 and np.max(abs(inside[:,1]))<510.,'outside dry path')
            require(-20400<xy[-1,0]<-20100 and '纸偶' in prompts[-1],'failed to reach practice')
            print(route,'max |y| between pools',max(abs(inside[:,1])),'end',xy[-1])
    require(axis[0]==axis[1],'centre route changed')


def practice(root):
    text=read(root,'practice')
    require('-JinCiBaiyiStudy' in text and 'JC_JINGLANG_END frames=1740 pages=2' in text and
            re.findall(r'JC_LESSON learned=(\d+) life=100',text)==['1','3','7','15'] and
            re.findall(r'JC_RUBBING id=1 count=1 new=(\d)',text)==['1','0'],'lesson progress')
    require(re.search(r'JC_SHILU_SEAL i=1141 locked=23 gap=[1-9]\d* .*再靠近',text) and
            re.search(r'JC_SHILU_SEAL i=1155 locked=-1 .*重新锁定',text) and
            'JC_SHILU_SEAL i=1201 locked=23 gap=0 lessons=1 motion=3 aim=23' in text,'failed seal recovery')
    states=re.findall(r'JC_BAIYI_RETRY i=(\d+) rest=(\d) life=100 lessons=(\d+) locked=(-?\d+) '
                      r'warning=([\d.]+) tip=\[([^\]]*)\]',text)
    require([int(s[0]) for s in states]==list(range(1260,1450)),'missing retry steps')
    for i,rest,lessons,lock,wave,tip in states:
        if 1276<=int(i)<1325:
            require((rest,lessons,lock,wave)==('1','3','-1','0.000') and '按 F 继续' in tip,'lost progress')
    require(states[66][1:5]==('0','3','23','2.000') and '闪避' in states[128][-1] and
            states[-1][1:5]==('1','15','-1','0.000') and '试印完成' in states[-1][-1],'retry or dodge')
    print('resume',states[66],'finish',states[-1])


def travel(text):
    require('-JinCiPutingStudy' in text and '-fps=30' in text,'missing traversal')
    rows=re.findall(r'JC_PUTING_RUN step=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) '
                    r'wet=(\d) lock=(-?\d+) pages=(\d) goal=([^\r\n]+)',text)
    require([int(r[0]) for r in rows]==list(range(25,370)),'missing input frames')
    require(all(r[5]==('23' if 307<=int(r[0])<337 else '-1') and r[6]=='0' for r in rows),'lock or pages')
    require('去水镜台' in rows[58-25][-1] and '靠近青衣纸偶' in rows[217-25][-1] and
            '试印' in rows[-1][-1] and rows[58-25][4]=='1' and -20300<float(rows[-1][1])<-20200,'paper route')
    return np.array([[float(x) for x in r[:-1]] for r in rows])


def views(root):
    counts=[]
    for name in ('before','after'):
        text=read(root,name)
        route=travel(text)
        cameras=re.findall(r'JC_ART_CAMERA ([^\r\n]+)',text)
        if name=='before':
            reference=route,cameras
        require(np.allclose(route,reference[0],atol=.05,rtol=0) and len(cameras)==4 and
                cameras==reference[1],'different movement or bank camera')
        shots=re.findall(r'Tracing Screenshot "Bank(\d+)" taken with size: 1400 x 850',text)
        require(tuple(map(int,shots))==SHOTS and 'JC_PUTING_END views=20' in text,'missing shots')
        photos={}
        green={}
        for i in SHOTS:
            with Image.open(root/name/'Saved/Puting'/f'Bank{i}.png') as frame:
                rgb=np.asarray(frame.convert('RGB'),dtype=np.int16)
                require(rgb.shape==(850,1400,3) and rgb.std()>8,'blank frame')
                photos[i]=rgb
                r,g,b=rgb[320:710].transpose(2,0,1)
                green[i]=int(((g>b+23)&(g>r-10)&(g>60)).sum())
        if name=='before':
            base=photos
        counts.append(green)
    for i in (74,86,95,404,436,494,526):
        diff=abs(photos[i]-base[i]).mean(axis=2)>10
        print(i,'green pixels',counts[0][i],counts[1][i],'changed',diff.sum())
        require(counts[1][i]>1.2*counts[0][i] and diff.sum()>(4000 if i<100 else 35000),'missing rushes')
        if i<100:
            require(diff[:,460:940].sum()<800,'centre obstruction')
    require(abs(photos[322]-base[322]).mean()<1,'lock camera changed')


def timing(root,edition='Puting'):
    anchor=None
    for name in ('Base01','New01','New02','Base02'):
        text=read(root,name,edition)
        route=travel(text)
        require('Tracing Screenshot' not in text,'unexpected capture')
        csv,=(root/name/'Saved/Profiling/CSV').glob('Profile*.csv')
        cols,data=read_capture_file(csv,477)
        samples=np.array([[float(row[cols.index(c)]) for c in
                           ('GPUTime','FrameTime','View/PosX','View/PosY','View/PosZ')] for row in data[45:370]])
        require(samples.shape==(325,5) and np.isfinite(samples).all() and samples[:,:2].min()>0,'invalid times')
        if anchor is None:
            anchor=route,samples[:,2:]
        require(np.allclose(route,anchor[0],atol=.05,rtol=0) and
                np.allclose(samples[:,2:],anchor[1],atol=.25,rtol=0),'different camera')
        print(name,'GPU/frame p50 p95 max',np.percentile(samples[:,:2],[50,95,100],axis=0).T.round(3).tolist(),
              'over 28ms',(np.flatnonzero(samples[:,1]>28)+45).tolist())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('mode',choices=('keys','views','timing','practice'))
    args=parser.parse_args()
    {'keys':keys,'views':views,'timing':timing,'practice':practice}[args.mode](args.root)
    print('PASS',args.mode)

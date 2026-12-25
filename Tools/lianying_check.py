"""Verify the pond reflection pair, south gallery braking and west stair drawdown."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

import guosun_check as roof
import zhenye_check as tips
import shupu_check as sedge
from check_playtest import require

SHOTS=(*tips.SHOTS[:3],tuple(sorted((*tips.SHOTS[3],186))),
       tuple(sorted((*tips.SHOTS[4],216,255,267))))
REGIONS={'0_215':(896,486,1202,551),'4_261':(198,358,440,436),'4_039':(744,307,870,375)}


def paths(base,name):
    runs=tips.paths(base,name)
    text=(base/f'{name}.log').read_text(errors='replace')
    require('-JinCiLianyingStudy' in text and 'JC_YINPU_WATER material=MID_M_YingboWake' in text,
            'missing water study or wake')
    old=name=='before'
    for shot,offset,key,forward in (('3',0,'S','W'),('4',30,'D','A')):
        rows={int(r[2])-offset:r[-2] for r in roof.RUN.findall(text) if r[1]==shot}
        prompt=f'松开 {key}  ·  停稳再助跑'
        steps=[k for k,v in rows.items() if prompt==v]
        require(steps==([] if old else list(range(184,191))) and
                f'按 {key} 退回' in rows[183] and f'按住 {forward} 助跑' in rows[191] and
                '现在按空格跳' in rows[233],f'braking window {name} {shot}')
        print(shot,rows[183],rows[186],rows[191])
    return runs


def compare(base):
    a,b=(paths(base,name) for name in ('before','after'))
    require(all(np.allclose(x,y,atol=.06,rtol=0) for x,y in zip(a,b)),'route or camera drift')
    dirs=[base/side/'Saved/Guosun' for side in ('before','after')]
    names=[f'{i}_{n:03}' for i,steps in enumerate(SHOTS) for n in steps]
    for folder in dirs:
        require({f'Xizhen_{k}.png' for k in names}=={p.name for p in folder.glob('*.png')},'shot inventory')
    for key in names:
        pair=[]
        for directory in dirs:
            with Image.open(directory/f'Xizhen_{key}.png') as im:
                require(im.size==(1280,800) and np.asarray(im.convert('L')).std()>8,key)
                pair.append(np.asarray(im.convert('RGB'),np.int16))
        mask=abs(pair[0]-pair[1]).max(axis=2)>10
        print(key,int(mask.sum()),int(mask[54:93,910:1244].sum()))
        if key in REGIONS:
            x,y,u,v=REGIONS[key]
            images=np.asarray(pair)[:,y:v,x:u].astype(float)
            avg=images.mean(axis=(1,2,3))
            delta=abs(images[0]-images[1]).mean()
            print('water',key,*np.round(avg,3),round(delta,3))
            require(delta>1 and abs(avg[0]-avg[1])<5 and mask[:230].sum()<200,
                    'water missing, excessive exposure or changed skyline '+key)
        if key in ('3_186','4_216'):
            require(mask[54:93,910:1244].sum()>300,'missing release prompt')
        if key in ('0_215','4_261'):
            require(mask[465:695,426:595].sum()<100,'changed character or planks')
        if key.startswith('1_'):
            require(mask.sum()<100,'changed dry grove')


def landing(base):
    moves=[]
    levels=[]
    def check(log,old):
        sedge.edition(log,False)
        roof.inspect_west('return',log,cezhi=True)
        require(('-JinCiOldLianying' in log)==old and
                re.findall(r'JC_LIANYING pair=(\d)',log)==([] if old else ['1']) and
                'JC_LANGBAI mesh=SM_Xizhen_0_0 tips=M_Zhenye' in log,'unexpected return variant')
        moves.append(sedge.run(log,False))
        levels.append(re.findall(r'JC_BIWEN_DRAIN step=(\d+) tide=(\S+) phase=(\d+)',log))
    names=sedge.bank.compare(base,check=check,old_guide=False)
    require(np.allclose(*moves,atol=.06,rtol=0) and levels[0]==levels[1] and
            levels[0][0]==('0','125.000','1') and levels[0][-1]==('149','-830.000','3'),
            'changed approach, drawdown or winch')
    names+=[f'Shupu_{i:03}' for i in (107,118,154,183,211,258,344)]
    require(len(names)==len(set(names))==94,'missing view')
    for name,mask in sedge.bank.stone.ground.post.water.named_pairs(base,names):
        print(name,int(mask.sum()))
        if name in ('Biwen_425','Shouyan_297','Shouyan_341','Apron_309'):
            require(mask.sum()<400,'changed drained stair '+name)
        require(mask[55:90,915:1242].sum()<60,'shore cue changed '+name)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('views','timing','keys','landing'))
    args=parser.parse_args()
    if args.mode=='views':
        compare(args.base)
    elif args.mode=='landing':
        landing(args.base)
    elif args.mode=='keys':
        for name in ('keys','drift'):
            paths(args.base,name)
    else:
        for name in ('Base01','New02','New03','Base04'):
            require('-JinCiLianyingStudy' in (args.base/(name+'.log')).read_text(errors='replace'),
                    'wrong material comparison')
        roof.timings(args.base,langbai=True)
    print('PASS',args.mode)

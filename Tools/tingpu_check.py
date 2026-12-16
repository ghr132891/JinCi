"""Compare weed visibility, pond height and camera poses across both captures."""
import argparse
import re
from pathlib import Path
import check_playtest as qa

parser=argparse.ArgumentParser(description=__doc__)
mode=parser.add_mutually_exclusive_group()
mode.add_argument('--gongji',action='store_true')
mode.add_argument('--zesui',action='store_true')
mode.add_argument('--suijing',action='store_true')
mode.add_argument('--qianhen',action='store_true')
mode.add_argument('--fenan',action='store_true')
options=parser.parse_args()
banks=options.fenan
contact=options.qianhen or banks
ranges=options.suijing
flowers,arch=options.zesui or ranges or contact,options.gongji
series='Fenan' if banks else 'Qianhen' if contact else 'Suijing' if ranges else 'Zesui' if flowers else 'Gongji' if arch else 'Tingpu'
tag=series.upper()
base=Path(__file__).resolve().parents[1]/'Saved'/series
records=[]
for side in ('before','after'):
    log=(base/(side+'.log')).read_text(errors='replace')
    qa.require(f'JC_{tag}_END frames=270' in log and 'LogExit: Exiting.' in log,side+' 缺结束标记')
    qa.require(not any(tag in log for tag in ('JC_FAIL','Fatal error:',': Error:','Failed to compile Material')),
               side+' 引擎报告错误')
    qa.require('JC_READY 13 linked pieces' in log and
               'JC_LIGHT region=court sun=9.05 yaw=34.0 csm=13800 ao=68' in log,side+' 机关或日照异常')
    qa.inspect_fengsui(side,log)
    qa.inspect_garden(side,log,('court',),taijing=True)
    qa.inspect_yindeng(side,log)
    qa.inspect_fenting(side,log)
    qa.inspect_zhijin(side,log,hud=[])
    qa.inspect_yurun(side,log)
    qa.inspect_zemai(side,log,contact=banks or (contact and side=='after'))
    qa.inspect_baijie(side,log)
    tops=qa.inspect_tingpu(side,log,enabled=flowers or arch or side=='after',
                          flowers=contact or ranges or (flowers and side=='after'),
                          ranges=contact or (ranges and side=='after'))
    if arch or flowers:
        qa.inspect_gongji(side,log,enabled=flowers or side=='after')
        qa.inspect_yingui(side,log)
        qa.inspect_shixi(side,log)
        qa.inspect_chulan(side,log)
        qa.inspect_lianbo(side,log)
    qa.inspect_grove(side,log)
    qa.inspect_court_shadows(side,log)
    qa.inspect_bank(log,huitan=True,split=banks and side=='after')
    qa.inspect_stairs(side,log)
    views=re.findall(r'JC_ART_CAMERA eye=([^\r\n]+)',log)
    eye=('X=2150.000 Y=-1568.000 Z=-625.000 target=X=1670.000 Y=-1480.000 Z=-654.000 fov=59.0' if arch else
         'X=1970.000 Y=-1830.000 Z=-604.000 target=X=1700.000 Y=-1470.000 Z=-669.000 fov=64.0')
    water='X=2680.000 Y=-2410.000 Z=660.000 target=X=1220.000 Y=-1210.000 Z=-680.000 fov=63.0'
    if flowers:
        eye='X=1925.000 Y=-1792.000 Z=-650.000 target=X=1713.000 Y=-1582.000 Z=-671.000 fov=60.0'
        water='X=2070.000 Y=-1750.000 Z=-399.000 target=X=1690.000 Y=-1555.000 Z=-675.000 fov=51.0'
    if banks:
        water='X=-2370.000 Y=-2625.000 Z=213.500 target=X=-2046.000 Y=-2950.000 Z=171.000 fov=56.0'
    if ranges:
        water='X=2070.000 Y=-1750.000 Z=-399.000 target=X=1690.000 Y=-1555.000 Z=-675.000 fov=72.0'
        dolly=re.findall(r'JC_SUIJING_EYE step=(\d+) eye=X=([-\d.]+) Y=([-\d.]+) Z=([-\d.]+)',log)
        qa.require(len(dolly)==90,side+' 拉远采样缺帧')
        for j,(step,x,y,z) in enumerate(dolly):
            expected=(2070+610*j/89,-1750-660*j/89,-399+3569*j/89)
            qa.require(int(step)==j and all(abs(float(a)-b)<.01 for a,b in zip((x,y,z),expected)),
                       f'{side} 拉远位置异常 {j}')
    qa.require(views==[eye,water],
               side+' 阶脚或俯视机位异常')
    rows=re.findall(rf'JC_{tag}_VIEW frame=(\d+) shot=(\d) tide=([-\d.]+) yaw=([-\d.]+) material=([-\d.]+)',log)
    qa.require(len(rows)==270,side+' 复拍缺帧')
    visible=re.findall(rf'JC_{tag}_SHOW frame=(\d+) mask=(\d+)',log)
    qa.require(len(visible)==270,side+' 缺少水草可见性读数')
    poses=[]
    for i,(at,shot,tide,yaw,material) in enumerate(rows):
        f=(i%90)/89
        t=(f if banks else .68+.32*f) if i>=180 and not ranges else 1.
        level=125-955*t*t*(3-2*t)
        angle=128+22*f*f*(3-2*f) if i<90 else 150
        value=level
        expected=sum(1<<k for k,top in enumerate(tops) if top>=level)
        qa.require(visible[i]==(str(i),str(expected)),f'{side} 水草显隐异常 {i}')
        qa.require(int(at)==i and int(shot)==i//90 and abs(float(tide)-level)<.01
                   and abs(float(yaw)-angle)<.01 and abs(float(material)-value)<.01,
                   f'{side} 机位、水位或池底材质异常 {i}')
        poses.append((at,shot,tide,yaw))
    records.append((views,poses))
    qa.PROOF=base/side
    start=(qa.PROOF/'started').stat().st_mtime_ns
    frames={qa.inspect_frame(f'{series}_{i:04d}',start,(1280,800)) for i in range(270)}
    qa.require(len(frames)==270,side+' 画面重复')
    print(side,'270 frames, weeds, tide and camera')
qa.require(records[0]==records[1],'两组机位或水位不同')

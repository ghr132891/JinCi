"""Compare live bed material, pond height and camera poses across both captures."""
import re
from pathlib import Path
import check_playtest as qa

base=Path(__file__).resolve().parents[1]/'Saved/Zemai'
records=[]
for side in ('before','after'):
    log=(base/(side+'.log')).read_text(errors='replace')
    qa.require('JC_ZEMAI_END frames=270' in log and 'LogExit: Exiting.' in log,side+' 缺结束标记')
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
    qa.inspect_zemai(side,log,enabled=side=='after')
    qa.inspect_grove(side,log)
    qa.inspect_court_shadows(side,log)
    qa.inspect_bank(log,huitan=True)
    qa.inspect_stairs(side,log)
    views=re.findall(r'JC_ART_CAMERA eye=([^\r\n]+)',log)
    qa.require(views==['X=980.000 Y=-1050.000 Z=-569.000 target=X=52.000 Y=15.000 Z=-672.000 fov=72.0',
                       'X=2680.000 Y=-2410.000 Z=660.000 target=X=1220.000 Y=-1210.000 Z=-680.000 fov=63.0'],
               side+' 桥下或白阶机位异常')
    rows=re.findall(r'JC_ZEMAI_VIEW frame=(\d+) shot=(\d) tide=([-\d.]+) yaw=([-\d.]+) material=([-\d.]+)',log)
    qa.require(len(rows)==270,side+' 复拍缺帧')
    poses=[]
    for i,(at,shot,tide,yaw,material) in enumerate(rows):
        f=(i%90)/89
        t=.68+.32*f if i>=180 else 1.
        level=125-955*t*t*(3-2*t)
        angle=128+22*f*f*(3-2*f) if i<90 else 150
        value=level if side=='after' else -9999
        qa.require(int(at)==i and int(shot)==i//90 and abs(float(tide)-level)<.01
                   and abs(float(yaw)-angle)<.01 and abs(float(material)-value)<.01,
                   f'{side} 机位、水位或池底材质异常 {i}')
        poses.append((at,shot,tide,yaw))
    records.append((views,poses))
    qa.PROOF=base/side
    start=(qa.PROOF/'started').stat().st_mtime_ns
    frames={qa.inspect_frame(f'Zemai_{i:04d}',start,(1280,800)) for i in range(270)}
    qa.require(len(frames)==270,side+' 画面重复')
    print(side,'270 frames, bed, tide and camera')
qa.require(records[0]==records[1],'两组机位或水位不同')

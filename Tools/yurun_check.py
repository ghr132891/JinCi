"""Compare live bridge material, pond height and camera poses across both captures."""
import re
from pathlib import Path
import check_playtest as qa

base=Path(__file__).resolve().parents[1]/'Saved/Yurun'
records=[]
for side in ('before','after'):
    log=(base/(side+'.log')).read_text(errors='replace')
    qa.require('JC_YURUN_END frames=270' in log and 'LogExit: Exiting.' in log,side+' 缺结束标记')
    qa.require(not any(tag in log for tag in ('JC_FAIL','Fatal error:',': Error:','Failed to compile Material')),
               side+' 引擎报告错误')
    qa.require('JC_READY 13 linked pieces' in log and
               'JC_LIGHT region=court sun=9.05 yaw=34.0 csm=13800 ao=68' in log,side+' 机关或日照异常')
    qa.inspect_fengsui(side,log)
    qa.inspect_garden(side,log,('court',),taijing=True)
    qa.inspect_yindeng(side,log)
    qa.inspect_fenting(side,log)
    qa.inspect_zhijin(side,log,hud=[0])
    qa.inspect_yurun(side,log,enabled=side=='after')
    qa.inspect_grove(side,log)
    qa.inspect_court_shadows(side,log)
    qa.inspect_bank(log,huitan=True)
    qa.inspect_stairs(side,log)
    views=re.findall(r'JC_ART_CAMERA eye=([^\r\n]+)',log)
    qa.require(views==['X=617.000 Y=-182.000 Z=118.000 target=X=1152.000 Y=23.000 Z=0.000 fov=62.0',
                       'X=-1213.000 Y=-1220.000 Z=260.000 target=X=-1110.000 Y=-268.000 Z=-331.000 fov=59.0'],
               side+' 石板或桥墩机位异常')
    rows=re.findall(r'JC_YURUN_VIEW frame=(\d+) shot=(\d) tide=([-\d.]+) material=([-\d.]+)',log)
    qa.require(len(rows)==270,side+' 复拍缺帧')
    poses=[]
    for i,(at,shot,tide,material) in enumerate(rows):
        t=(i%90)/89 if i>=180 else 1
        level=125-955*t*t*(3-2*t)
        value=level if side=='after' else -9999
        qa.require(int(at)==i and int(shot)==i//90 and abs(float(tide)-level)<.01
                   and abs(float(material)-value)<.01,f'{side} 机位、水位或石材读数异常 {i}')
        poses.append((at,shot,tide))
    records.append((views,poses))
    qa.PROOF=base/side
    start=(qa.PROOF/'started').stat().st_mtime_ns
    frames={qa.inspect_frame(f'Yurun_{i:04d}',start,(1280,800)) for i in range(270)}
    qa.require(len(frames)==270,side+' 画面重复')
    print(side,'270 frames, paving, tide and stone')
qa.require(records[0]==records[1],'两组机位或水位不同')

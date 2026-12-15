"""Check matching cameras and complete courtyard meshes across the two runs."""
import re
from pathlib import Path
import check_playtest as qa

base=Path(__file__).resolve().parents[1]/'Saved/Fenting'
records=[]
for side in ('before','after'):
    log=(base/(side+'.log')).read_text(errors='replace')
    qa.require('JC_FENTING_END frames=270' in log and 'LogExit: Exiting.' in log,side+' 缺结束标记')
    qa.require(not any(tag in log for tag in ('JC_FAIL','Fatal error:',': Error:','Failed to compile Material')),
               side+' 引擎报告错误')
    qa.require('JC_READY 13 linked pieces' in log and
               'JC_LIGHT region=court sun=9.05 yaw=34.0 csm=13800 ao=68' in log,side+' 机关或日照异常')
    qa.inspect_fengsui(side,log)
    qa.inspect_garden(side,log,('court',),taijing=True)
    qa.inspect_yindeng(side,log)
    qa.inspect_fenting(side,log,enabled=side=='after')
    qa.inspect_grove(side,log)
    qa.inspect_court_shadows(side,log)
    qa.inspect_bank(log,huitan=True)
    qa.inspect_stairs(side,log)
    views=re.findall(r'JC_ART_CAMERA eye=([^\r\n]+)',log)
    qa.require(views==[
        'X=-3380.000 Y=-1240.000 Z=321.000 target=X=-3950.000 Y=-1380.000 Z=183.000 fov=68.0',
        'X=2300.000 Y=3190.000 Z=404.000 target=X=2480.000 Y=4190.000 Z=220.000 fov=68.0'],
        side+' 移动机位起点异常')
    rows=re.findall(r'JC_FENTING_VIEW frame=(\d+) shot=(\d) view=X=([-\d.]+) Y=([-\d.]+) Z=([-\d.]+)',log)
    qa.require(len(rows)==270,side+' 复拍缺帧')
    for i,(at,shot,x,y,z) in enumerate(rows):
        t=(i%90)/89
        t=t*t*(3-2*t)
        target=((-4200,0,502.15),(-3380,-1240-760*t,321),(2300+1330*t,3190,404))[i//90]
        qa.require(int(at)==i and int(shot)==i//90 and
                   all(abs(float(a)-b)<.01 for a,b in zip((x,y,z),target)),f'{side} 机位异常 {i}')
    records.append((views,rows))
    qa.PROOF=base/side
    start=(qa.PROOF/'started').stat().st_mtime_ns
    frames={qa.inspect_frame(f'Fenting_{i:04d}',start,(1280,800)) for i in range(270)}
    qa.require(len(frames)==270,side+' 画面重复')
    print(side,'270 frames, entrance, west beds and gallery')
qa.require(records[0]==records[1],'两组机位或角色位置不同')

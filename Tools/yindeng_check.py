"""Check the descent, exposed courtyard and stone lamps from matching viewpoints."""
import re
from pathlib import Path
import check_playtest as qa

base=Path(__file__).resolve().parents[1]/'Saved/Yindeng'
records=[]
for side in ('before','after'):
    log=(base/(side+'.log')).read_text(errors='replace')
    qa.require('JC_YINDENG_END frames=270' in log and 'LogExit: Exiting.' in log,side+' 缺结束标记')
    qa.require(not any(tag in log for tag in ('JC_FAIL','Fatal error:',': Error:','Failed to compile Material')),
               side+' 引擎报告错误')
    qa.require('JC_READY 13 linked pieces' in log and
               'JC_LIGHT region=court sun=9.05 yaw=34.0 csm=13800 ao=68' in log,side+' 机关或日照异常')
    qa.inspect_fengsui(side,log)
    qa.inspect_garden(side,log,('court',),taijing=True)
    qa.inspect_yindeng(side,log,enabled=side=='after')
    qa.inspect_grove(side,log)
    qa.inspect_court_shadows(side,log)
    qa.inspect_bank(log,huitan=True)
    qa.inspect_stairs(side,log)
    views=re.findall(r'JC_ART_CAMERA eye=([^\r\n]+)',log)
    qa.require(views==['X=143.000 Y=-2090.000 Z=-174.000 target=X=-48.000 Y=-2910.000 Z=-512.000 fov=67.0'],
               side+' 石阶近景机位异常')
    rows=re.findall(r'JC_YINDENG_VIEW frame=(\d+) shot=(\d) open=(\d) depth=(\d) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+)',log)
    qa.require(len(rows)==270,side+' 复拍缺帧')
    for i,(at,shot,gate,depth,x,y,z) in enumerate(rows):
        qa.require(int(at)==i and int(shot)==i//90 and gate=='1' and depth=='0',
                   f'{side} 第 {i} 帧水宫入口未开放或提前切换到地下')
    records.append((views,rows))
    qa.PROOF=base/side
    start=(qa.PROOF/'started').stat().st_mtime_ns
    frames={qa.inspect_frame(f'Yindeng_{i:04d}',start,(1280,800)) for i in range(270)}
    qa.require(len(frames)==270,side+' 画面重复')
    print(side,'270 frames, gate open throughout')
qa.require(records[0]==records[1],'两组石阶机位、角色位置或交互状态不同')

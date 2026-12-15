"""Check the bridge, branch state and the turn from the stair to the wind eye."""
import re
from pathlib import Path
import check_playtest as qa

base=Path(__file__).resolve().parents[1]/'Saved/Zhijin'
records=[]
for side in ('before','after'):
    log=(base/(side+'.log')).read_text(errors='replace')
    qa.require('JC_ZHIJIN_END frames=270' in log and 'LogExit: Exiting.' in log,side+' 缺结束标记')
    qa.require(not any(tag in log for tag in ('JC_FAIL','Fatal error:',': Error:','Failed to compile Material')),
               side+' 引擎报告错误')
    qa.require('JC_READY 13 linked pieces' in log and
               'JC_LIGHT region=court sun=9.05 yaw=34.0 csm=13800 ao=68' in log,side+' 机关或日照异常')
    qa.inspect_fengsui(side,log)
    qa.inspect_garden(side,log,('court',),taijing=True)
    qa.inspect_yindeng(side,log)
    qa.inspect_fenting(side,log)
    qa.inspect_zhijin(side,log,enabled=side=='after',hud=[0,1] if side=='after' else [])
    qa.inspect_grove(side,log)
    qa.inspect_court_shadows(side,log)
    qa.inspect_bank(log,huitan=True)
    qa.inspect_stairs(side,log)
    views=re.findall(r'JC_ART_CAMERA eye=([^\r\n]+)',log)
    qa.require(views==['X=-582.000 Y=-34.000 Z=1450.000 target=X=64.000 Y=0.000 Z=0.000 fov=56.0'],
               side+' 桥心俯视机位异常')
    rows=re.findall(r'JC_ZHIJIN_VIEW frame=(\d+) shot=(\d) mask=(\d) visible=(\d) yaw=([-\d.]+)',log)
    qa.require(len(rows)==270,side+' 复拍缺帧')
    poses=[]
    for i,(at,shot,mask,visible,yaw) in enumerate(rows):
        t=(i%90)/89
        angle=(0,-90+180*t*t*(3-2*t),90)[i//90]
        qa.require(int(at)==i and int(shot)==i//90 and int(mask)==(0,1,3)[i//90]
                   and int(visible)==int(side=='after') and abs(float(yaw)-angle)<.01,
                   f'{side} 桥心机位、支路或可见性异常 {i}')
        poses.append((at,shot,mask,yaw))
    records.append((views,poses))
    qa.PROOF=base/side
    start=(qa.PROOF/'started').stat().st_mtime_ns
    frames={qa.inspect_frame(f'Zhijin_{i:04d}',start,(1280,800)) for i in range(270)}
    qa.require(len(frames)==270,side+' 画面重复')
    print(side,'270 frames, fork, return and seals')
qa.require(records[0]==records[1],'两组机位或角色位置不同')

"""Check fixed-clock water range replays and both sides of the transition."""
from pathlib import Path
import re
import check_playtest as qa

root=Path(__file__).resolve().parents[1]/'Saved/Yuanjie'
poses=[]
for side in ('before','after'):
    enabled=side=='after'
    log=(root/(side+'.log')).read_text(errors='replace')
    qa.require('JC_YUANJIE_END frames=270' in log and 'LogExit: Exiting.' in log,side+' 缺少结束标记')
    qa.require(not any(tag in log for tag in ('JC_FAIL','Fatal error:',': Error:','Failed to compile Material')),
               side+' 运行异常')
    qa.require('JC_LIGHT region=court sun=9.05 yaw=34.0 csm=13800 ao=68' in log,side+' 日照不一致')
    qa.inspect_bank(log,huitan=True)
    qa.inspect_stairs(side,log)
    qa.inspect_grove(side,log)
    qa.inspect_court_shadows(side,log)
    views=re.findall(r'JC_ART_CAMERA eye=([^\r\n]+)',log)
    qa.require(len(views)==2 and 'X=-1250.000 Y=-653.000 Z=835.000' in views[0]
               and 'X=2660.000 Y=375.000 Z=452.000' in views[1],side+' 机位异常')
    poses.append(views)
    rows=re.findall(r'JC_YUANJIE_VIEW frame=(\d+) far=([01])',log)
    qa.require([int(f) for f,_ in rows]==list(range(270)),side+' 复拍缺帧')
    changes=[int(f) for f,lod in rows if int(f) and rows[int(f)-1][1]!=lod]
    # View is logged in TakeProof, before Pose refreshes the surfaces for that frame.
    events=re.findall(r'JC_YUANJIE far=([01]) material=(\S+) wake=([01])',log)
    if enabled:
        qa.require(rows[0][1]=='1' and len(changes)==2 and 74<=changes[0]<=82 and 240<=changes[1]<=248,
                   '远近切换迟滞或方向异常')
        qa.require(len(events)==3 and events[0]==events[2]==('1','M_YuanjieSteps','0')
                   and events[1][0]=='0' and events[1][1].startswith('MID_M_HuitanSteps_') and events[1][2]=='0',
                   '远近水面绑定异常')
    else:
        qa.require(not events and not changes and rows[0][1]=='0','旧版应保持折射')
    qa.PROOF=root/side
    start=(qa.PROOF/'started').stat().st_mtime_ns
    hashes={qa.inspect_frame(f'Yuanjie_{i:04d}',start,(1280,800)) for i in range(270)}
    qa.require(len(hashes)==270,side+' 重复画面')
    print(side,'frames',len(rows),'range changes',changes)
qa.require(poses[0]==poses[1],'复拍机位不一致')

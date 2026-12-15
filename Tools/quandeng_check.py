"""Check lamp and garden passes, frame freshness and equal before/after framing."""
from pathlib import Path
import re
import check_playtest as qa

base=Path(__file__).resolve().parents[1]/'Saved/Quandeng'
views='Gate Paper Roof Plinth Shadow Threshold Rubbing Canal Stage North Cups Road'.split()
angles={}
for side in ('before','after','reel'):
    text=(base/(side+'.log')).read_text(errors='replace')
    current=side!='before'
    reel=side=='reel'
    expected=3 if reel else len(views)
    qa.require(f'JC_QUANDENG_PROOF old={int(not current)} reel={int(reel)} views={expected}' in text,side+' 缺采集结束标记')
    qa.require('JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=14600 ao=68' in text,side+' 光照不符')
    qa.inspect_garden(side,text,('walk',),puying=True,qiuzhi=True,yeju=True)
    qa.inspect_grass(side,text,puying=True,yeju=True)
    qa.inspect_springs(side,text,edition='Qiuying')
    qa.inspect_lamps(side,text,legacy=not current)
    qa.inspect_roofs(side,text)
    moving=590913
    qa.require(f'JC_QINGLU_CHECK moving={moving} moss=25668 invalid=0' in text,side+' 存在退化面或风动数据异常')
    qa.require('JC_YEJU_CHECK roots=708 petals=107380' in text,side+' 花柄或根部异常')
    angles[side]=re.findall(r'JC_ART_CAMERA eye=([^\r\n]+)',text)
    qa.require(len(angles[side])==expected,side+' 镜头数量不符')
    qa.PROOF=base/side
    start=(qa.PROOF/'started').stat().st_mtime_ns
    names=[f'Quandeng_{i:04d}' for i in range(270)] if reel else ['Play']+views
    hashes={qa.inspect_frame(name,start,(1280,800)) for name in names}
    qa.require(len(hashes)==len(names),side+' 画面重复')
qa.require(angles['after']==angles['before'],'新旧机位不一致')
qa.require(angles['reel']==[angles['after'][views.index(s)] for s in ('Gate','Paper','Cups')],'短片机位不符')
print('Quandeng: 13 pairs, 51 lamps, 51 shadow proxies, 270 frames')

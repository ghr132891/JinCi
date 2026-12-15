"""Same camera, sun, geometry, resolution and tides. Only the casters change."""
from pathlib import Path
import re
import check_playtest as qa

base = Path(__file__).resolve().parents[1]/'Saved/Xianjing'
views = 'Play Entry Threshold Ridge Water Hall Carving Skirt Tiles North NorthFoot South SouthFoot Back'.split()
angles = {}
for side in ('before','after'):
    text = (base/(side+'.log')).read_text(errors='replace')
    old = side=='before'
    qa.require(f'JC_XIANJING_PROOF views={len(views)} casters={0 if old else 5}' in text,side+' 缺结束标记')
    qa.require('JC_LIGHT region=court sun=9.05 yaw=34.0 csm=13800 ao=68' in text,side+' 日照预设变化')
    qa.inspect_bank(text)
    qa.inspect_court_shadows(side,text,legacy=old)
    angles[side] = re.findall(r'JC_ART_CAMERA eye=([^\r\n]+)',text)
    qa.require(len(angles[side])==len(views)-1,side+' 缺镜头')
    qa.PROOF = base/side
    start = (qa.PROOF/'started').stat().st_mtime_ns
    hashes = {qa.inspect_frame(name,start,(1280,800)) for name in views}
    qa.require(len(hashes)==len(views),side+' 重复画面')
qa.require(angles['before']==angles['after'],'新旧机位不一致')
print('Xianjing: 14 pairs, 5 hidden noncolliding casters, matching sun and cameras')

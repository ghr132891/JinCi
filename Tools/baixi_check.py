"""Validate the actual mapped assets, shadow pairs and matched court cameras."""
from pathlib import Path
import re
import check_playtest as qa

base=Path(__file__).resolve().parents[1]/'Saved/Baixi'
views='Play Ridge Water Hall Tiles North South Walk Fork Needles Fan Top Floor Gate West'.split()
angles={}
for side in ('before','after','reel'):
    text=(base/(side+'.log')).read_text(errors='replace')
    old=side=='before'
    film=side=='reel'
    count=270 if film else len(views)
    qa.require(f'JC_BAIXI_PROOF frames={count} casters={0 if old else 6}' in text,side+' 无结束标记')
    qa.require('JC_LIGHT region=court sun=9.05 yaw=34.0 csm=13800 ao=68' in text,side+' 日照变化')
    qa.inspect_grove(side,text,legacy=old)
    qa.inspect_court_shadows(side,text)
    qa.inspect_bank(text)
    angles[side]=re.findall(r'JC_ART_CAMERA eye=([^\r\n]+)',text)
    qa.require(len(angles[side])==(3 if film else len(views)-1),side+' 机位数量异常')
    qa.PROOF=base/side
    start=(qa.PROOF/'started').stat().st_mtime_ns
    shots=[f'Baixi_{i:04d}' for i in range(count)] if film else views
    hashes={qa.inspect_frame(name,start,(1280,800)) for name in shots}
    qa.require(len(hashes)==count,side+' 重复画面')
qa.require(angles['before']==angles['after'],'机位不一致')
qa.require(angles['reel']==[angles['after'][views.index(v)-1] for v in ('Needles','Tiles','Walk')],
           '短片机位异常')
print('Baixi: 15 pairs, 6 canopy and shadow tiles, 270 frames')

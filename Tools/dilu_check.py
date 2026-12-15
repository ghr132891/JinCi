"""Verify the game actually used the new pool and switched off the distant beads."""
from pathlib import Path
import re
import check_playtest as qa

base = Path(__file__).resolve().parents[1]/'Saved/Dilu'
views = 'Bead Rings Arcade Path Lily Rushes Glint Wide BankFull BankHalf BankDry'.split()
angles = {}
for side in ('before','after','reel'):
    text = (base/(side+'.log')).read_text(errors='replace')
    current = side!='before'
    reel = side=='reel'
    shots = ['Bead','Rings','Arcade','BankFull'] if reel else views
    count = 360 if reel else len(views)
    qa.require(f'JC_QINGBO_END shots={count}' in text,side+' 缺采集结束标记')
    qa.require('JC_LIGHT region=court sun=9.05 yaw=34.0 csm=13800 ao=68' in text,side+' 日照预设异常')
    if current:
        qa.inspect_bank(text)
    else:
        qa.require('JC_DILU ' not in text and qa.POND.replace('DiluWater','TaitingWater') in text
                   and qa.BANK in text and qa.FAR_BANK in text,'对照组没有使用苔汀水面')
    events = re.findall(r'JC_DILU_VIEW (\w+) visible=(\d) time=([\d.]+)',text)
    tide = re.findall(r'JC_QINGBO_VIEW (\w+) frame=\d+ tide=(-?[\d.]+)',text)
    expected = [name for name in shots for _ in range(2 if reel else 1)]
    qa.require([name for name,*_ in events]==expected==[name for name,_ in tide],side+' 镜头顺序异常')
    for i, (name,flag,_) in enumerate(events):
        level = -830. if i==len(events)-1 else -352.5 if name=='BankHalf' else 125.
        visible = current and name!='Wide' and level>-665.
        qa.require(float(tide[i][1])==level and int(flag)==int(visible),side+' '+name+' 水位或水珠显隐异常')
    angles[side] = re.findall(r'JC_ART_CAMERA eye=([^\r\n]+)',text)
    qa.require(len(angles[side])==len(shots),side+' 缺镜头')
    qa.PROOF = base/side
    start = (qa.PROOF/'started').stat().st_mtime_ns
    names = [f'Dilu_{i:04d}' for i in range(count)] if reel else ['JinCi_'+s for s in shots]
    hashes = {qa.inspect_frame(name,start,(1280,800)) for name in names}
    qa.require(len(hashes)==len(names),side+' 画面重复')
qa.require(angles['after']==angles['before'],'新旧机位不一致')
qa.require(angles['reel']==[angles['after'][views.index(s)] for s in shots],'短片机位不符')
print('Dilu: 11 matched pairs, full / partial / dry, distant culling, 360 frames')

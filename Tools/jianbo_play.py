"""Compare two complete, HUD-on UE proof runs for the water-stage lesson."""
import base64
import json
import struct
import sys
from pathlib import Path

saved = Path(__file__).resolve().parents[1] / 'Saved'
sources = [Path(arg) for arg in sys.argv[1:]] or [saved/'Jianbo/previous', saved/'DetailProof']
assert len(sources) == 2, 'Pass the baseline and current proof directories, in that order'
shots = ['WaterStage', 'Paper']
pairs = [[], []]
for side, folder in enumerate(sources):
    log = (folder / 'proof.txt').read_text(errors='replace')
    assert 'JC_QIYE leaves=1148 seams=36' in log and 'LogExit: Exiting.' in log
    assert ('JC_JIANBO material=M_JianboWater size=796x1008 collision=0' in log) == bool(side)
    for i, shot in enumerate(shots):
        assert f'Tracing Screenshot "JinCi_{shot}" taken with size: 1400 x 850' in log
        raw = (folder / f'JinCi_{shot}.png').read_bytes()
        assert raw.startswith(b'\x89PNG') and struct.unpack('>II',raw[16:24]) == (1400,850)
        pairs[i].append('data:image/png;base64,' + base64.b64encode(raw).decode('ascii'))
assert all(a != b for a,b in pairs)

page = """<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>晋水崇影 · 水镜台游玩对照</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#101c1e;color:#eadfc1;font:15px/1.6 system-ui,sans-serif}
main{width:min(96vw,1400px);margin:2vh auto 4vh}header,nav,footer{display:flex;align-items:center;gap:.65em;flex-wrap:wrap}
header{justify-content:space-between;border-bottom:1px solid #73644b;padding-bottom:.7em}
h1{font:600 clamp(20px,3vw,32px) serif;letter-spacing:.09em;margin:0}
small,footer{color:#a4bbb4;font-size:13px}button{font:inherit;cursor:pointer;color:inherit;border:1px solid #657270;background:none;padding:.3em .85em;border-radius:3px}
button[aria-pressed=true]{background:#ebce8c;color:#131f21;border-color:#ebce8c}
figure{margin:1em 0 .6em;position:relative;aspect-ratio:1400/850;overflow:hidden;--split:50%}
img{position:absolute;width:100%;inset:0;pointer-events:none}
#old{clip-path:inset(0 calc(100% - var(--split)) 0 0)}
#cut{position:absolute;left:var(--split);height:100%;border-left:2px solid #ffe4a0;pointer-events:none}
#cut::after{content:'◂　▸';position:absolute;top:50%;left:-1px;transform:translate(-50%,-50%);width:52px;line-height:36px;text-align:center;border:1px solid #ffe4a0;border-radius:24px;background:#0b181bcf}
input{cursor:ew-resize;position:absolute;inset:0;margin:0;width:100%;height:100%;opacity:0;touch-action:pan-y}
figure:focus-within{outline:2px solid #8edaca}footer{justify-content:space-between}b{color:#eed291}
@media(max-width:650px){footer span{order:3;flex-basis:100%;text-align:center}}
</style>
<main><header><div><small>晋水崇影　／　UE 5.9　·　1400 × 850</small><h1>水镜台 · 游玩对照</h1></div>
<nav><button type="button">走近戏台</button><button type="button">锁定纸偶</button></nav></header>
<figure><img id="current" alt="鉴波版"><img id="old" alt="栖叶版"><div id="cut"></div>
<input type="range" aria-label="栖叶画面宽度百分比" value="50" min="0" max="100"></figure>
<footer><b>左　栖叶 1.63</b><span>拖动分界线，或聚焦画面后按左右键</span><b>右　鉴波 1.64</b></footer>
<p aria-live="polite"></p></main>
<script>
const pairs=PAIRS;
const buttons=[...document.querySelectorAll('button')], slider=document.querySelector('input');
function split(){document.querySelector('figure').style.setProperty('--split',slider.value+'%')}
function show(i){
  document.querySelector('#old').src=pairs[i][0];
  document.querySelector('#current').src=pairs[i][1];
  buttons.forEach((b,k)=>b.setAttribute('aria-pressed',k===i));
  document.querySelector('p').textContent=i?'观察青色回响圈、金色内环和水面柱影。倒影采用静态环境采样，未包含角色和纸偶。':'沿石道看水面两端的柱影与天空反光，检查纸偶和金环的轮廓。';
}
buttons.forEach((b,i)=>b.onclick=()=>show(i));
slider.oninput=split;
split();show(1);
</script></html>"""
out = saved/'ArtReview/JinCi-Jianbo-Play-1.64.html'
out.parent.mkdir(exist_ok=True)
out.write_text(page.replace('PAIRS',json.dumps(pairs)),encoding='utf-8')
print(out)

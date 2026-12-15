#!/usr/bin/env node
// From the project root: node Tools/qingbo_compare.mjs --start=Flowers --focus=Flowers,Cypress,Glint [--check]
// Requires sharp. --check also uses Playwright and leaves browser proofs in Saved/Qingbo/page.
import { createRequire } from 'node:module';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { homedir } from 'node:os';
import { existsSync } from 'node:fs';
import { readFile, writeFile, mkdir, rename, rm } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import assert from 'node:assert/strict';

const root = dirname(dirname(fileURLToPath(import.meta.url)));
const review = join(root, 'Saved/ArtReview');
const temporary = join(root, 'Saved/Qingbo/page');
const output = join(review, 'JinCi-Qingbo-1.51.html');
const require = createRequire(import.meta.url);
function dependency(name) {
  const runtime = join(homedir(), '.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
  return require(require.resolve(name, { paths: [root, runtime] }));
}
const sharp = dependency('sharp');

// The gallery has an editorial order independent of the UE capture sequence.
const shots = [
  ['Flowers', '阶前花丛', '近景', '沿石阶下的花丛看枝叶轮廓与铺地落叶。'],
  ['Fern', '枝叶与花', '近景', '查看前景白花、叶面和低处细叶的形状。'],
  ['Pool', '池畔', '中景', '对照池边密生的草叶、穗尖与后方水纹。'],
  ['Cypress', '树下', '中景', '从树根旁的草丛看到枝梢，留意树冠的疏密和透光处。'],
  ['Avenue', '南院池柏', '中景', '沿树干向上看侧枝如何分叉，再看叶簇之间透出的天空。'],
  ['North', '北侧庭园', '远景', '对照台阶右侧的树干走向与树冠轮廓。'],
  ['South', '南侧庭园', '远景', '拖过水池两侧的古柏，比较树冠透光和树干轮廓。'],
  ['CourtBed', '庭中花圃', '近景', '查看花木的间距和植株根部与地面的衔接。'],
  ['Lily', '睡莲', '近景', '留意浮叶边缘、水面和花瓣之间的明暗关系。'],
  ['Rushes', '水草', '近景', '查看叶尖、细茎和水线交会处。'],
  ['Glint', '波光', '水面', '对照水上亮斑、倒影和岸线的清晰度。'],
  ['BankFull', '满水', '水岸', '沿岸线观察水面与石岸、草丛的交界。'],
  ['BankHalf', '退水中', '水岸', '看水位降到一半时，石壁和砖缝的倒影如何随波纹变化。'],
  ['BankDry', '退水后', '水岸', '查看退水后露出的石壁、砖缝与垂下的草叶。'],
  ['Wide', '庭院全景', '全景', '隔水望向殿前，对照岸边树影和水中的倒影。'],
].map(([id, title, group, note]) => ({ id, title, group, note }));
const ids = shots.map(s => s.id);
const W = 1600, H = 1000;
const options = { start: ids[0], focus: ['Flowers', 'Cypress', 'Glint'], check: false };
for (const arg of process.argv.slice(2)) {
  if (arg === '--check') options.check = true;
  else if (arg.startsWith('--start=')) options.start = arg.slice(8);
  else if (arg.startsWith('--focus=')) options.focus = [...new Set(arg.slice(8).split(',').filter(Boolean))];
  else throw Error('未知选项 ' + arg);
}
for (const id of [options.start, ...options.focus]) assert(ids.includes(id), '未知机位 ' + id);
const digest = bytes => createHash('sha256').update(bytes).digest('hex');
const source = (side, name) => join(review, '1.51', side, name);
async function cameraLog(side) {
  const log = await readFile(source(side, 'scene.txt'), 'utf8');
  const tree = side === 'before' ? 'SM_Cypress' : 'SM_QingboCypress';
  const water = side === 'before' ? 'M_TingyingWater' : 'M_QingboWater';
  assert(log.includes('JC_QINGBO_TREES model=' + tree) && log.includes('JC_YUZHAO meshes=5 water=' + water + ' '), side + ' 树木或水材质不符');
  assert(log.includes('LogExit: Exiting.'), side + ' 采集尚未正常退出');
  const tide = { BankFull: 125, BankHalf: -352.5, BankDry: -830 };
  const map = new Map();
  let camera, view;
  // Read by shot name. Approach loading and frame timing may vary between runs.
  for (const line of log.split(/\r?\n/)) {
    const angle = line.match(/JC_ART_CAMERA eye=(X=.*?) target=(X=.*?) fov=([\d.]+)/);
    if (angle) camera = { eye: angle[1], target: angle[2], fov: Number(angle[3]) };
    const marker = line.match(/JC_QINGBO_VIEW (\w+) frame=(\d+) tide=(-?[\d.]+)/);
    if (marker) {
      assert(camera && !view && marker[2] === '0', side + ' 的静帧记录异常 ' + marker[1]);
      if (Object.hasOwn(tide, marker[1])) assert.equal(Number(marker[3]), tide[marker[1]], side + ' 水位不符 ' + marker[1]);
      view = { id: marker[1], camera };
    }
    const snap = line.match(/Tracing Screenshot "JinCi_(\w+)" taken with size:\s*(\d+)\s*x\s*(\d+)/);
    if (!snap || !ids.includes(snap[1])) continue;
    const id = snap[1];
    assert(!map.has(id) && id === view?.id, side + ' 的截图与相机不匹配 ' + id);
    assert(+snap[2] === W && +snap[3] === H, side + ' 的截图分辨率异常 ' + id);
    map.set(id, view.camera);
    camera = view = null;
  }
  assert.equal(map.size, ids.length, side + ' 的有效截图数量不足');
  assert(/\bJC_QINGBO_END shots=15\b/.test(log), side + ' 缺少完整采集结束标记');
  const command = log.match(/LogInit: Command Line:\s*(.*)/i)?.[1];
  if (command && /-JinCiQingboStudy\b/i.test(command))
    assert.equal(/-JinCiOldQingbo\b/i.test(command), side === 'before', side + ' 的版本参数不符');
  return map;
}

async function picture(side, id) {
  const original = await readFile(source(side, 'JinCi_' + id + '.png'));
  const meta = await sharp(original).metadata();
  assert(meta.format === 'png' && meta.width === W && meta.height === H, side + '/' + id + ' 图片格式或尺寸不符');
  const pixels = await sharp(original).ensureAlpha().raw().toBuffer();
  const webp = await sharp(original).webp({ lossless: true, effort: 3 }).toBuffer();
  // Keep original PNG when invisible RGB or a color conversion prevents an exact round trip.
  const exact = webp.length < original.length && (await sharp(webp).ensureAlpha().raw().toBuffer()).equals(pixels);
  return {
    hash: digest(pixels),
    uri: 'data:image/' + (exact ? 'webp' : 'png') + ';base64,' + (exact ? webp : original).toString('base64'),
    thumbnail: side === 'after' ? 'data:image/webp;base64,' + (await sharp(original)
      .resize(160, 100).webp({ quality: 90 }).toBuffer()).toString('base64') : undefined,
  };
}

async function assemble() {
  const [before, after] = await Promise.all(['before', 'after'].map(cameraLog));
  const matched = [], payload = [];
  for (const shot of shots) {
    const { id } = shot;
    assert.deepEqual(before.get(id), after.get(id), id + ' 两版相机不同');
    if (id.startsWith('Bank')) assert.deepEqual(after.get(id), after.get('BankFull'), id + ' 水岸视角不一致');
    const [a, b] = await Promise.all(['before', 'after'].map(side => picture(side, id)));
    if (a.hash === b.hash) matched.push(id);
    shot.camera = after.get(id);
    shot.thumbnail = b.thumbnail;
    shot.focus = options.focus.includes(id);
    payload.push('<script type="application/json" id="image-' + id + '">' + JSON.stringify([a.uri, b.uri]) + '</script>');
  }
  assert(matched.length < shots.length, '全部画面均相同，请检查新旧版本');
  if (matched.length) console.warn('逐像素相同的画面 ' + matched.join(', '));
  return template.replace('<!-- pictures -->', () => payload.join('\n'))
    .replace('/* gallery */', () => JSON.stringify({ shots, start: options.start }));
}

const template = `<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'">
<title>清波 · 晋水崇影 1.51 场景对照</title>
<style>
:root{color-scheme:light;--paper:#f4f1e9;--tea:#235548;--ink:#1b352f;--quiet:#596a61;--line:#d3d6ca;--red:#99412f;--serif:'Songti SC','Noto Serif CJK SC','STSong','SimSun',serif}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:14px/1.55 -apple-system,BlinkMacSystemFont,'PingFang SC','Microsoft YaHei',sans-serif;font-variant-numeric:tabular-nums}
button{color:inherit;font:inherit;border:none;background:transparent;cursor:pointer;border-radius:5px;padding:0;touch-action:manipulation}
button:focus-visible,summary:focus-visible,.viewer:focus-visible{outline:3px solid #b56730;outline-offset:3px}
button:disabled{cursor:default;opacity:.6}
svg{display:block;flex-shrink:0}
h1,h2,p{margin:0}
h1,h2{font-family:var(--serif);line-height:1.2}
header,main,footer{max-width:1920px;margin:auto;padding-inline:clamp(16px,3.4vw,64px)}
header,.brand,.headtools,.row,.group,.caption,.numbers,.mode,footer{display:flex;align-items:center}
header,footer,.row,.caption{justify-content:space-between}
header{height:84px}
.brand{gap:15px}
h1{font-size:24px;letter-spacing:.13em}
.brand small{border-left:1px solid #bdbfb5;padding-left:15px;font-size:13px;color:var(--quiet);letter-spacing:.1em}
.headtools{gap:20px;font-size:13px;color:var(--quiet)}
.headtools span{letter-spacing:.08em}
.headtools b{font-family:var(--serif);font-size:19px;color:var(--tea);letter-spacing:.22em}
main{display:grid;grid-template-columns:minmax(0,1fr) clamp(224px,19vw,295px);align-items:stretch;gap:clamp(18px,2.7vw,48px);padding-bottom:22px}
section,aside{min-width:0}
.row{gap:12px;height:60px;border-top:1px solid var(--line)}
h2{font-size:23px;letter-spacing:.05em}
.numbers{gap:14px}
.counter{font:14px/1.1 Georgia,serif;white-space:nowrap;letter-spacing:.03em;color:var(--quiet)}
.counter b{font-size:20px;color:var(--red)}
.group{gap:6px}
.ctrl{display:flex;align-items:center;justify-content:center;gap:6px;min-width:38px;height:36px;padding:0 10px;border:1px solid #bdc6ba;font-size:13px}
.ctrl svg{width:17px;height:17px;fill:none;stroke:currentColor;stroke-width:1.7}
.viewer{position:relative;margin:auto;aspect-ratio:8/5;width:100%;background:#1d302d;isolation:isolate;overflow:hidden;touch-action:pan-y pinch-zoom;user-select:none;-webkit-user-select:none;cursor:ew-resize;--at:50%}
.frames,.layer,.viewer img,.divider{position:absolute;inset:0;pointer-events:none}
.viewer img{width:100%;height:100%;display:block;object-fit:contain;-webkit-user-drag:none}
.layer{clip-path:inset(0 calc(100% - var(--at)) 0 0)}
.divider{left:var(--at);width:2px;transform:translateX(-50%);background:#fff;box-shadow:0 0 3px #0009}
.knob{display:grid;place-content:center;position:absolute;top:50%;left:50%;width:42px;height:42px;border:1px solid #fffd;transform:translate(-50%,-50%);border-radius:100%;background:#173f37e6;box-shadow:0 1px 6px #07191850}
.knob svg{stroke:white;stroke-width:1.6;fill:none}
.label{position:absolute;top:14px;padding:4px 12px;color:white;font-size:13px;background:#12231fd9;border-radius:3px;pointer-events:none;letter-spacing:.1em}
.was{left:14px}.now{right:14px;background:#194c40ed}
[data-edge="before"] .now,[data-edge="after"] .was,[data-edge] .divider{display:none}
.viewer[aria-busy=true] .frames{opacity:.42}
.viewer[aria-busy=true]::after{content:'正在读取实拍画面';position:absolute;inset:0;display:grid;place-content:center;background:#18372ea8;color:white}
.controls{min-height:62px;gap:15px;border:0}
.mode{background:#e4e6dc;border-radius:6px;padding:3px;gap:2px}
.mode button{height:33px;min-width:73px;padding:0 10px;font-size:13px}
.mode [aria-pressed=true],.ctrl[aria-pressed=true]{background:var(--tea);color:white;border-color:var(--tea)}
.guide,.meta,footer{color:var(--quiet);font-size:13px}
.caption{border-top:1px solid var(--line);padding-top:15px;gap:10px;flex-wrap:wrap}
#note{font-size:15px}
#technical{margin-top:9px}
#technical summary{width:fit-content;font-size:12px;cursor:pointer;color:var(--quiet)}
#technical p{margin-top:5px;overflow-wrap:anywhere;color:var(--quiet);font:12px/1.7 ui-monospace,'SFMono-Regular',monospace}
aside{display:flex;flex-direction:column;min-height:0}
aside h2{font-size:17px;letter-spacing:.13em}
.legend{color:var(--red);font-size:12px;display:flex;align-items:center;gap:5px}
.dot{height:6px;width:6px;border-radius:100%;background:var(--red);display:inline-block;flex-shrink:0}
nav{height:0;min-height:0;flex:1;overflow-y:auto;overscroll-behavior:contain;scrollbar-width:thin;scrollbar-color:#abb9ad transparent;padding-right:5px}
.link{display:flex;width:100%;text-align:left;gap:10px;align-items:center;min-height:49px;padding:5px 8px;margin-bottom:3px}
.link[aria-current=true]{background:#d8e3d9;color:#133f35;font-weight:600;box-shadow:inset 3px 0 var(--tea)}
.link:focus-visible{outline-offset:-3px}
.link small{font-size:12px;color:var(--quiet)}
.link img{width:clamp(56px,4.1vw,74px);aspect-ratio:8/5;border-radius:3px}
.link .dot{margin-left:auto}
footer{gap:12px;flex-wrap:wrap;padding-block:15px 24px;border-top:1px solid var(--line);font-size:12px}
#err{color:#ffcca8;position:absolute;inset:0;display:grid;place-content:center;background:#283c36;pointer-events:none}
#err:empty{display:none}
body.expanded{background:#101c1a;color:#ecf2ee;--line:#3a4945;--quiet:#bccbc7;--red:#efbb97}
.expanded aside,.expanded header,.expanded footer,.expanded .caption,.expanded details{display:none}
.expanded main{display:block;padding:0 max(8px,env(safe-area-inset-right)) 0 max(8px,env(safe-area-inset-left));max-width:none}
.expanded section{max-width:max(400px,calc((100vh - 124px) * 1.6));max-width:max(400px,calc((100dvh - 124px) * 1.6));margin:auto}
.expanded .mode{background:#35403c}
.expanded .row{border:0}
.expanded .ctrl{border-color:#677f75}
@media(hover:hover){
button:hover:not([aria-current=true],[aria-pressed=true]){background:#dfe5da}
.expanded button:hover:not([aria-pressed=true]){background:#465c55}
}
@media(max-width:1040px){
main{display:block}
aside{margin-top:24px}
nav{display:grid;flex:none;grid-template-columns:repeat(4,minmax(0,1fr));height:auto;gap:3px;padding-right:0}
.link{gap:7px;padding-inline:7px}
.guide{font-size:12px}
}
@media(max-width:815px){
nav{grid-template-columns:repeat(3,minmax(0,1fr))}
.guide .keys{display:none}
.brand small{display:none}
}
@media(max-width:620px){
header{height:66px}
.brand{gap:9px}.brand svg{width:34px}
.headtools{gap:10px}.headtools span{font-size:11px}.headtools b{font-size:16px}
h1{font-size:19px}
h2{font-size:20px}
.numbers{gap:9px}
main{padding-inline:0}
.row,.caption,details,nav{padding-inline:14px}
.row{gap:6px;height:55px}
.viewer{width:100%}
.ctrl{min-width:37px;height:38px;padding:0 7px}
.ctrl span,.counter span,.guide{display:none}
.label{font-size:11px;top:9px;padding:3px 8px}
.was{left:9px}.now{right:9px}
.mode{flex:1}
.mode button{flex:1;min-width:0;height:36px;padding:0 6px}
.controls{min-height:58px}
.caption{padding-top:10px;gap:7px}
#note{font-size:14px}
.meta{font-size:12px}
aside{margin-top:15px}
nav{grid-template-columns:repeat(2,minmax(0,1fr));gap:2px}
.link{font-size:13px;gap:6px;padding-inline:6px;min-height:44px}
.link img{width:48px}
.link small{font-size:11px}
.expanded .row{padding-inline:4px}
}
@media(max-width:374px){
.group{gap:3px}
.link small{display:none}
.brand{gap:5px}
h1{font-size:17px}
h2{font-size:18px}
}
@media(max-height:530px) and (orientation:landscape){
.expanded .row{height:45px;min-height:45px}
.expanded section{max-width:max(336px,calc((100dvh - 91px) * 1.6))}
.expanded .guide,.expanded .ctrl span{display:none}
.expanded .mode{flex:1}
.expanded .mode button{flex:1}
}
</style>
</head>
<body>
<header>
  <div class="brand">
    <svg aria-hidden="true" viewBox="0 0 46 46" width="44" height="44" fill="none" stroke="#205748" stroke-width="1.7" stroke-linecap="round">
      <circle cx="23" cy="23" r="21.2"/><circle cx="30" cy="11" r="3" fill="#a14831" stroke="none"/>
      <path d="M8 22q9 0 15-10 6 10 15 10M11 22h24M15 22v7m16-7v7m-11-7v6m6-6v6M7 31q8-4 16-1t16 0M10 35q6-3 13-1t13 0M16 38q4-1 7 0t7 0"/>
    </svg>
    <h1>晋水崇影</h1><small>场景实拍对照</small>
  </div>
  <div class="headtools"><b>清波</b><span>1.51</span></div>
</header>
<main>
<section aria-label="场景对照">
  <div class="row">
    <div class="numbers" aria-live="polite">
      <div class="counter"><b id="num"></b><span> / 15</span></div><h2 id="title"></h2>
    </div>
    <div class="group">
      <button type="button" id="prev" class="ctrl" title="上一机位（←）" aria-label="上一机位"><svg viewBox="0 0 20 20"><path d="M13 3l-7 7 7 7"/></svg></button>
      <button type="button" id="next" class="ctrl" title="下一机位（→）" aria-label="下一机位"><svg viewBox="0 0 20 20"><path d="M7 3l7 7-7 7"/></svg></button>
      <button type="button" id="expand" class="ctrl" aria-pressed="false" title="大图（F）" aria-label="大图"><svg viewBox="0 0 20 20"><path id="corners" d="M3 8V3h5m4 0h5v5M3 12v5h5m4 0h5v-5"/></svg><span>大图</span></button>
    </div>
  </div>
  <div class="viewer" id="viewer" tabindex="0" role="slider" aria-label="调整前画面所占宽度" aria-valuemin="0" aria-valuemax="100" aria-valuenow="50" aria-describedby="tip" aria-busy="true">
    <div id="frames" class="frames"><div class="layer"></div></div>
    <span class="label was">调整前</span><span class="label now">调整后</span>
    <div class="divider"><span class="knob"><svg width="25" height="20" viewBox="0 0 25 20"><path d="M9 5l-5 5 5 5m7-10 5 5-5 5"/></svg></span></div>
    <div id="err" role="alert"></div>
  </div>
  <div class="row controls">
    <div class="mode" role="group" aria-label="显示模式">
      <button type="button" id="before" aria-pressed="false">调整前</button>
      <button type="button" id="both" aria-pressed="true">拖动对照</button>
      <button type="button" id="after" aria-pressed="false">调整后</button>
    </div>
    <p class="guide" id="tip">左右拖动画面<span class="keys">　← → 切换机位　↑ ↓ 移动分隔线</span></p>
  </div>
  <div class="caption"><p id="note"></p><p class="meta" id="meta"></p></div>
  <details id="technical"><summary>查看机位参数</summary><p id="params"></p></details>
</section>
<aside aria-label="机位列表">
  <div class="row"><h2>机位一览</h2><span class="legend"><i class="dot"></i>重点机位</span></div>
  <nav id="index" aria-label="选择机位"></nav>
</aside>
</main>
<footer><span>UE 5.9 实拍　·　15 组同机位对照　·　1600 × 1000 无损画面</span><span>草叶随风摆动，水波与光斑位置可能不同。</span></footer>
<!-- pictures -->
<script>
'use strict';
const {shots,start} = /* gallery */;
const $ = name => document.getElementById(name);
const viewer = $('viewer'), frames = $('frames');
const num = i => String(i + 1).padStart(2, '0');
let current = -1, serial = 0, drag = null;
let split = 50;
function divide(value) {
  split = Math.min(100, Math.max(0, Math.round(value * 10) / 10));
  viewer.style.setProperty('--at', split + '%');
  viewer.setAttribute('aria-valuenow', split);
  viewer.setAttribute('aria-valuetext', '调整前 ' + split + '%');
  const mode = split === 100 ? 'before' : split === 0 ? 'after' : 'both';
  for (const key of ['before', 'both', 'after']) $(key).setAttribute('aria-pressed', key === mode);
  if (mode === 'both') delete viewer.dataset.edge;
  else viewer.dataset.edge = mode;
  const gutter = Math.min(30, 100 * 95 / viewer.clientWidth);
  viewer.querySelector('.was').hidden = split < gutter;
  viewer.querySelector('.now').hidden = 100 - split < gutter;
}
function choose(id) {
  const i = shots.findIndex(s => s.id === id);
  return i >= 0 ? i : shots.findIndex(s => s.id === start);
}
const links = shots.map((shot, i) => {
  const link = document.createElement('button');
  link.type = 'button';
  link.className = 'link';
  link.setAttribute('aria-label', num(i) + ' ' + shot.title + (shot.focus ? ' 重点机位' : ''));
  link.innerHTML = '<small>' + num(i) + '</small><img alt="" src="' + shot.thumbnail + '"><span>' +
    shot.title + '</span>' + (shot.focus ? '<i class="dot"></i>' : '');
  link.addEventListener('click', () => {
    show(i);
    if (matchMedia('(max-width:1040px)').matches) document.querySelector('section').scrollIntoView({block:'start'});
  });
  $('index').append(link);
  return link;
});
if (!shots.some(s => s.focus)) document.querySelector('.legend').style.display = 'none';
function scrollList() {
  const menu = $('index');
  if (current < 0 || menu.scrollHeight <= menu.clientHeight) return;
  const item = links[current].getBoundingClientRect(), area = menu.getBoundingClientRect();
  if (item.bottom > area.bottom) menu.scrollTop += item.bottom - area.bottom;
  if (item.top < area.top) menu.scrollTop -= area.top - item.top;
}
async function show(i) {
  current = (i + shots.length) % shots.length;
  const token = ++serial;
  const shot = shots[current], camera = shot.camera;
  viewer.setAttribute('aria-busy', true);
  $('err').textContent = '';
  $('num').textContent = num(current);
  $('title').textContent = shot.title;
  $('note').textContent = shot.note;
  $('meta').textContent = shot.group + '　·　视场角 ' + camera.fov + '°';
  $('params').textContent = 'JinCi_' + shot.id + '　机位 ' + camera.eye + '　目标 ' + camera.target;
  document.title = shot.title + ' · 晋水崇影 1.51 清波';
  links.forEach((link,j) => link.setAttribute('aria-current', current === j));
  scrollList();
  if (location.hash.slice(1) !== shot.id) {
    try { history.replaceState(null, '', '#' + shot.id); } catch {}
  }
  try {
    const images = JSON.parse($('image-' + shot.id).textContent).map((uri,j) => {
      const pic = new Image();
      pic.alt = shot.title + (j === 0 ? '调整前' : '调整后');
      pic.src = uri;
      return pic;
    });
    await Promise.all(images.map(pic => pic.decode()));
    if (token !== serial) return;
    const layer = document.createElement('div');
    layer.className = 'layer';
    layer.append(images[0]);
    frames.replaceChildren(images[1], layer);
    viewer.dataset.shot = shot.id;
  } catch {
    if (token !== serial) return;
    $('err').textContent = '画面读取失败，请重新打开完整的对照文件。';
  } finally {
    if (token === serial) viewer.setAttribute('aria-busy', false);
  }
}
function point(e) {
  const box = viewer.getBoundingClientRect();
  divide(100 * (e.clientX - box.left) / box.width);
}
viewer.addEventListener('pointerdown', e => {
  if (e.button !== 0 || !e.isPrimary) return;
  drag = e.pointerId;
  viewer.setPointerCapture(drag);
  point(e);
});
viewer.addEventListener('pointermove', e => { if (e.pointerId === drag) point(e); });
viewer.addEventListener('lostpointercapture', () => { drag = null; });
$('prev').onclick = () => show(current-1);
$('next').onclick = () => show(current+1);
$('before').onclick = () => divide(100);
$('both').onclick = () => divide(50);
$('after').onclick = () => divide(0);
function expand(value) {
  document.body.classList.toggle('expanded', value);
  const label = value ? '退出大图' : '大图';
  $('expand').setAttribute('aria-pressed', value);
  $('expand').setAttribute('aria-label', label);
  $('expand').title = label + '（F）';
  $('expand').querySelector('span').textContent = label;
  $('corners').setAttribute('d', value ? 'M8 3v5H3m9-5v5h5M8 17v-5H3m9 5v-5h5' : 'M3 8V3h5m4 0h5v5M3 12v5h5m4 0h5v-5');
  divide(split);
  scrollList();
  window.scrollTo(0,0);
}
$('expand').onclick = () => expand(!document.body.classList.contains('expanded'));
window.addEventListener('keydown', e => {
  if (e.ctrlKey || e.altKey || e.metaKey || e.isComposing) return;
  switch (e.key) {
    case 'ArrowLeft': show(current - 1); break;
    case 'ArrowRight': show(current + 1); break;
    case 'ArrowUp': divide(split + 5); break;
    case 'ArrowDown': divide(split - 5); break;
    case 'Home': divide(0); break;
    case 'End': divide(100); break;
    case 'f': case 'F': if (!e.repeat) $('expand').click(); break;
    case 'Escape': if (document.body.classList.contains('expanded')) expand(false); break;
    default: return;
  }
  e.preventDefault();
});
window.addEventListener('resize', () => { divide(split); scrollList(); });
window.addEventListener('hashchange', () => show(choose(location.hash.slice(1))));
divide(split);
show(choose(location.hash.slice(1)));
</script>
</body>
</html>`;

async function check(file) {
  const { chromium } = dependency('playwright');
  const chrome = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
  const browser = await chromium.launch({ headless: true, ...(existsSync(chrome) ? { executablePath: chrome } : {}) });
  const unexpected = [];
  const url = pathToFileURL(file).href;
  async function open(width, height, touch) {
    const page = await browser.newPage({ viewport: { width, height }, hasTouch: touch, isMobile: touch, offline: true });
    page.on('pageerror', e => unexpected.push(e.message));
    page.on('request', req => { if (!req.url().startsWith('file:') && !req.url().startsWith('data:')) unexpected.push(req.url()); });
    page.setDefaultTimeout(10000);
    await page.goto(url, { timeout: 60000 });
    await ready(page, options.start);
    assert.equal(await page.locator('.link img').count(), shots.length);
    assert(await page.evaluate(() => [...document.querySelectorAll('.link img')].every(pic => pic.naturalWidth === 160)));
    return page;
  }
  async function ready(page, id) {
    await page.waitForSelector('#viewer[data-shot="' + id + '"][aria-busy=false]');
    assert(await page.evaluate(() => {
      const images = [...document.querySelectorAll('#frames img')];
      return !document.getElementById('err').textContent && images.length === 2 &&
        images.every(i => i.complete && i.naturalWidth === 1600 && i.naturalHeight === 1000) &&
        document.documentElement.scrollWidth <= innerWidth + 1;
    }), '图像或页面异常 ' + id);
  }
  const position = async page => Number(await page.locator('#viewer').getAttribute('aria-valuenow'));
  try {
    const desktop = await open(1440, 960, false);
    await desktop.screenshot({ path: join(temporary, 'desktop.png'), fullPage: true });
    const box = await desktop.locator('#viewer').boundingBox();
    await desktop.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
    await desktop.mouse.down();
    await desktop.mouse.move(box.x + box.width / 4, box.y + box.height / 2, { steps: 4 });
    await desktop.mouse.up();
    assert(Math.abs(await position(desktop) - 25) < 1);
    for (const [key, value] of [['after', 0], ['before', 100], ['both', 50]]) {
      await desktop.click('#' + key);
      assert.equal(await position(desktop), value);
    }
    for (const [i, id] of ids.entries()) {
      await desktop.locator('.link').nth(i).click();
      await ready(desktop, id);
    }
    await desktop.keyboard.press('ArrowRight');
    await ready(desktop, 'Flowers');
    await desktop.keyboard.press('ArrowLeft');
    await ready(desktop, 'Wide');
    await desktop.click('#next');
    await ready(desktop, 'Flowers');
    await desktop.click('#prev');
    await ready(desktop, 'Wide');
    await desktop.keyboard.press('ArrowUp');
    assert.equal(await position(desktop), 55);
    await desktop.keyboard.press('ArrowDown');
    assert.equal(await position(desktop), 50);
    await desktop.keyboard.press('f');
    assert(await desktop.locator('aside').isHidden());
    await desktop.keyboard.press('Escape');
    assert(await desktop.locator('aside').isVisible());
    await desktop.close();
    const mobile = await open(390, 844, true);
    await mobile.screenshot({ path: join(temporary, 'mobile.png'), fullPage: true });
    const panel = await mobile.locator('#viewer').boundingBox();
    const cdp = await mobile.context().newCDPSession(mobile);
    for (const [type, x] of [['touchStart', .5], ['touchMove', .7], ['touchMove', .8], ['touchEnd', 0]]) {
      const touchPoints = x ? [{ x: panel.x + panel.width * x, y: panel.y + panel.height / 2 }] : [];
      await cdp.send('Input.dispatchTouchEvent', { type, touchPoints });
    }
    assert(Math.abs(await position(mobile) - 80) < 1, '触摸拖动失败');
    await mobile.locator('.link').nth(13).tap();
    await ready(mobile, 'BankDry');
    await mobile.tap('#prev');
    await ready(mobile, 'BankHalf');
    await mobile.tap('#expand');
    await mobile.setViewportSize({ width: 844, height: 390 });
    await ready(mobile, 'BankHalf');
    await mobile.screenshot({ path: join(temporary, 'landscape.png') });
    await mobile.tap('#expand');
    await mobile.setViewportSize({ width: 320, height: 568 });
    await ready(mobile, 'BankHalf');
    assert.deepEqual(unexpected, []);
    console.log('QINGBO_COMPARE_CHECK_OK shots=15 desktop=1 mobile=1 touch=1 keys=1 offline=1');
  } finally {
    await browser.close();
  }
}

const html = await assemble();
await mkdir(temporary, { recursive: true });
const staging = join(temporary, 'Qingbo-' + process.pid + '.html');
try {
  await writeFile(staging, html);
  if (options.check) await check(staging);
  await rename(staging, output);
} finally {
  await rm(staging, { force: true });
}
console.log('QINGBO_COMPARE_OK pairs=15 start=' + options.start + ' focus=' + options.focus.join(',') +
  ' bytes=' + Buffer.byteLength(html) + ' file=' + output);

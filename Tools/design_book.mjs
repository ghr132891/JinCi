/**
 * Assemble all six production chapters into one portable reading copy.
 * Run node Tools/design_book.mjs from any directory. Add --check for browser QA.
 * Supports marked/sharp/playwright in node_modules or Codex's bundled Node runtime.
 */
import { readFileSync, existsSync, writeFileSync } from 'node:fs';
import { join, dirname, resolve, relative } from 'node:path';
import { homedir } from 'node:os';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';
import assert from 'node:assert/strict';

const root = dirname(dirname(fileURLToPath(import.meta.url)));
const design = join(root, 'Design');
const book = join(design, '晋水崇影-完整游戏策划案.html');
const modules = createRequire(import.meta.url);
const codexNode = join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const load = name => import(pathToFileURL(modules.resolve(name, {paths:[root,codexNode]})));
const { marked } = await load('marked');
const files = ['README.md','01-角色与操作.md','02-关卡与谜题.md','03-敌人与首领.md',
               '04-界面存档与表现.md','05-制作与验收.md'];
const pad = n => String(n).padStart(2,'0');
const chapter = n => 'chapter-'+pad(n);
const esc = text => text.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const plain = text => text.replace(/<[^>]+>/g,'').trim();
const labels = ['策划总览', ...files.slice(1).map(file => file.slice(3,-3))];
const footnotes = new Map();

// Keep screenshots at native resolution. Lossless WebP keeps the embedded
// gallery under the repository's single-file limit. A checkout without
// Saved/ can reuse its checked-in images, including the earlier PNG edition.
const figures = new Map();
function image(id, file, alt) {
  assert(!figures.has(id),'Duplicate image '+id);
  figures.set(id,join(root,'Saved',file));
  return '<img id="'+id+'" src="__capture_'+id+'__" alt="'+esc(alt)+'">';
}
// 4 bytes per 5 characters. The Z85 alphabet uses three substitutions
// for HTML attributes (comma, semicolon and underscore for <, > and &).
// The original byte count trims zero-padding on the last group.
const digits85='0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ.-:+=^!/*?_,;()[]{}@%$#';
assert.equal(new Set(digits85).size,85);
assert(!/[<>&"]/.test(digits85));
function encode85(bytes) {
  const chars=Buffer.allocUnsafe(Math.ceil(bytes.length/4)*5);
  for(let i=0,o=0;i<bytes.length;i+=4,o+=5) {
    let n=bytes[i]*16777216+((bytes[i+1]<<16)|(bytes[i+2]<<8)|(bytes[i+3]|0));
    for(let j=4;j>=0;j--) {
      chars[o+j]=digits85.charCodeAt(n%85);
      n=Math.floor(n/85);
    }
  }
  return chars.toString('ascii');
}

// This same decoder is embedded in the offline reader and used by the
// next build to recover the exact WebP bytes without the Saved directory.
function decode85(s,size,alphabet) {
  if (!Number.isSafeInteger(size)||size<=0||s.length!==Math.ceil(size/4)*5)
    throw Error('Invalid embedded image length');
  const digit=new Int16Array(128).fill(-1);
  for(let i=0;i<85;i++) digit[alphabet.charCodeAt(i)]=i;
  const out=new Uint8Array(size);
  for(let i=0,o=0;i<s.length;i+=5,o+=4) {
    let n=0;
    for(let j=0;j<5;j++) {
      const d=digit[s.charCodeAt(i+j)];
      if(!(d>=0)) throw Error('Invalid embedded image character');
      n=n*85+d;
    }
    if(n>0xffffffff) throw Error('Invalid embedded image group');
    out[o]=n>>>24; out[o+1]=n>>>16; out[o+2]=n>>>8; out[o+3]=n;
  }
  return out;
}
function restorePhotos(decode,alphabet) {
  for (const img of document.querySelectorAll('img[data-b85]')) {
    const bytes=decode(img.dataset.b85,Number(img.dataset.bytes),alphabet);
    img.src=URL.createObjectURL(new Blob([bytes],{type:'image/webp'}));
    img.removeAttribute('data-b85');
    img.removeAttribute('data-bytes');
  }
}

async function embed(source) {
  const pairs = [...figures];
  const previous = new Map(), encoded = new Map();
  // All image IDs, attributes and base64 payloads are ASCII. Scan once in
  // a one-byte string, even though the rest of the book contains Chinese.
  if (existsSync(book)) {
    const tags = /<img id="([\w-]+)" src="(data:image\/(?:png|webp);base64,[\w+/=]+)"(?: data-pack="(fast|done)")?/g;
    const oldBook=readFileSync(book,'latin1');
    for (const [,id,url,pack] of oldBook.matchAll(tags))
      if (figures.has(id)) previous.set(id,{url,pack});
    const compact=/<img id="([\w-]+)" data-b85="([^"]+)" data-bytes="(\d+)"(?: data-pack="(fast|done)")?/g;
    for (const [,id,text,size,pack] of oldBook.matchAll(compact)) {
      if (!figures.has(id)) continue;
      const url='data:image/webp;base64,'+Buffer.from(decode85(text,Number(size),digits85)).toString('base64');
      previous.set(id,{url,pack});
    }
  }
  const local = pairs.filter(([,path])=>existsSync(path));
  const library = local.length ? (await load('sharp')).default : null;
  const rgba = async input => library(input).ensureAlpha().raw().toBuffer({resolveWithObject:true});
  async function matches(path,data) {
    const old = await rgba(data).catch(()=>null);
    if (!old) return false;
    const current = await rgba(path);
    return current.info.width===old.info.width && current.info.height===old.info.height &&
      current.info.channels===4 && old.info.channels===4 && current.data.equals(old.data);
  }
  async function encode(id,path,dense=false) {
    const options = dense ? {lossless:true,effort:6,quality:100} : {lossless:true,effort:5};
    const data = await library(path).webp(options).toBuffer();
    if (process.argv.includes('--check'))
      assert(await matches(path,data),'Different pixels in '+id);
    return 'data:image/webp;base64,'+data.toString('base64');
  }
  // Keep decoded buffers local to at most three active jobs. A missing
  // source keeps the checkout fallback; a different pixel forces a rebuild.
  async function prepare([id,path]) {
    const old = previous.get(id);
    if (!existsSync(path)) {
      assert(old,'Missing screenshot '+path);
      encoded.set(id,old);
    } else if (old && await matches(path,Buffer.from(old.url.slice(old.url.indexOf(',')+1),'base64'))) {
      encoded.set(id,old);
    } else {
      encoded.set(id,{url:await encode(id,path),pack:'fast'});
    }
  }
  for (let i=0;i<pairs.length;i+=3) await Promise.all(pairs.slice(i,i+3).map(prepare));
  console.log('Pixel-matched offline images · '+local.filter(([id])=>encoded.get(id)===previous.get(id)).length+'/'+local.length);
  previous.clear();

  // Track completed attempts even when the denser encoder was no smaller.
  // Legacy WebP files do not record the effort. If already smaller than
  // a normal encoding of the same pixels, skip another expensive pass.
  async function repack([id,path]) {
    const image = encoded.get(id);
    if (!image.pack && image.url.startsWith('data:image/webp;')) {
      const fast = await encode(id,path);
      if (image.url.length<fast.length) { image.pack='done'; return; }
      image.url=fast;
    }
    const dense = await encode(id,path,true);
    if (dense.length<image.url.length) image.url=dense;
    image.pack='done';
  }
  const attr = id => {
    const {url,pack,compact} = encoded.get(id);
    return (compact||'src="'+url+'"')+(pack?' data-pack="'+pack+'"':'');
  };
  const base = Buffer.byteLength(source)+1; // Trailing newline on disk.
  const bytes = () => base+pairs.reduce((n,[id])=>
    n+attr(id).length-('src="__capture_'+id+'__"').length,0);
  const limit = 100*1024*1024;
  // Estimate the result of compacting every eligible WebP before doing
  // any additional image compression. Five ASCII characters encode
  // four bytes. Count the exact padding and the replacement attributes.
  function needsRepack() {
    const size=bytes();
    if (size<limit) return false;
    const prefix='data:image/webp;base64,';
    let compactSize=size;
    for (const {url} of encoded.values()) {
      if (!url.startsWith(prefix)) continue;
      const padding=url.endsWith('==') ? 2 : url.endsWith('=') ? 1 : 0;
      const length=(url.length-prefix.length)*3/4-padding;
      const replacement='data-b85="" data-bytes="'+length+'"';
      compactSize+=replacement.length+5*Math.ceil(length/4)-('src=""'.length+url.length);
    }
    return compactSize>=limit-65536;
  }
  if (needsRepack()) {
    const available = local.filter(([id])=>encoded.get(id).pack!=='done');
    // Try fresh and known low-effort files before probing unmarked ones.
    available.sort(([a],[b])=>Number(!!encoded.get(b).pack)-Number(!!encoded.get(a).pack) ||
      encoded.get(b).url.length-encoded.get(a).url.length);
    for (let i=0;i<available.length && needsRepack();i+=3)
      await Promise.all(available.slice(i,i+3).map(repack));
    console.log('Repacked offline images losslessly · '+bytes()+' bytes');
  }
  if (bytes()>=limit) {
    const images=[...encoded.values()].filter(img=>img.url.startsWith('data:image/webp;'));
    images.sort((a,b)=>b.url.length-a.url.length);
    let count=0;
    for (const img of images) {
      if (bytes()<limit-65536) break;
      const bytesIn=Buffer.from(img.url.slice(img.url.indexOf(',')+1),'base64');
      const data=encode85(bytesIn);
      assert(bytesIn.equals(decode85(data,bytesIn.length,digits85)), 'WebP round trip');
      img.compact='data-b85="'+data+'" data-bytes="'+bytesIn.length+'"';
      count++;
    }
    console.log('Compact WebP count '+count+' · '+bytes()+' bytes');
  }
  assert(bytes()<limit,'Lossless book exceeds 100 MiB including final newline');
  return source.replace(/src="__capture_([A-Za-z0-9-]+)__"/g,(_,id)=>attr(id));
}

const temple = image('temple','DetailProof/JinCi_Reflection.png','鱼沼水面映出圣母殿重檐，八根盘龙柱分列殿前');
const traveler = image('pilgrim','DetailProof/JinCi_Costume.png','行泉使沈汀，青玉莲冠束起高马尾，飞鹭绣在交领旁，腰间垂着弧形玉佩与红穗');
const journeys = image('journeys','DetailProof/JinCi_Journeys.png','山门前打开的旅程册，显示三段旅程与独立手动记录');
const pause = image('pause-screen','DetailProof/JinCi_Pause.png','山门暂停菜单，可调整镜头、音效与日光阴影，画面下方提示手柄操作');
const lesson = image('pad-lesson','DetailProof/JinCi_ControllerLesson.png','水镜台的纸偶练习，屏幕随当前输入显示手柄按键');
const paper = image('paper','DetailProof/JinCi_Paper.png','水镜台前的青衣纸偶和练习铜环，沈汀可以试印，也可径直去献殿');
const wardens = image('wardens','DetailProof/JinCi_Wardens.png','北钟楼实机画面，沈汀面对两名浮空阵卫，地上有两组相交的预警环');
const cups = image('cups','DetailProof/JinCi_Cups.png','量水台实机画面，大杯余两格，小杯装满三格，底部显示操作与目标');
const grotto = image('newt','DetailProof/JinCi_Newt.png','听水潭退水后的实机画面，盲渊巨鲵伏在池心祭纹上');
const wheel = image('wheel','DetailProof/JinCi_Wheel.png','满水时沈汀站在西侧石台的交互圈内，前方是水轮，远处格窗映入潭面');
const canopy = image('puppet','DetailProof/JinCi_Puppet.png','沈汀隔井望向千手木伶，深色木臂伸向雾青直棂窗前');
const lotus = image('lotus','DetailProof/JinCi_Bloom.png','圣母殿实机画面，邑姜之影前方的莲瓣展开，沈汀可对莲座施印');
const scene = (frame,caption) => `<figure class="game-frame">${frame}<figcaption>${caption}</figcaption></figure>`;
const gallery = (items, folder = 'DetailProof') => items.map(([name,caption]) =>
  scene(image('art-'+name,folder+'/JinCi_'+name+'.png',caption),caption)).join('');
const pond = gallery([
  ['Reeds', '满水　·　睡莲漂在南廊的柱影间。菖蒲下方的石缝标出水线。'],
  ['Crossing', '退水　·　与封面同一机位。朱栏显露，桥面通向圣母殿。'],
  ['Lattice', '桥上　·　沿莲纹看向殿前，四向开口留给玩家转身。'],
  ['Corbel', '桥下　·　八角石柱与承梁。可从梯道下到池底找拓片。'],
]);
const cypress = gallery([
  ['Qinian', '殿北　·　从斜卧的周柏下方看撑天柏，左侧是圣母殿的檐角。'],
  ['Furrow', '老干　·　纵向的沟纹随枝干扭转，断枝颜色更浅。'],
  ['Buttress', '盘根　·　粗根下探，细根之间露出苔土和短草。'],
  ['Needles', '叶梢　·　朝阳的叶尖泛黄，背光的枝叶呈深绿。'],
]);
const columns = gallery([
  ['ChiHead', '殿门中柱　·　龙须绕过吻端，眉棱、角枝和下颌在檐下投出阴影。'],
  ['ChiReach', '北侧第二柱　·　木龙仰头张口，一爪斜伸，另一爪曲向下方。'],
]);
const portico = gallery([
  ['Shut', '满水　·　铜铺首衔住门环，朱漆板门遮住殿内。'],
  ['Ajar', '退水　·　门扇隐去，巨型渊将一度挡住莲台。'],
  ['Passage', '净化后　·　保持门前的机位，沿中轴可见供台上的泉滴。'],
  ['Gate', '游玩视角　·　渊将移到右边时，阵眼和供台同时可见。'],
  ['Mullions', '前廊　·　直棂下方的木裙板饰有八瓣团花。'],
  ['Treads', '登阶　·　引水纹贴着台阶向上，压檐刻有五组浅莲纹。'],
  ['Portico', '入殿　·　顺着地面石莲纹走向朱帷深处。'],
  ['Dais', '供台　·　青玉莲瓣托起泉滴，呼应后续净泉仪式。'],
]);
const mire = gallery([
  ['NewtHunt', '中水追声　·　潮面落到肩侧，隔水可见前掌。圆形鼎口里的三道水纹标示落印位置。'],
  ['NewtRelic', '退水伏地　·　短断足围住浅色铜沿，鼎壁垂下的根须收在肘后。'],
]);
const suspension = gallery([
  ['Suspended', '倒悬　·　六对长臂从弓背两侧错开，颈下的长幡独自垂向中井。'],
  ['Mask', '飞天面　·　青玉从卷纹铜冠垂到眉心。两道黑眼窝向上挑，脸颊上剥落的白粉露出木底。'],
  ['Hook', '扣梁　·　掌骨分作四股，末节向内弯过梁面，拇指从下方抵住梁底。'],
  ['Unhook', '退掌　·　0.75 秒后，同一只手从梁下穿过，另一只手仍在承重。'],
  ['Filigree', '肘轴　·　暗铜轴穿过木轮，两侧缠着旧绳。左下角是残幡和旧铃，解索要去外廊找红结。'],
  ['Impact', '坠落　·　松开第三索 0.70 秒后，盘龙配重压下木背。顺着指尖往下看，木伶即将落入井心。'],
]);
const walkway = gallery([
  ['Walkway', '沿廊　·　卷叶标出中井边界。木板从脚下延伸到红结，柱脚的石灯照亮转角。'],
  ['LotusFoot', '柱础　·　旧铜束住朱柱，十二片石莲瓣从下方托起柱脚。'],
], 'ArtReview/1.43');

const apparition = gallery([
  ['Apparition', '邑姜之影　·　两侧朱柱和绢灯向后排开。正中的暗红帷幔衬出冠枝和水流的轮廓。'],
  ['Diadem', '鎏金冠饰　·　冠峰从反卷的金叶间升起。两串细链绕过鬓角，连到青玉耳坠。'],
  ['Stillness', '闭目　·　上睑沿眼窝弯下，眉心垂着一枚红芯金饰。'],
  ['Brocade', '肩帛　·　深色织花绕过肘弯，金色前臂从披帛下伸出。掌心微张，指尖向下。'],
  ['Undercurl', '腰下黑水　·　膝前的一股绕过泉滴，向左弯下，再向右折回。两旁的泥色更暗。'],
  ['Descent', '盘龙柱　·　配重降至冠顶上方，金身俯首，锁环解除。'],
  ['Undertow', '第二潮　·　单用盘龙柱，莲瓣打开，卷须仍在。左侧高台的青边还露在水面上。'],
  ['Absolution', '同一水位　·　再用铜楔，卷须退尽。水色变清，背后的石阶从裙摆两侧露出来。'],
]);
const study = gallery([
  ['Gaze', '正面　·　额发斜过眉峰，两道剑眉略有高低。眉梢越过外眼角后收成细尖。'],
  ['Profile', '侧面　·　鼻尖下方是两道浅唇峰。顺着下唇到颏尖的凹面往后看，下颌在鬓发下转入颈侧。'],
]);
const expressions = gallery([
  ['HeronRest', '自然　·　褐色虹膜上方映出天光，下缘有一小弧暖色。'],
  ['HeronBlink', '合眼　·　睫毛随上眼睑向下弯，眼褶变浅，瞳孔的反光隐去。'],
  ['HeronFocus', '凝神　·　眉头压低，眉尾仍然舒展。瞳孔下方只留一道细窄的琥珀色。'],
  ['HeronSilk', '交领　·　青瓷色衣领在喉下交叠，窄白边沿着斜襟向下延伸。'],
]);
const gesture = gallery([
  ['Glove', '露指护手　·　铜线包边，手背缀两道水纹。'],
  ['Invocation', '施印　·　动作第 0.20 秒，右手抬起，左手在胸前接应。'],
]);
const closeups = gallery([
  ['Face', '行泉使沈汀　·　金托环住莲冠中间的青玉，冠后束起高马尾。飞鹭云肩下露出一道白色襟边。'],
  ['Step', '圣母殿台阶　·　左右靴底各自贴合踏面，相差 24 厘米。'],
  ['Bronze', '铜铃阵卫　·　面具、铜环与流苏在树荫下的层次。'],
  ['NewtProfile', '盲渊巨鲵　·　宽吻贴地，颈背顺着鼎腹下沉。长褶在肘后收住，四趾向外分开。'],
  ['NewtHead', '盲渊巨鲵　·　疏落的浅斑之间露出一小块浑浊的眼膜。长短不一的口须从上唇垂下。'],
  ['NewtCall', '同一机位　·　预警时吻端抬高，露出上唇内侧的细齿。水波发出前下颌合拢。'],
]);
const waves = `<svg viewBox="0 0 108 34" fill="none" stroke="currentColor" aria-hidden="true">
  <path d="M1 21q9 10 18 0t18 0 18 0 18 0 18 0 16 0M8 29q6 5 11 0 9-10 18 0t18 0 18 0 18 0q5 5 10 0" />
  <path d="M21 13h66M27 11q14 2 22-7h10q8 9 22 7M39 13v5m30-5v5M48 13v5m12-5v5" />
</svg>`;
const icon = path => `<svg width="19" height="19" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="${path}"/></svg>`;
const magnifier = icon('M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0Zm-2 5 6 6');
const printer = icon('M6 8V3h12v5M6 17H3V8h18v9h-3M6 14h12v7H6zM17 11h1');
const menu = icon('M3 5h18M3 12h18M3 19h12');
const close = icon('M5 5l14 14M19 5 5 19');

function links(markup) {
  return markup.replace(/<a href="([^"]+)"/g, (_, raw) => {
    if (/^https:\/\//i.test(raw)) return `<a href="${raw}" target="_blank" rel="noopener noreferrer"`;
    if (raw.startsWith('#')) return `<a href="${raw}"`;
    const file = decodeURIComponent(raw).replace(/^\.\//,'');
    const page = files.indexOf(file);
    if (page !== -1) return `<a href="#${chapter(page)}"`;
    const target = resolve(design, file);
    assert(target.startsWith(root+'/') && /\.(md|h|hpp|cpp|cs|py|mjs|sh|ini)$/.test(target), 'Unsupported local link '+file);
    if (!footnotes.has(file)) footnotes.set(file, {
      id:'source-'+(footnotes.size+1), path:relative(root,target), text:readFileSync(target,'utf8')
    });
    return `<a href="#${footnotes.get(file).id}"`;
  });
}

// Marked truncates rows silently on excess cells. Escape pipes inside code
// spans, then check the schema of every source table before rendering it.
function prepareTables(markdown, file) {
  let columns=0, rows=0, tables=0, fenced=false;
  const source=markdown.split(/\r?\n/).map((line,i)=>{
    if (/^\s*`{3}/.test(line)) fenced=!fenced;
    if (fenced || !/^\s*\|/.test(line)) {columns=0; return line;}
    const text=line.trim().replace(/`[^`]*`/g,code=>code.replace(/(?<!\\)\|/g,'\\|'));
    const n=(text.match(/(?<!\\)\|/g)||[]).length-1;
    if(columns===0) {columns=n; tables++;}
    assert(n===columns && text.endsWith('|'),file+' line '+(i+1)+' malformed table row');
    rows++;
    return text;
  }).join('\n');
  return {source, tables, rows:rows-tables};
}
let tableCount = 0;
const sections = files.map((file, index) => {
  const id = chapter(index);
  const md = prepareTables(readFileSync(join(design,file),'utf8'),file);
  const headings = [];
  let title;
  let html = links(marked.parse(md.source, { gfm:true }))
    .replace(/<h([123])>(.+?)<\/h\1>/g, (_, level, text) => {
      if (level === '1') {
        title = text;
        return '';
      }
      const anchor = id+'-'+(headings.length+1);
      headings.push({anchor, level, text:plain(text)});
      return `<h${level} id="${anchor}">${text}</h${level}>`;
    })
    .replace(/<table>([\s\S]*?)<\/table>/g, (_, content) => {
      tableCount++;
      const names = [...content.matchAll(/<th\b[^>]*>(.*?)<\/th>/g)].map(m=>plain(m[1]));
      assert(names.length, 'No headers in '+file);
      return `<div class="table-frame" role="region" tabindex="0" aria-label="${esc(names.join('、'))}"><table data-width="${names.length}">${content.replace(/<th\b/g,'<th scope="col"')}</table></div>`;
    });
  assert.equal((html.match(/<table /g)||[]).length,md.tables,'Lost table in '+file);
  assert.equal((html.match(/<tr>/g)||[]).length,md.rows,'Lost row in '+file);
  assert(title && headings.length, 'Missing headings in '+file);
  const cover = index ? null : `<header class="cover">${temple}
    <h1>${title.replace(/( · .+)$/,'<span>$1</span>')}</h1></header>`;
  if (index===1) html = html.replace(/(<h2[^>]*>输入与镜头<\/h2>)/,
    '<div class="closeups">'+study+'</div><div class="closeups">'+expressions+'</div><div class="closeups">'+gesture+'</div>$1'+scene(lesson,'原型实机　·　按下右摇杆锁定青衣纸偶。扣 RT 施印，等铜环收拢时按 LB 回响。'));
  if (index===4) html = html.replace(/(<h2[^>]*>声音、影像与可访问性<\/h2>)/,
    '$1'+scene(pause,'原型实机　·　按 Menu 暂停，用十字键把回响延长至 0.35 秒，按 B 返回。修改从下一次回响开始生效。'));
  if (index===1) html = html.replace(/(<h2[^>]*>行泉使<\/h2>)/,
    `$1<figure class="portrait">${traveler}<figcaption>行泉使　沈汀</figcaption></figure>`);
  if (index===2) html = html.replace(/(<h2[^>]*>2　玩家第一次如何看懂这座院子<\/h2>)/,
    '$1'+scene(paper,'原型实机　·　水镜台的铜环只用来练习。回响晚了，下一圈会重新亮起，玩家不会受伤。'));
  if (index===2) html = html.replace(/(<h2[^>]*>3　机关、水位与三处高差<\/h2>)/,
    '$1<div class="closeups">'+pond+'</div>');
  if (index===2) html = html.replace(/(<h2[^>]*>4　第一条路　沿桥直入<\/h2>)/,
    '$1<div class="closeups">'+cypress+'</div><div class="closeups">'+columns+'</div><div class="closeups">'+portico+'</div>');
  if (index===2) html = html.replace(/(<h3[^>]*>5\.3　B2 双杯引泉<\/h3>)/,
    '$1'+scene(cups,'原型实机　·　第二次量水后，大杯余两格。双杯已移至 B2 回廊的量水台。'));
  if (index===2) html = html.replace(/(<h3[^>]*>5\.4　B3 听水辨路<\/h3>)/,
    '$1'+scene(wheel,'听水潭　·　方灯照亮西台的水轮。走入青色光圈，长按 E。等东侧浅台露出水面，再去启动第二台水机。'));
  if (index===3) html = html.replace(/(<h2[^>]*>3　先教会玩家钟楼，再允许绕开正门<\/h2>)/,
    '$1'+scene(wardens,'原型实机　·　留意下方的方位和倒计时。两环重叠时，先处理仍在范围内、最早抵达的钟波。'));
  if (index===3) html = html.replace(/(<h3[^>]*>4\.1　溺泉守 · 盲渊巨鲵<\/h3>)/,
    '$1'+scene(grotto,'原型实机　·　双环落下后，巨鲵在池心伏地。此时既可施印，也能从高台起跳落印。')+
    '<div class="closeups">'+mire+'</div>');
  if (index===3) html = html.replace(/(<h3[^>]*>4\.2　悬梁影 · 千手木伶<\/h3>)/,
    '$1'+scene(canopy,'原型实机　·　沿木廊找红结，绕过中井，解开三索。木伶归静后，回到东侧设柱台布置主柱。')+
    '<div class="closeups">'+suspension+walkway+'</div>');
  if (index===3) html = html.replace(/(<h3[^>]*>5\.2　莲座与水面<\/h3>)/,
    '$1'+scene(lotus,'原型实机　·　莲瓣外翻后可直接施印。主柱可以永久破甲，铜楔则能止住黑水回流。')+
    '<div class="closeups">'+apparition+'</div>');
  if (index===4) html = html.replace(/(<h2[^>]*>进入、暂停和结束<\/h2>)/,
    '$1'+scene(journeys,'原型实机　·　使用示例记录展示旅程选择。按 E 读取最近记录，按 M 读取当前旅程的手动档。'));
  if (index===5) html = html.replace(/(<h3[^>]*>角色与场景美术复核<\/h3>)/,
    '$1<div class="closeups">'+closeups+'</div>');
  const chapterName = title.replace(/^(\d\d)/,'<span>$1</span>');
  const head = index ? `<header class="chapter-title"><h1>${chapterName}</h1></header>` : cover;
  return { id, title, headings, content:`<article id="${id}" aria-label="${labels[index]}">${head}
      <div class="prose">${html.trim()}</div></article>` };
});

const toc = sections.map(({id,headings},index) => `
<div class="part">
  <div class="entry">
    <a href="#${id}"><span>${index===0?'序':pad(index)}</span>${labels[index]}</a>
    <button type="button" aria-label="展开或收起${labels[index]}小节" aria-expanded="${index===0}" aria-controls="sub-${id}">${icon('m6 9 6 6 6-6')}</button>
  </div>
  <div class="sub" id="sub-${id}" ${index?'hidden':''}>${headings.map(h=>
    `<a class="depth-${h.level}" href="#${h.anchor}">${esc(h.text)}</a>`).join('')}</div>
</div>`).join('');

const appendices = [...footnotes.values()].map(({id,path,text}) =>
  `<details id="${id}"><summary>${esc(path)}</summary><pre>${esc(text)}</pre></details>`).join('');

const css = `
:root{
  --pool:#103d3b;--jade:#11645b;--ink:#1d3432;--mist:#ecf2ef;--paper:#fafbf8;
  --gold:#e6c887;--cinnabar:#a4402b;--quiet:#516962;--rule:#d5dfd9;
  --body:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",system-ui,sans-serif;
  --song:"Songti SC","STSong","Noto Serif CJK SC",SimSun,serif;
  --gutter:clamp(26px,5vw,74px);--rail:clamp(248px,21vw,288px);--bar:60px
}
*{box-sizing:border-box}
html{scroll-padding-top:calc(var(--bar) + 18px);color-scheme:light}
body{margin:0;background:var(--paper);color:var(--ink);font-family:var(--body);overflow-wrap:anywhere}
a{color:var(--jade);text-decoration-color:#769e90;text-underline-offset:.28em;text-decoration-thickness:1px}
a:hover{color:var(--cinnabar);text-decoration-color:currentColor}
button,input{font:inherit;color:inherit}
button{cursor:pointer;background:transparent;border:none}
button:focus-visible,a:focus-visible,summary:focus-visible,.table-frame:focus-visible{
  outline:3px solid #b86a3a;outline-offset:2px
}
button{display:inline-flex;align-items:center;justify-content:center;gap:7px}
svg{display:block;flex:none}
button:hover{color:var(--cinnabar)}
[hidden]{display:none!important}
::selection{background:#f0d799;color:#192d2c}
.skip{position:fixed;top:-6rem;left:2rem;z-index:14;background:white;padding:12px}
.skip:focus{top:0}
#shelf{background:var(--pool);position:fixed;inset:0 auto 0 0;width:var(--rail);z-index:9;color:#ecf2e9;
  display:flex;flex-direction:column;border-right:1px solid #0b3431}
#shelf a{color:inherit;text-decoration:none}
#shelf a:focus-visible,#shelf button:focus-visible{outline-color:var(--gold);outline-offset:-3px}
.mast{display:flex;gap:15px;align-items:center;padding:28px 20px 27px 26px}
.mast svg{width:52px;stroke-width:2.4;color:var(--gold)}
.mast b{font:700 24px/1.2 var(--song);letter-spacing:.16em;white-space:nowrap}
#dismiss{display:none;position:absolute;inset:20px 5px auto auto;color:#fff;width:42px;height:42px}
#contents{overflow:auto;scrollbar-color:#387068 transparent;padding-bottom:16px;overscroll-behavior:contain}
.part{border-top:1px solid #ffffff20}
.entry{display:flex;align-items:center;color:#e4eeea}
.entry a{display:flex;flex:1;align-items:center;gap:13px;padding:16px 0 16px 23px;font-size:15px;font-weight:550}
.entry span{width:22px;text-align:center;font:16px/1 Georgia,var(--song);color:var(--gold)}
.entry button{width:43px;min-height:51px;color:#b0cac1}
.entry button svg{width:15px}
.entry button[aria-expanded=true] svg{transform:rotate(180deg)}
.entry a[aria-current]{box-shadow:inset 4px 0 0 var(--gold);color:var(--gold)!important}
.entry:has([aria-current]),.entry:hover{background:#1f4f4a}
.entry button:hover,.sub a:hover,.sub a[aria-current]{color:#ffdc94!important}
.sub{padding:8px 10px 15px 47px;color:#cae1d9}
.sub a{display:block;padding:6px 10px 6px 12px;border-left:1px solid #89b1a754;line-height:1.52;font-size:13px}
.sub .depth-3{padding-left:23px;color:#b1cdc5}
.sub a[aria-current]{border-color:var(--gold)}
#shelf footer{margin-top:auto;padding:14px 25px 22px;font-size:12px;color:#cbdcd2;display:flex;justify-content:space-between;
  align-items:center;gap:14px;border-top:1px solid #ffffff20}
#progress{width:75px;height:3px;border:0;appearance:none;color:var(--gold);background:#ffffff26}
#progress::-webkit-progress-bar{background:#ffffff1a}
#progress::-webkit-progress-value{background:var(--gold)}
#progress::-moz-progress-bar{background:var(--gold)}
#veil,#browse{display:none}
#page{margin-left:var(--rail)}
.toolbar{position:sticky;top:0;background:var(--paper);border-bottom:1px solid var(--rule);z-index:4}
.bar{height:var(--bar);display:flex;align-items:center;gap:18px;width:min(100%,1152px);padding:0 var(--gutter);margin:auto}
.bar button{color:var(--ink);height:40px;font-size:14px;padding:2px}
.bar button:hover{color:var(--jade);text-decoration:underline;text-underline-offset:4px}
.crumb{color:var(--quiet);font-size:14px;display:flex;align-items:center;gap:14px;min-width:0;flex:1}
#heading{font-weight:500;color:var(--ink);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.crumb span{white-space:nowrap}
.crumb span::after{content:"";display:inline-block;margin-left:14px;vertical-align:-2px;height:14px;width:1px;background:#a2b8b1}
kbd{font:12px/1.5 var(--body);letter-spacing:1px;color:var(--quiet);border:1px solid var(--rule);border-radius:4px;padding:0 6px}
main{width:min(100%,1152px);margin:0 auto}
.cover{position:relative;isolation:isolate;color:#fffdf0}
.cover img{display:block;width:100%;height:auto;aspect-ratio:16/9}
.cover h1{position:absolute;inset:auto 0 0;display:flex;align-items:baseline;justify-content:center;
  padding:6% 0 4.2%;margin:0;background:linear-gradient(0deg,#082422dc,transparent);
  font:700 clamp(46px,5vw,78px)/1.1 var(--song);letter-spacing:.135em;text-shadow:0 2px 9px #0214148c}
.cover h1 span{font-size:.32em;letter-spacing:.19em;color:#fff5d9}
.prose,.chapter-title,#materials,.end{margin-inline:var(--gutter)}
.prose{font-size:16px;line-height:1.95;display:flow-root}
.prose p{margin:1em 0}
.prose>p{max-width:52em}
.prose strong{font-weight:600;color:#153d38}
.prose h2,.prose h3,#materials h2{font-family:var(--song);font-weight:700;color:var(--pool)}
.prose h2,#materials h2{font-size:28px;line-height:1.45;margin:1.7em 0 .7em;clear:both;position:relative}
.prose h2::before{content:"";top:.5em;left:-18px;position:absolute;background:var(--cinnabar);width:5px;height:.55em}
.prose h3{font-size:22px;line-height:1.5;margin:1.4em 0 .7em}
.prose ul,.prose ol{margin:1.2em 0;padding-left:1.55em;max-width:52em}
.prose li{margin:.55em 0;padding-left:.3em}
.prose li::marker{font-weight:bold;color:var(--cinnabar)}
.prose code{font:90%/1.5 "SFMono-Regular",Consolas,monospace;overflow-wrap:anywhere;background:#e8f1ed;
  padding:.08em .3em;border-radius:3px;color:#194f46}
.prose pre{max-width:100%;padding:19px 22px;background:var(--mist);overflow:auto;line-height:1.5;border-left:3px solid var(--jade)}
.prose pre code{font-size:14px;background:none;padding:0;white-space:pre}
.prose blockquote{font:600 clamp(20px,1.55vw,25px)/1.95 var(--song);color:var(--pool);position:relative;
  margin:1.4em 0 1.55em;padding:0 0 0 1.65em;max-width:40em}
.prose blockquote::before{content:"“";color:var(--cinnabar);font:72px/1 Georgia,serif;position:absolute;left:-.08em;top:0}
.prose blockquote p{margin:0}
#chapter-00 .prose>p:first-child{margin:24px 0 0;font-size:13px;color:var(--quiet)}
#chapter-00 .prose>p:first-child strong{font-weight:500;letter-spacing:.02em;color:inherit}
.chapter-title{margin-top:66px;padding-top:35px;border-top:2px solid #9ab4aa}
.chapter-title h1{font:700 clamp(30px,3vw,45px)/1.45 var(--song);margin:0;color:var(--pool)}
.chapter-title h1 span{color:var(--cinnabar)}
.game-frame{margin:18px 0 26px;break-inside:avoid}
.closeups{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;margin:20px 0;break-inside:avoid}
.closeups .game-frame{margin:0}
@media screen and (max-width:660px){.closeups{grid-template-columns:1fr}}
.game-frame img{display:block;width:100%;height:auto}
.game-frame figcaption{font-size:.87em;line-height:1.7;color:var(--quiet);padding:8px 0;border-bottom:1px solid var(--line)}
.portrait{float:right;width:clamp(224px,38%,368px);margin:0 0 24px 34px;break-inside:avoid}
.portrait img{display:block;width:100%;height:auto}
.portrait figcaption{color:var(--quiet);font-size:13px;padding-top:7px;text-align:center}
.table-frame{margin:24px 0;max-width:100%;overflow-x:auto;scrollbar-color:#9fb7ad var(--mist)}
table{width:100%;border-spacing:0;border-collapse:collapse;font-size:15px;line-height:1.72;text-align:left}
th,td{padding:12px 15px;vertical-align:top;border-bottom:1px solid var(--rule)}
td+td{border-left:1px solid #e0e8e3}
th{background:#dceae5;color:var(--pool);font-weight:600;border-top:2px solid #558379;white-space:normal}
tbody tr:nth-child(even){background:#f0f5f1}
tbody tr:hover{background:#f8efd7}
td:first-child{color:#1a5248;font-weight:550;min-width:5em}
th:first-child{min-width:6em}
table[data-width="2"] th:first-child{width:29%}
table[data-width="3"] th:first-child{width:18%}
table[data-width="4"] th:first-child{width:16%}
table[data-width="5"] th:first-child{width:14%}
table[data-width="6"] th:first-child{width:12%}
.table-frame table[data-width="6"] td{padding-inline:10px}
#materials{border-top:1px solid var(--rule);margin-top:56px;padding-top:6px}
#materials summary{padding:12px 4px;color:var(--jade);cursor:pointer;border-bottom:1px solid var(--rule)}
#materials pre{white-space:pre-wrap;overflow-wrap:anywhere;font:14px/1.7 "SFMono-Regular",var(--body)}
.end{display:flex;gap:16px;align-items:center;justify-content:space-between;margin-block:70px 26px;
  font-size:13px;color:var(--quiet)}
.end svg{width:95px;color:var(--jade)}
.end a{text-decoration:none}
#finder{background:var(--paper);color:var(--ink);width:min(92vw,680px);border:none;
  box-shadow:0 12px 60px #102b2755;border-radius:12px;padding:0;max-height:80vh;overflow:hidden}
#finder::backdrop{background:#122d2bb8}
.search-line{display:flex;gap:13px;align-items:center;border-bottom:1px solid var(--rule);padding:12px 20px}
.search-line input{flex:1;border:none;background:none;height:42px;font-size:18px;min-width:0;outline:none}
.search-line:focus-within{box-shadow:inset 0 -2px var(--jade)}
.search-line button{width:36px;height:36px}
#summary{margin:13px 20px;font-size:13px;color:var(--quiet)}
#results{max-height:calc(80vh - 150px);overflow:auto;overscroll-behavior:contain;margin:0;padding:0 12px 10px}
#results a{display:block;padding:12px;color:var(--ink);text-decoration:none;line-height:1.7;font-size:15px}
#results a[aria-selected=true],#results a:hover{background:var(--mist);box-shadow:inset 3px 0 var(--jade)}
#results small{color:var(--quiet);display:block;margin-bottom:3px}
#results mark,main mark{background:#ffe2a6;color:#63330f;padding:.05em}
.focused{outline:2px solid #b77d3e;outline-offset:-2px;background:#f8edcd!important}
@media (max-width:1040px) {
  :root{--gutter:36px;--rail:242px}
  .bar{gap:15px}
  .mast{padding-left:23px}
  .entry a{font-size:14px;padding-left:19px;gap:9px}
  .sub{padding-left:35px}
  .prose{font-size:15px}
  th,td{padding:11px}
  table{font-size:14px}
}
@media (max-width:840px) {
  :root{--rail:min(86vw,320px);--bar:52px}
  #shelf{visibility:hidden}
  body.open #shelf{visibility:visible}
  body.open{overflow:hidden}
  body.open #veil{display:block;position:fixed;inset:0;background:#10242097;z-index:8}
  #dismiss,#browse{display:inline-flex}
  #page{margin:0}
  .crumb span,kbd{display:none}
  .bar{padding-inline:18px}
  .mast b{font-size:20px}
  .prose h2{font-size:25px}
}
@media (max-width:620px) {
  :root{--gutter:20px}
  .bar{gap:13px;padding-inline:13px}
  .bar button{font-size:13px;gap:5px}
  .bar svg{width:17px}
  .cover h1{font-size:clamp(29px,8.9vw,47px);letter-spacing:.1em}
  .cover h1 span{font-size:.4em;letter-spacing:.08em}
  .prose h2{font-size:22px}
  .prose h2::before{left:-12px;width:4px}
  .prose h3{font-size:19px}
  .prose blockquote{font-size:18px;padding-left:1.5em}
  .prose blockquote::before{font-size:54px}
  .portrait{float:none;width:min(66%,235px);margin:18px auto}
  .chapter-title{margin-top:40px;padding-top:23px}
  .chapter-title h1{font-size:26px}
  .prose pre{padding:12px}
  table{min-width:560px}
  table[data-width="2"]{min-width:0}
  table[data-width="4"],table[data-width="5"],table[data-width="6"]{min-width:680px}
  .table-frame{background:linear-gradient(90deg,#e0ebe7,#e0ebe7) left bottom/100% 2px no-repeat;padding-bottom:6px}
  .table-frame table{background:var(--paper)}
  .table-frame:where(:not(:has(table[data-width="2"])))::before{content:"左右滑动查看表格";display:block;color:var(--quiet);font-size:12px;position:sticky;left:0;margin:0 0 5px}
}
@media (max-width:390px){.bar button span{display:none}.bar button{min-width:32px}}
@media print{
  @page{size:A4;margin:16mm 16mm 18mm}
  :root{--gutter:0}
  html,body,#page,main{width:auto;margin:0;padding:0;color:#142e2b;background:white;overflow:visible!important}
  body.open #shelf,#shelf,.toolbar,.skip,.end,#finder,#veil,#materials,.table-frame::before{display:none!important}
  article+article{break-before:page}
  .chapter-title{margin:0;padding:0 0 10pt;border:0}
  .chapter-title h1{font-size:22pt}
  .cover{display:flex;flex-direction:column-reverse}
  .cover h1{position:static;font-size:28pt;padding:0 0 13pt;color:var(--pool);background:none;text-shadow:none;justify-content:flex-start}
  .cover h1 span{font-size:15pt;color:inherit}
  .cover img{width:100%;max-height:96mm;object-fit:contain;object-position:top left}
  .prose{display:block;font-size:10pt;line-height:1.62}
  .prose h2{font-size:16pt;margin:16pt 0 8pt}
  .prose h2::before{display:none}
  .prose h3{font-size:13pt}
  .prose h2,.prose h3,header{break-after:avoid-page}
  .prose blockquote{font-size:13pt;margin:12pt 0}
  .prose blockquote::before{font-size:33pt}
  .prose p,.prose li{orphans:2;widows:2;margin:.6em 0}
  .prose pre{font-size:8pt;overflow:visible;padding:4pt}
  .prose pre code{font-size:8pt;white-space:pre-wrap}
  .game-frame{margin:4pt 0 9pt}
  .game-frame img{max-height:79mm;object-fit:contain}
  .game-frame figcaption{font-size:9pt;text-align:center;padding:4pt 0}
  .portrait{width:44mm;margin:0 0 8pt 16pt}
  .table-frame{overflow:visible;padding:0;margin:8pt 0;display:block}
  .table-frame table{min-width:0;width:100%;font-size:9pt;line-height:1.48}
  th,td,.table-frame table[data-width="6"] td{padding:5pt;min-width:0}
  th:first-child,td:first-child{min-width:0}
  th{border-bottom:1px solid var(--jade)}
  thead{display:table-header-group}
  tr,blockquote,pre{break-inside:avoid}
  .focused{outline:none;background:none!important}
  a{color:inherit;text-decoration:none}
}
`;

function reader() {
  const $ = selector => document.querySelector(selector);
  const all = selector => [...document.querySelectorAll(selector)];
  const small = matchMedia('(max-width:840px)');
  const parts = all('.part');
  const entries = all('.entry a');
  const chapters = all('main article');
  const links = all('.sub a');
  const lookup = a => document.getElementById(a.hash.slice(1));
  const headings = links.map(lookup);
  const finder = $('#finder');
  const input = $('#term');
  const results = $('#results');
  const veil = $('#veil');
  let current = -1;
  let place = -1;
  let ticking = false;

  function toggle(part, show) {
    part.querySelector('button').setAttribute('aria-expanded', String(show));
    part.querySelector('.sub').hidden = !show;
  }
  function menuState(isOpen) {
    document.body.classList.toggle('open', isOpen);
    $('#browse').setAttribute('aria-expanded', String(isOpen));
    $('#page').inert = isOpen;
    if (isOpen) $('#dismiss').focus();
  }
  $('#browse').onclick = () => menuState(true);
  $('#dismiss').onclick = veil.onclick = () => { menuState(false); $('#browse').focus(); };
  small.addEventListener('change',()=>menuState(false));
  parts.forEach((part,index) => {
    part.querySelector('button').onclick = () => toggle(part,part.querySelector('.sub').hidden);
    entries[index].addEventListener('click',()=>toggle(part,true));
  });
  $('#contents').addEventListener('click', e=>{
    if (e.target.closest('a')) menuState(false);
  });
  $('#shelf footer a').addEventListener('click',()=>menuState(false));
  $('.mast').addEventListener('click',()=>menuState(false));

  function sync() {
    ticking = false;
    const rel = elem => elem.getBoundingClientRect().top <= 110;
    const last = document.documentElement.scrollHeight - innerHeight - scrollY < 5;
    const idx = last ? chapters.length-1 : Math.max(0, chapters.findLastIndex(rel));
    const sub = last ? headings.length-1 : headings.findLastIndex(rel);
    if (idx !== current) {
      current = idx;
      parts.forEach((part,i)=>{
        if(i===idx) entries[i].setAttribute('aria-current','location');
        else entries[i].removeAttribute('aria-current');
        toggle(part,i===idx);
      });
      $('#heading').textContent=chapters[idx].getAttribute('aria-label');
      place = -2;
    }
    if (sub !== place) {
      place = sub;
      links.forEach(a=>a.removeAttribute('aria-current'));
      const active = sub>=0 && chapters[idx].contains(headings[sub]) ? links[sub] : entries[idx];
      active.setAttribute('aria-current','location');
      const frame = $('#contents');
      const p = frame.getBoundingClientRect(), r = active.getBoundingClientRect();
      if(r.top<p.top || r.bottom>p.bottom) frame.scrollTop+=r.top-p.top-48;
    }
    const scroll = Math.max(1,document.documentElement.scrollHeight - innerHeight);
    const percent = Math.max(0, Math.min(100,Math.round(scrollY*100/scroll)));
    $('#progress').value=percent;
    $('#percent').textContent=percent+'%';
  }
  function refresh() {
    if (ticking) return;
    ticking=true;
    requestAnimationFrame(sync);
  }
  addEventListener('scroll',refresh,{passive:true});
  addEventListener('resize',refresh);
  function showSource() {
    const dest=document.getElementById(location.hash.slice(1));
    if(dest?.matches('#materials details')){
      dest.open=true;
      dest.scrollIntoView();
    }
    refresh();
  }
  addEventListener('hashchange',showSource);
  all('main article a[href^="#source-"]').forEach(a=>a.addEventListener('click',()=>{ lookup(a).open = true; }));
  showSource();
  sync();

  const index=[];
  for (const section of chapters) {
    let label=section.getAttribute('aria-label');
    let anchor=section.id;
    for (const el of section.querySelectorAll('h1,h2,h3,p,tr,li,pre,figcaption')) {
      if (el.matches('p') && el.closest('li')) continue;
      if (el.matches('h2,h3')){
        label=section.getAttribute('aria-label')+' / '+el.textContent;
        anchor=el.id;
      }
      const text=el.textContent.replace(/\s+/g,' ').trim();
      index.push({el,text,anchor,label});
    }
  }
  let highlightTimer;
  let list=[];
  let chosen=-1;
  function select(i,scroll) {
    if (!list.length) return;
    if (chosen>=0) list[chosen].setAttribute('aria-selected','false');
    chosen=(i+list.length)%list.length;
    list[chosen].setAttribute('aria-selected','true');
    input.setAttribute('aria-activedescendant',list[chosen].id);
    if (scroll) list[chosen].scrollIntoView({block:'nearest'});
  }
  function find() {
    results.replaceChildren();
    list=[];
    chosen=-1;
    input.removeAttribute('aria-activedescendant');
    const q=input.value.trim().toLowerCase();
    if (!q) {
      $('#summary').textContent='查找章节、正文和表格。用上下键选择，按回车跳转。';
      return;
    }
    for (const {el,text,anchor,label} of index) {
      const n=text.toLowerCase().indexOf(q);
      if(n<0) continue;
      const link=document.createElement('a');
      link.href='#'+anchor;
      link.id='match-'+list.length;
      link.setAttribute('role','option');
      link.setAttribute('aria-selected','false');
      const title=document.createElement('small');
      const mark=document.createElement('mark');
      title.textContent=label;
      mark.textContent=text.slice(n,n+q.length);
      link.append(title,(n>24?'…':'')+text.slice(Math.max(0,n-24),n),mark,
        text.slice(n+q.length,n+q.length+42)+(text.length>n+q.length+42?'…':''));
      link.onclick=e=>{
        e.preventDefault();
        finder.close();
        document.querySelector('.focused')?.classList.remove('focused');
        clearTimeout(highlightTimer);
        history.replaceState(null,'','#'+anchor);
        el.classList.add('focused');
        el.setAttribute('tabindex','-1');
        el.focus({preventScroll:true});
        el.scrollIntoView({block:'center',inline:'nearest'});
        highlightTimer=setTimeout(()=>el.classList.remove('focused'),3600);
      };
      list.push(link);
      results.append(link);
    }
    $('#summary').textContent=list.length?'找到 '+list.length+' 处，按回车查看所选内容。':'没有匹配内容。可试试「铜楔」或「双杯」。';
    results.scrollTop=0;
    select(0,false);
  }
  function openSearch() {
    menuState(false);
    if (!finder.open) finder.showModal();
    input.focus();
    input.select();
    find();
  }
  $('#search').onclick=openSearch;
  $('#exit-search').onclick=()=>finder.close();
  $('#print').onclick=()=>window.print();
  finder.addEventListener('click',e=>{
    const r=finder.getBoundingClientRect();
    if(e.target===finder && (e.clientX<r.left || e.clientX>r.right || e.clientY<r.top || e.clientY>r.bottom)) finder.close();
  });
  input.addEventListener('input',find);
  input.addEventListener('keydown',e=>{
    if (e.isComposing) return;
    if(e.key==='ArrowDown'||e.key==='ArrowUp'){
      e.preventDefault();
      select(chosen+(e.key==='ArrowDown'?1:-1),true);
    } else if(e.key==='Enter' && list.length) list[chosen].click();
  });
  addEventListener('keydown',e=>{
    if(e.isComposing) return;
    if(e.key==='Escape' && finder.open) {
      e.preventDefault();
      finder.close();
      return;
    }
    if(e.key==='Escape' && document.body.classList.contains('open')) $('#dismiss').click();
    if(((e.metaKey||e.ctrlKey) && e.key.toLowerCase()==='k') || (e.key==='/' && !finder.open)) {
      e.preventDefault();
      openSearch();
    }
  });
}

const output = await embed(`<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer">
<title>晋水崇影 · 完整游戏策划案</title>
<style>${css}</style>
</head>
<body>
<a class="skip" href="#chapter-00">跳到正文</a>
<aside id="shelf">
  <a class="mast" href="#chapter-00" aria-label="晋水崇影，返回首页">${waves}<b>晋水崇影</b></a>
  <button id="dismiss" type="button" aria-label="关闭目录">${close}</button>
  <nav id="contents" aria-label="章节目录">${toc}</nav>
  <footer><a href="#materials">随册资料</a>
    <progress id="progress" max="100" value="0" aria-label="阅读进度"></progress><span id="percent">0%</span></footer>
</aside>
<div id="veil"></div>
<div id="page">
  <div class="toolbar"><div class="bar">
    <button id="browse" type="button" aria-label="章节目录" aria-controls="shelf" aria-expanded="false">${menu}<span>目录</span></button>
    <div class="crumb"><span>游戏策划案</span><b id="heading">策划总览</b></div>
    <button id="search" type="button" aria-label="全文检索">${magnifier}<span>全文检索</span><kbd>/</kbd></button>
    <button id="print" type="button" aria-label="打印全册">${printer}<span>打印</span></button>
  </div></div>
  <main>
    ${sections.map(c=>c.content).join('\n')}
    <section id="materials"><h2>随册资料</h2>
      <p>下列工程文件保留生成本册时的原文，离线可查阅。打印全册时只输出策划正文。</p>${appendices}
    </section>
    <footer class="end">${waves}<a href="#chapter-00">回到卷首 ↑</a></footer>
  </main>
</div>
<dialog id="finder" aria-label="全文检索">
  <div class="search-line">${magnifier}
    <input type="search" id="term" placeholder="在完整策划案中查找" aria-label="检索正文" role="combobox" aria-autocomplete="list" aria-controls="results" aria-expanded="true" autocomplete="off" autofocus>
    <button id="exit-search" type="button" aria-label="关闭检索">${close}</button>
  </div>
  <p id="summary" role="status"></p>
  <div id="results" role="listbox" aria-label="搜索结果"></div>
</dialog>
<script>(${restorePhotos.toString()})(${decode85.toString()},${JSON.stringify(digits85)});</script>
<script>(${reader.toString()})();</script>
</body>
</html>`);
assert(!output.includes("__capture_") && Buffer.byteLength(output)<100*1024*1024);

const ids = [...output.matchAll(/\sid="([\w-]+)"/g)].map(m=>m[1]);
assert.equal(ids.length,new Set(ids).size,'Duplicate anchor');
for (const [,target] of output.matchAll(/href="#([^"]+)"/g)) assert(ids.includes(target),'Unresolved #'+target);
assert.equal((output.match(/<table\b/g)||[]).length,tableCount);
assert.equal((output.match(/<img\b/g)||[]).length,62);
assert(output.includes('id="wardens"') && output.includes('id="cups"'),'Missing gameplay figures');
assert(!/src=["']https?:/i.test(output),'Remote media dependency');
writeFileSync(book,output+'\n');
console.log('Built '+book+' · '+sections.length+' chapters · '+tableCount+' tables · '+footnotes.size+' sources');


if(process.argv.includes('--check')){
  const playwright = await load('playwright');
  const { chromium } = playwright.default || playwright;
  const mac = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
  const browser = await chromium.launch({
    headless:true,executablePath:process.env.CHROME_BIN || (existsSync(mac)?mac:undefined)
  });
  try {
    const page = await browser.newPage({viewport:{width:1380,height:915}});
    const errors = [];
    page.on('pageerror',err=>errors.push(err.message));
    page.on('request',req=>{if (/^https?:/.test(req.url())) errors.push(req.url());});
    page.setDefaultTimeout(6000);
    const snapshot = async label => {
      if(process.argv.includes('--preview')) console.log('Preview '+label+' '+ (await page.screenshot({type:'jpeg',quality:64})).toString('base64'));
    };
    const stats = async()=>page.evaluate(()=>({
      width:innerWidth, overflow:document.documentElement.scrollWidth-innerWidth,
      tables:document.querySelectorAll('main article table').length,
      bodyRows:[...document.querySelectorAll('tbody tr')].length,
      brokenRows:[...document.querySelectorAll('tbody tr')].filter(tr=>tr.cells.length!==tr.closest('table').tHead.rows[0].cells.length).length,
      brokenLinks:[...document.querySelectorAll('a[href^="#"]')].filter(a=>!document.getElementById(a.hash.slice(1))).length,
      images:[...document.images].every(i=>i.complete&&i.naturalWidth>0),
      headings:[...document.querySelectorAll('article h1')].map(h=>h.textContent),
    }));
    await page.goto(pathToFileURL(book).href);
    const screen = await stats();
    console.log(screen);
    assert.deepEqual(screen.headings,sections.map(s=>s.title));
    assert.equal(screen.tables,tableCount);
    assert(screen.images && !screen.overflow && !screen.brokenRows && !screen.brokenLinks);
    await snapshot('cover');
    await page.click('.entry a[href="#chapter-01"]');
    await page.waitForSelector('#chapter-01 h2');
    await page.waitForFunction(()=>document.getElementById('heading').textContent.includes('角色'));
    await snapshot('character');
    await page.click('.entry a[href="#chapter-02"]');
    await page.locator('.sub a').filter({hasText:'B2'}).first().click();
    await page.waitForFunction(()=>Array.from(document.querySelectorAll('.sub [aria-current]')).some(el=>el.textContent.includes('B2')));
    await snapshot('puzzle');
    await page.keyboard.press('/');
    await page.fill('#term','双杯');
    assert(await page.locator('#results a').count()>1,'No puzzle search matches');
    await page.keyboard.press('ArrowDown');
    await page.keyboard.press('Enter');
    assert(await page.locator('.focused').innerText().then(s=>s.includes('双杯')));
    await page.click('#search');
    await page.fill('#term','不应出现这段文字123456');
    assert(await page.locator('#summary').innerText().then(s=>s.includes('没有匹配')));
    await page.keyboard.press('Escape');
    await page.click('.prose a[href^="#source-"]');
    assert(await page.locator('#materials details[open]').count()>=1);
    await page.click('.entry a[href="#chapter-00"]');
    for (const width of [1024,820,390,320]){
      await page.setViewportSize({width,height:800});
      assert.equal((await stats()).overflow,0,'Overflow at '+width);
      if(width===390) await snapshot('mobile');
    }
    await page.click('#browse');
    await page.click('.entry a[href="#chapter-03"]');
    await page.waitForFunction(()=>document.getElementById('heading').textContent.includes('首领'));
    assert(!await page.isVisible('#shelf'));
    await page.emulateMedia({media:'print'});
    await page.setViewportSize({width:666,height:932});
    assert(!await page.isVisible('#shelf')&&!await page.isVisible('.toolbar'));
    const tooWide = await page.evaluate(()=>[...document.querySelectorAll('.table-frame,article pre')].filter(node=>node.scrollWidth>node.clientWidth+1).length);
    assert.equal(tooWide,0,'Some print tables or preformatted lines clip');
    const pdf = await page.pdf({preferCSSPageSize:true,printBackground:false});
    assert(pdf.length>300000);
    const pages=(pdf.toString('latin1').match(/\/Type\s*\/Page\b/g)||[]).length;
    assert(pages>5);
    assert.deepEqual(errors,[]);
    console.log('OK · desktop, mobile, anchors, search, attachments, A4 print · '+pages+' pages');
  } finally { await browser.close(); }
}

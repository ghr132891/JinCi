#!/usr/bin/env node
// From the project root: node Tools/qingbo_compare.mjs --start=Flowers --focus=Flowers,Cypress,Glint [--check]
// For the 1.52 shallow pools: node Tools/qingbo_compare.mjs --quanting [--check]
// For the 1.53 cypresses: node Tools/qingbo_compare.mjs --baiyin [--check]
// For the 1.54 banks and small trees: node Tools/qingbo_compare.mjs --linting [--check]
// For the 1.55 pond, lilies and reeds: node Tools/qingbo_compare.mjs --yihe [--check]
// Requires sharp. --check also uses Playwright and leaves proofs in Saved/<edition>/page.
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
const args = process.argv.slice(2);
const quanting = args.includes('--quanting');
const baiyin = args.includes('--baiyin');
const linting = args.includes('--linting');
const hanfang = args.includes('--hanfang');
const qingjie = args.includes('--qingjie');
const suhen = args.includes('--suhen');
const taigen = args.includes('--taigen');
const qinglu = args.includes('--qinglu');
const qiye = args.includes('--qiye');
const qiuying = args.includes('--qiuying');
const qiuzhi = qiuying || args.includes('--qiuzhi');
const yanbo = qiuzhi || args.includes('--yanbo');
const yunbo = yanbo || args.includes('--yunbo');
const lanxiu = yunbo || args.includes('--lanxiu');
const puying = lanxiu || args.includes('--puying');
const xili = puying || args.includes('--xili');
const yuyuan = xili || args.includes('--yuyuan');
const yanying = yuyuan || args.includes('--yanying');
const yingling = yanying || args.includes('--yingling');
const baigu = yingling || args.includes('--baigu');
const yuancui = baigu || args.includes('--yuancui');
const cuiyu = yuancui || args.includes('--cuiyu');
const shuying = cuiyu || args.includes('--shuying');
const lianjing = args.includes('--lianjing');
const jianbo = shuying || lianjing || args.includes('--jianbo');
const blades = jianbo || qiye || qinglu;
const ground = blades || taigen;
const paving = qingjie || suhen || ground;
const modern = hanfang || paving;
const taiting = args.includes('--taiting');
const chengting = taiting || args.includes('--chengting');
const yihe = chengting || args.includes('--yihe');
assert([quanting,baiyin,linting,hanfang,qingjie,suhen,taigen,qinglu,qiye,qiuying,args.includes('--qiuzhi'),args.includes('--yanbo'),args.includes('--yunbo'),args.includes('--lanxiu'),args.includes('--puying'),args.includes('--xili'),args.includes('--yuyuan'),args.includes('--yanying'),args.includes('--yingling'),args.includes('--baigu'),args.includes('--yuancui'),args.includes('--cuiyu'),args.includes('--shuying'),lianjing,args.includes('--jianbo'),taiting,args.includes('--chengting'),args.includes('--yihe')].filter(Boolean).length <= 1, '每次仅能指定一个对照版本');
const pools = modern || quanting || baiyin || linting;
const verifyBeds = pools || yihe;
const [edition, version, name] = qiuying ? ['Qiuying','1.79','秋影'] : qiuzhi ? ['Qiuzhi','1.78','秋枝'] : yanbo ? ['Yanbo','1.77','檐波'] : yunbo ? ['Yunbo','1.76','云波'] : lanxiu ? ['Lanxiu','1.75','岚岫'] : puying ? ['Puying','1.74','蒲影'] : xili ? ['Xili', '1.73', '溪砾'] : yuyuan ? ['Yuyuan', '1.72', '雨垣'] : yanying ? ['Yanying', '1.71', '檐影'] : yingling ? ['Yingling', '1.70', '映伶'] : baigu ? ['Baigu', '1.69', '柏骨'] : yuancui ? ['Yuancui', '1.68', '远翠'] : cuiyu ? ['Cuiyu', '1.67', '翠羽'] : shuying ? ['Shuying', '1.66', '疏影'] : lianjing ? ['Lianjing', '1.65', '敛景'] : jianbo ? ['Jianbo', '1.64', '鉴波'] : qiye ? ['Qiye', '1.63', '栖叶'] : qinglu ? ['Qinglu', '1.62', '青露'] : taigen ? ['Taigen', '1.61', '苔根'] : suhen ? ['Suhen', '1.60', '溯痕'] : qingjie ? ['Qingjie', '1.59', '青阶'] : hanfang ? ['Hanfang', '1.58', '含芳'] : taiting ? ['Taiting', '1.57', '苔汀']
  : chengting ? ['Chengting', '1.56', '澄汀'] : yihe ? ['Yihe', '1.55', '漪荷']
  : linting ? ['Linting', '1.54', '林汀'] : baiyin ? ['Baiyin', '1.53', '柏荫']
  : quanting ? ['Quanting', '1.52', '泉汀'] : ['Qingbo', '1.51', '清波'];
const temporary = join(root, 'Saved', edition, 'page');
const output = join(review, 'JinCi-' + edition + '-' + version + '.html');
const require = createRequire(import.meta.url);
function dependency(name) {
  const runtime = join(homedir(), '.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
  return require(require.resolve(name, { paths: [root, runtime] }));
}
const sharp = dependency('sharp');

// The gallery has an editorial order independent of the UE capture sequence.
const poolShots = [
  ['Cypress', '柏树根际', '中景', '沿树根向外看低草和石块与铺地的衔接。'],
  ['Avenue', '南院池柏', '中景', baiyin ? '沿树干向上看侧枝如何分叉，再看叶簇之间透出的天空。' : '看柏树右侧的池面怎样映出岸边的明暗变化。'],
  ['North', '北侧庭园', '远景', '沿台阶两侧查看树下和临水处的植被色泽。'],
  ['South', '南侧庭园', '远景', '比较铺石、树影和水面之间的色差。'],
  ['Marker', '池边刻度', '水岸', '从对岸的刻度碑向下看，留意水中碑影与两侧树影的交界。'],
  ['Pavilion', '亭边水色', '水面', '看亭柱的倒影怎样在睡莲旁随水纹断开。'],
  ['Mirror', '水镜台前', '水面', '沿着石岸看浅池中的树影，再对照浮叶四周的亮暗变化。'],
  ['Springs', '南院三池', '全景', '从蒲草旁望向远处的柏树，比较三座浅池的水色。'],
];
const yunboShots = [
  ['RippleRange','长池映山','全景','从岸边的睡莲往上看，检查池面上的云、山、院墙和柏影。'],
  ['LongSky','中轴云影','水面','核对两侧石岸、中轴水色与云块边缘。'],
  ['EastWater','回望东池','水面','转向东侧，检查低处院墙和日光高亮。'],
  ['NorthWater','北院波光','水面','沿亭前水面检查波纹和树影。'],
  ['VeilPool','花下薄云','近景','查看睡莲根部、叶影和倒映的云层。'],
  ['Springs','南院三池','游玩','对应性能采样的固定机位。'],
  ['SouthRange','南院远山','全景','从浅池看屋檐、小柏和山坡的关系。'],
  ['Twin','隔水看柏','水面','检查柏树倒影与远处天空的交叠。'],
  ['Slate','水草根部','近景','确认根部和水下卵石仍能看清。'],
  ['Marker','南院水碑','游玩','检查水碑轮廓及刻度的可读性。'],
  ['Pavilion','北院石台','游玩','复核台基和柱影。'],
  ['Mirror','沿路浅池','水面','检查岸线和门洞。'],
  ['Waterline','贴水看莲','水面','观察低视角的天光和叶片交界。'],
  ['Bloom','睡莲花心','近景','对照花瓣下方的暗部。'],
  ['BackRush','隔叶看水','近景','检查穗头与水碑倒影。'],
  ['Gravel','水下卵石','近景','观察俯视时折射的石底。'],
  ['Still','浅水俯看','近景','留意水深渐变和池底纹理。'],
  ['StageMirror','水镜台','游玩','单独复核教学浅池。'],
  ['North','北院','游玩','查看听音砖和阶前通道。'],
  ['South','南院','游玩','从入口查看刻度碑与岸线。'],
];
const porticoes = [
  ['OfferingPool','隔水望献殿','水面','沿中轴看门环、灯影和双排檐柱，检查水面和实景能否对齐。'],
  ['StagePool','水镜台重檐','水面','从长池望向水镜台，核对两层屋檐之间的深色楼身和门洞。'],
  ['PorchPool','北亭灯影','水面','看梁底与前后两排柱子的衔接，留意灯影随波纹的变化。'],
  ['SidePool','斜看院门','游玩','从古柏旁斜望院门，检查两排柱子的错位和屋檐转角。'],
  ['ReturnPool','回望山门','游玩','沿池岸向东看，核对门背和门洞透出的天光。'],
];
const goldViews = [
  ['Gold','北院金叶','近景','从枝根沿分杈看向树冠，检查主枝弧度和内膛透光。'],
  ['Fan','叶下仰望','近景','查看独立扇叶的边缘、中央裂口和细枝转折。'],
  ['AmberBole','树干近看','近景','对照根部起伏、树皮明暗与分杈下缘。'],
  ['AutumnBank','隔池望树','游玩','沿北池看完整树冠轮廓和听音机关。'],
  ['SouthFan','南院秋色','游玩','检查檐角前受光叶与阴面枝条的颜色。'],
  ['GateFan','山门回望','游玩','从步道看低枝、山门和天光之间的空隙。'],
];
const goldPools = [
  ['GoldPool','北池双树','水面','看金叶和青柏两种树冠如何衔接各自的树干。'],
  ['SouthGold','南院晴波','水面','对照石拱门旁的黄叶和远端池壁。'],
  ['StageGold','台前秋色','水面','看水镜台灯影、门洞和叶簇的前后关系。'],
  ['GateGold','山门倒影','水面','回望山门，检查莲叶前后的倒影。'],
  ['FanWater','水中枝杈','近景','从低处看水波如何切开树干、枝杈和树冠。'],
];
const shots = (qiuying ? [
  ...goldPools, ...porticoes,
  ...['AutumnBank','Gold','Fan'].map(key=>goldViews.find(([id])=>id===key)),
  ...['LongSky','RippleRange','NorthWater','EastWater','VeilPool','Springs','Slate','North','South']
    .map(key=>yunboShots.find(([id])=>id===key)),
] : qiuzhi ? [
  ...goldViews, ...porticoes, yunboShots.find(([id])=>id==='SouthRange'),
  ['Pine','小柏全貌','游玩','复核旁侧常绿树的形态。'],
  ['Needle','柏叶近景','近景','确认柏叶形状和枝干保持原状。'],
  ...['North','South','Springs'].map(name=>yunboShots.find(([id])=>id===name)),
] : yanbo ? [
  ...porticoes, yunboShots[1], yunboShots[0], yunboShots[3], yunboShots[2],
  ...yunboShots.slice(4).filter(([id]) => !['Waterline','Bloom','Still'].includes(id)),
] : yunbo ? yunboShots : lanxiu ? [
  ['WestRange','中轴望山','全景','沿石道看殿顶后方的山谷，留意中轴视线。'],
  ['SouthRange','南院远山','全景','从浅池看屋檐、小柏和山坡之间的明暗层次。'],
  ['NorthRange','北院亭后','全景','观察山脊在树冠和檐角间的轮廓。'],
  ['EastPlain','回望东门','全景','背对西山，复核东侧开阔的天际和日轮。'],
  ['WestCloud','岭上薄云','远景','观察远近几道山坡的色温和云层的明暗。'],
  ['Springs','南院三池','游玩','对应性能采样的固定机位。'],
  ['North','北院','游玩','检查听音砖和亭前柱廊的可读性。'],
  ['South','南院','游玩','检查水碑和池边通道。'],
  ['StageMirror','水镜台','游玩','观察门洞内外的明暗关系。'],
  ['Marker','南院水碑','游玩','复核刻度碑的轮廓。'],
  ['Pavilion','北院石台','游玩','检查石台与隔岸远景。'],
  ['Mirror','沿路浅池','水面','检查铺石和岸线。'],
  ['Twin','隔水看柏','水面','留意池心波纹和倒影是否变化。'],
  ['Slate','水草根部','近景','复核根部和池底交界。'],
  ['BackRush','隔叶看水','近景','检查近景穗头与水碑倒影。'],
] : xili ? [
  ['Gravel','池底卵石','近景','俯看青绿浅水，核对卵石轮廓、亮面与阴影。'],
  ['Bend','岸石转角','近景','观察两条石岸相交的位置与石缝倒影。'],
  ['WetEdge','贴岸水线','近景','平视水线，检查湿痕、石缝和倒影。'],
  ['Still','临岸俯看','水面','对照由浅入深的水色和池底颗粒。'],
  ['Narrow','中轴窄池','游玩','检查岸石与铺地接缝、浅岸和池心的过渡。'],
  ['LotusRock','池心花影','水面','复核池心睡莲与水面接触处。'],
  ['Slate','菖蒲根部','近景','看石岸、叶片、水下卵石和岸边暗部。'],
  ['Twin','隔水看柏','水面','沿池心检查树影和水波。'],
  ['Marker','南院水碑','游玩','查看刻度碑附近的反光和读图空间。'],
  ['Pavilion','北院石台','水面','检查石台与柱影。'],
  ['Mirror','沿路浅池','游玩','斜看长岸上的分块和临池视线。'],
  ['Springs','南院三池','游玩','对应性能复测的固定机位。'],
  ['Waterline','浮叶低视角','水面','检查贴水视角的反光。'],
  ['Bloom','睡莲特写','近景','确认花瓣和小水波未被新池底遮挡。'],
  ['Corner','小柏池角','近景','核对树脚、池角和水面的衔接。'],
  ['North','北院','游玩','查看听音砖与台阶间的通行路线。'],
  ['South','南院','游玩','复核水碑和池边通道。'],
  ['StageMirror','水镜台','游玩','复核独立的教学浅池。'],
  ['Echo','纸偶倒影','近景','检查金环与纸偶倒影。'],
  ...(puying ? [
    ['Spikes','褐穗迎光','近景','观察圆茎与穗头相接的位置、穗尖和背光侧。'],
    ['FanRush','叶片折脊','近景','沿弧形长叶查看叶脉、卷边与枯尖。'],
    ['Sheath','水下叶鞘','近景','检查叶鞘在暗部的层次和触水位置。'],
    ['BackRush','隔叶看水','游玩','从岸边看叶丛、睡莲和水碑倒影的前后关系。'],
  ] : []),
] : shuying && !yingling ? [
  ['Pine','池畔小柏','游玩','看树冠下沿、横伸枝条和浅池之间的留白。'],
  ['Needle','柏叶近看','近景',cuiyu ? '沿右侧向光的小枝，观察叶翼从根部向外翻卷的形态。' : '沿左下方伸向水面的枝梢看分叉，再看右侧叶片的卷曲。'],
  ['Crook','侧枝分岔','近景','观察枝条从主干伸出时的弧度和树皮的纹理走向。'],
  ['Canopy','叶冠内侧','近景','在树下看叶簇的层次与背光面。'],
  ['ShadeTree','南院石路','游玩','对照步道上的树影和树冠轮廓。'],
  ['Rim','向光枝梢','中景',cuiyu ? '沿天空和屋角查看逆光的短梢、叶隙和枝端轮廓。' : '从另一侧观察树梢和外墙间的轮廓。'],
  ['Trunk','根部','近景','对照树干下部的曲线与接地位置。'],
  ['Gold','北院黄叶','中景','确认原有金色树冠与庭院背景保持一致。'],
  ['StageMirror','水镜台','游玩','看纸偶两侧的树冠和通往献殿的石路。'],
  ['Echo','台前倒影','水面','复核浅水金环与檐下倒影。'],
  ['North','北院','游玩','检查听音砖和台阶入口是否清晰。'],
  ['South','南院','游玩','看树下灯笼、石路与临池空地之间的关系。'],
] : jianbo ? [
  ['StageMirror','走近戏台','游玩',lianjing ? '对照台前石路上的侧光和树影。' : '沿中轴看匾额、纸偶和水面上反射的梁柱。'],
  ['Echo','纸偶脚下','近景','观察纸偶金环、水下石板与柱影的明暗关系。'],
  ['Apron','台前浅水','水面','低机位侧看水底石缝、倒影和细波。'],
  ['Lip','池沿','近景','检查石沿与水面相接处的压暗和反光。'],
  ['Carving','倒字拓片','游玩','检查水边拓印道具和石面倒字。'],
  ['SideStage','侧望台前','游玩','沿池边看树木和两侧院墙的反射。'],
  ['Overhang','檐下','水面','低角度检查近处水纹和远处通行空间。'],
  ['ReturnStage','回望山门','游玩','从戏台下回望纸偶和来路。'],
  ['Slate','蒲草','水面','复核南院浅池的菖蒲。'],
  ['Twin','隔水看柏','水面','复核树位与原有池面倒影。'],
  ['North','北院','游玩','检查听音砖前的视线。'],
  ['South','南院','游玩','检查三座小池的空间关系。'],
  ...(yanying ? [
    ['GateShade','山门内外','游玩','观察门洞内外的亮度变化和石路上的阴影。'],
    ['EaveLight','台后逆光','游玩','核对台后屋檐、檐柱与地面的投影。'],
    ['WingPath','北侧门洞','游玩','对照廊下石路、远墙与两侧柱脚的明暗。'],
    ['RoofEdge','侧看檐下','近景','检查灯座、石缝和檐柱下的阴影。'],
    ['LongShade','戏台长影','游玩','检查斜照下墙面和石路上的阴影边缘。'],
  ] : []),
  ...(yuyuan ? [
    ['WallPath','沿墙望去','游玩','观察廊墙在斜视角下的瓦口、砖脚及石道。'],
    ['Drip','瓦当与滴水','近景','从檐下观察筒瓦末端的圆边与尖形滴水。'],
    ['Coping','双坡压顶','近景','查看两侧瓦垄和脊瓦的衔接。'],
    ['Lime','灰泥墙面','近景','由墙根向上看青砖、苔斑与雨痕。'],
    ['Plinth','墙脚与墩柱','近景','检查青砖错缝、墩座和压条。'],
    ['ReturnWall','院内回望','游玩','在墙的背光面看门洞是否清晰。'],
  ] : []),
] : blades ? [
  ...(qiye ? [['Litter', '石上秋叶', '近景', '贴近铺石观察落叶的叶柄、卷边、侧脉和接地阴影。']] : []),
  ['Fibres', '叶尖与叶脊', '近景', '查看向阳长叶的弯曲轮廓，以及苔沿和铺石之间的接缝。'],
  ['Buttress', '山门柏下', '近景', '退后看弯叶、细草、花茎和老柏根须的高低关系。'],
  ['Moss', '背光苔缘', '近景', '顺着铺石缝查看背光的苔沿和零星的新芽。'],
  ['VergeRoot', '道旁柏影', '游玩', '对照树影下的土带轮廓和行走空间。'],
  ['Fork', '浅渠东岸', '近景', '沿岸侧看草叶与石沿的距离。'],
  ['Creek', '南院东池', '水面', '核对水边柏树下的地被是否越过池沿。'],
  ['Landing', '池西老柏', '近景', '观察池西侧草丛和岩石的交叠。'],
  ['Lantern', '庭中树荫', '近景', '比较暗部叶脊和根须的明暗。'],
  ['Trunk', '庭树', '近景', '从花草之间查看细枝、叶片和树干。'],
  ...(qiye ? [['PoolEdge', '碎苔入石', '近景', '侧看池沿土丘，观察苔点、砂砾和石板之间的过渡。']] : []),
  ['Verge', '池边野花', '近景', '对照池边低草，核对花朵和倒影。'],
  ['Slate', '水中蒲草', '水面', '从水侧看细叶弧线与水面交接。'],
  ['Twin', '隔水看柏', '水面', '核对远岸草木的轮廓和倒影。'],
  ['North', '北院', '游玩', '核对听音砖和亭子的可见度。'],
  ['South', '南院', '游玩', '核对入口到三池的游玩视线。'],
] : taigen ? [
  ['Buttress', '山门老柏', '近景', '从向阳面看分叉根、苔垫和落叶在石道边缘形成的轮廓。'],
  ['Fibres', '林下近看', '近景', '贴近土面，观察枝叶之间透出的光线。'],
  ['VergeRoot', '道旁柏影', '游玩', '观察柏树周围的斑驳阴影和铺石过渡。'],
  ['Fork', '浅渠东岸', '近景', '沿岸侧看土带与渠边，比较古柏移向陆地后的留白。'],
  ['Moss', '苔与石', '近景', '对照苔团、细草和碎石在柏根下的分布。'],
  ['Trough', '第二道渠', '水面', '检查柏根是否还从石沿伸进水里。'],
  ['Creek', '南院东池', '水面', '检查第三座浅池的压顶与树根能否清楚分开。'],
  ['Terrace', '北院台阶', '游玩', '沿台侧柏树复核坡道旁的通行空间。'],
  ['Landing', '池西老柏', '近景', '查看池西侧根系与岩石的交叠。'],
  ['Lantern', '庭中树荫', '近景', '在阴影中看根系和苔丛之间的明暗。'],
  ['Twin', '隔水看柏', '水面', '检查远岸种植带和水面倒影。'],
  ['Springs', '三座浅池', '游玩', '查看水边的树与量泉机关之间的视线。'],
  ['North', '北院', '游玩', '核对听音砖和亭子的可见度。'],
  ['South', '南院', '游玩', '核对入口到三池的游玩视线。'],
] : suhen ? [
  ['Channel', '循石道近渠', '游玩', '从山门望向水镜台。看墨迹在过渠前能否辨认。'],
  ['InkPair', '两道墨痕', '近景', '沿着墨丝弯折的边缘观察水下的分叉和淡出的尾迹。'],
  ['SiltGauge', '渠尺与拓印台', '游玩', '靠近左侧渠尺，对照石面上的刻度与水里的墨迹。'],
  ['OnBank', '贴水看岸', '水面', '查看铜边和坡面接触水线时的明暗以及远处墙影。'],
  ['Stream', '清水渠底', '近景', '观察墨痕下方的卵石与细沙。短片的第三段在同一位置停留。'],
  ['Five', '第二道渠', '游玩', '在柏树倒影下辨认五道散开的墨痕。'],
  ['DarkRun', '转向水镜台', '游玩', '检查横穿第三道浅渠时坡道和对岸石道的辨识度。'],
  ['Nine', '浑水九痕', '水面', '观察第三道渠中的深色墨迹和变暗的渠底。'],
  ['WestBank', '柏影', '近景', '顺着渠边看倒影破碎处的波纹。'],
  ['GateRoad', '山门回看', '游玩', '对照远处的水渠与原有石板、柱脚和地面阴影。'],
] : qingjie ? [
  ['GateRoad', '山门石道', '游玩', '沿中轴看灰石的明暗层次和门内的光线过渡。'],
  ['Sill', '柱下旧石', '近景', '看板边倒角、磨圆的缺口和块面色差。'],
  ['LampFoot', '灯座沉影', '近景', '观察灯座下的积尘和周围小石板的接缝。'],
  ['Gauge', '渠外石沿', '近景', '看水渠两侧的深色潮痕如何过渡到干燥石面。'],
  ['Channel', '横渠', '游玩', '查看横渠的宽度和过渠方向能否一眼辨清。'],
  ['Porch', '廊下望殿', '游玩', '观察柱影里的地面层次和远处屋脊的轮廓。'],
  ['Junction', '穿门入院', '游玩', '看侧道的石板排列和尽头的机关。'],
  ['Crossway', '池间横道', '游玩', '沿水池望向对面院门，查看石纹重复和远景石缝。'],
  ['North', '北院', '游玩', '查看侧道、横道和花池之间的衔接。'],
  ['South', '南院', '游玩', '查看较亮的地面对树木和廊柱的衬托。'],
  ['Springs', '泉池', '水面', '沿池岸看浅池、植被和石板路的界面。'],
  ['Verge', '草缘', '近景', '观察低处地被下的石面色调。'],
  ['Slate', '临水', '近景', '从水边向回看铺石与压顶的接缝。'],
  ['Arch', '银杏下', '游玩', '查看树下的明暗和远处墙根的积尘。'],
] : hanfang ? [
  ['CourtBed', '庭中花圃', '近景', '对照同一片庭院阴影下宽叶的折面和花冠朝向。'],
  ['Petals', '花枝侧影', '近景', '看侧枝上稍稍合拢的花冠与主枝上的花朵。'],
  ['Causeway', '献殿望水', '游玩', '核对门外飞梁通道与远处屋顶的视线。'],
  ['Glint', '鱼沼波光', '水面', '主鱼沼保留苔汀水面，留意岸边的低矮灌木。'],
  ['Flowers', '阶前花丛', '近景', '沿新叶的中脉观察两侧翻卷的轮廓。'],
  ['Fern', '枝叶与花', '近景', '比较花心、花瓣边缘和叶背受光。'],
  ['Anthers', '花蕊', '近景', '看花丝顶端的金黄色花药和花瓣根部的渐变。'],
  ['Border', '北院花径', '中景', '检查花丛与亭台的相对位置和遮挡。'],
  ['Pool', '蒲穗临水', '水面', '留意菖蒲背后的池面和对岸倒影。'],
  ['Ripple', '浮叶涟漪', '水面', '对照从浮叶边缘展开的水纹与倒影。'],
  ['Bloom', '浅池睡莲', '近景', '留意花影与弯曲叶缘的接水处。'],
  ['Waterline', '浮叶与碑影', '水面', '比较水中刻度碑轮廓和贴水植物。'],
  ...['Marker', 'Springs', 'North', 'South'].map(id => poolShots.find(s => s[0] === id)),
] : yihe ? [
  ['Lily', '鱼沼睡莲', '近景', '从花瓣的轮廓看到浮叶边缘，留意花和叶在水面投下的影子。'],
  ['Heart', '睡莲花心', '近景', '比较花蕊的疏密，看看内外两层花瓣怎样交叠。'],
  ['Pad', '浮叶叶脉', '近景', '沿叶脉从叶心看到缺口，观察叶缘翘起处的水光。'],
  ['Bud', '水上花苞', '近景', '顺着花梗往上看，比较萼片和花瓣的弧度。'],
  ['Rushes', '岸边蒲穗', '近景', '看蒲穗、细茎与长叶的高低变化，再看叶间透出的水面。'],
  ['Reed', '丛生菖蒲', '近景', '从根部沿叶脊看到叶尖，比较直立的新叶和向外弯垂的老叶。'],
  ['Trail', '石岸挂藤', '近景', '沿石缝向下看，观察叶柄如何接到弯曲的藤茎上。'],
  ['Veil', '临水垂叶', '近景', '对照垂叶的卷曲和透光处，再看叶尖与石面的距离。'],
  ...(taiting ? [
    ['Coping', '石缘苔簇', '近景', '观察压顶石缝附近的苔簇、水痕和倒影。'],
    ['Ivy', '石缝藤叶', '近景', '沿叶柄看叶片的弯曲、叶脉与透光。'],
  ] : []),
  ['Glint', '鱼沼波光', '水面', '沿岸线看水中倒影，比较近处波纹与远处亮斑的大小。'],
  ['Wide', '庭院全景', '全景', '隔水望向殿前，观察浮叶和岸草在庭院中的分布。'],
  ['CourtBed', '庭中花圃', '中景', '回看石阶旁的花木，检查植株的位置和地面阴影是否一致。'],
  ...(chengting ? [
    ['Causeway', '献殿望水', '游玩', '按默认游玩机位看圣母殿倒影，比较远处水纹。'],
    ['Cross', '水上回望', '游玩', '沿飞梁方向看南岸，观察日光、涟漪和远处花簇。'],
    ['Balcony', '廊上俯视', '远景', '从高处看水边草丛的轮廓与浮叶的位置。'],
  ] : []),
  ['BankFull', '满水', '水岸', '看水线在岸石上落在哪里，再切换到退水中的同一机位。'],
  ['BankHalf', '退水中', '水岸', '对照石缝、垂藤和湿痕，留意水位下降后露出的岸壁。'],
  ['BankDry', '退水后', '水岸', '沿岸壁看藤叶的落点，检查退水后露出的石脚与池底。'],
  ...(taiting ? [['Masonry', '退水石壁', '水岸', '比较露出的石壁上雨痕、藻斑与旧水位的分布。']] : []),
] : linting ? [
  ['Pine', '南院小柏', '中景', '看枝梢怎样向三侧展开，留意树冠间隙和石面上的阴影。'],
  ['Needle', '鳞叶分叉', '近景', '顺着有厚度的细枝看三簇折叶，比较叶片遮住天空的面积。'],
  ['Gold', '北院金树', '中景', '远看金叶树冠的轮廓和深处的光影。'],
  ['Fan', '枝头扇叶', '近景', '比较叶缘的缺口与叶梗之间透出的天空。'],
  ['Trunk', '树干与根', '近景', '沿弯曲的树身看木纹，再观察根部与苔土的接触。'],
  ['Verge', '石隙草丛', '近景', '对照草丛倾斜的方向，以及老叶和新梢的色泽。'],
  ['Corner', '池角水线', '水岸', '沿石岸找接水的暗线，观察近岸短波如何改变石纹倒影。'],
  ['Slate', '浅岸石影', '水岸', '从水底砾石看向石栏，观察反光由近到远的变化。'],
  ['Arch', '隔院望树', '远景', '站在石道上看枝叶和院墙之间的空隙。'],
  ['Pool', '蒲草临水', '中景', '比较水边草叶的弯曲、株间的空隙和浅池颜色。'],
  ...poolShots.filter(([id]) => ['Cypress', 'North', 'South'].includes(id)),
  ['Twin', '池中树影', '水岸', '沿睡莲之间的水面看岸边短波与树影。'],
] : baiyin ? [
  ...poolShots,
  ['Bough', '侧柏横枝', '近景', '从粗枝看到细梢，比较鳞叶的朝向、疏密与枝间的空隙。'],
  ['Shade', '树下仰望', '仰视', '透过树冠看天空，留意枝条交叠处和受光的叶缘。'],
  ['Glade', '南院树冠', '远景', '退到院中，看树冠的外轮廓和高低错开的枝梢。'],
  ['Twin', '临水柏影', '水岸', '沿石岸向下看，比较岸上柏树与水中树影的形状。'],
] : quanting ? [
  ['CourtBed', '庭中花圃', '近景', '从石块的明暗交界看向苔土，再对照外层叶片的亮边。'],
  ['Flowers', '阶前花丛', '近景', '留意花瓣的暖色、叶脉与根部的暗部层次。'],
  ['Fern', '枝叶与花', '近景', '比较白花后方的石面纹理与斜向透光的叶片。'],
  ['Pool', '蒲穗临水', '中景', '观察蒲草根部与水线如何相接，再看穗尖后面的水纹。'],
  ...poolShots,
  ['Waterline', '浮叶与碑影', '水岸', '贴近水面看前景的浮叶和刻度碑倒影边缘的细波。'],
  ['Bloom', '睡莲', '近景', '看花瓣如何逐层展开，再看浮叶边缘与水面的接触处。'],
] : [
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
]).map(([id, title, group, note]) => ({ id, title, group, note }));
const ids = shots.map(s => s.id);
const W = 1600, H = 1000;
const options = {
  start: qiuying ? 'GoldPool' : qiuzhi ? 'Gold' : yanbo ? 'OfferingPool' : yunbo ? 'RippleRange' : lanxiu ? 'SouthRange' : puying ? 'BackRush' : xili ? 'Narrow' : yuyuan ? 'Drip' : yanying ? 'LongShade' : yingling ? 'Echo' : baigu ? 'Trunk' : yuancui ? 'StageMirror' : cuiyu ? 'Rim' : shuying ? 'Needle' : lianjing ? 'StageMirror' : jianbo ? 'Echo' : qiye ? 'Litter' : qinglu ? 'Fibres' : taigen ? 'Trough' : suhen ? 'InkPair' : qingjie ? 'GateRoad' : hanfang ? 'Flowers' : taiting ? 'Ivy' : chengting ? 'Causeway' : linting ? 'Gold' : baiyin ? 'Avenue' : quanting ? 'Bloom' : ids[0],
  focus: qiuying ? goldPools.map(([id]) => id) : qiuzhi ? goldViews.map(([id]) => id) : yanbo ? porticoes.map(([id]) => id) : yunbo ? ['RippleRange','LongSky','EastWater','NorthWater','VeilPool','Springs'] : lanxiu ? ['SouthRange','WestRange','NorthRange','EastPlain','WestCloud','Springs'] : puying ? ['BackRush','FanRush','Spikes','Sheath','Slate','Springs'] : xili ? ['Narrow','Gravel','Bend','WetEdge','Slate','Twin','Springs'] : yuyuan ? ['Drip','WallPath','Coping','Lime','Plinth','North'] : yanying ? ['LongShade','GateShade','EaveLight','WingPath','StageMirror'] : yingling ? ['Echo','StageMirror','Apron','ReturnStage','SideStage'] : baigu ? ['Trunk','Crook','Pine','Needle','Canopy'] : yuancui ? ['StageMirror','North','South','Pine','Needle'] : cuiyu ? ['Rim','Needle','Canopy','Pine','ShadeTree'] : shuying ? ['Needle','Crook','Pine','Canopy','ShadeTree'] : lianjing ? ['StageMirror','ReturnStage','North','South','Twin'] : jianbo ? ['StageMirror','Echo','Apron','Lip','ReturnStage'] : qiye ? ['Litter','Fibres','Buttress','PoolEdge','Verge'] : qinglu ? ['Fibres','Buttress','Moss','Verge','Slate'] : taigen ? ['Buttress','Trough','Creek','Moss','Landing'] : suhen ? ['InkPair', 'Stream', 'OnBank', 'Five', 'Nine'] : qingjie ? ['GateRoad', 'Sill', 'Channel', 'Junction', 'Crossway'] : hanfang ? ['CourtBed', 'Flowers', 'Anthers', 'Ripple', 'Waterline'] : taiting ? ['Ivy', 'Veil', 'Coping', 'BankHalf', 'Masonry'] : chengting ? ['Causeway', 'Wide', 'Cross', 'Balcony', 'Lily'] : yihe ? ['Lily', 'Heart', 'Reed', 'Glint', 'BankFull']
    : linting ? ['Gold', 'Fan', 'Pine', 'Verge', 'Corner']
    : baiyin ? ['Avenue', 'Bough', 'Shade', 'Glade', 'Twin']
    : quanting ? ['Bloom', 'Fern', 'Pool', 'Marker', 'Waterline'] : ['Flowers', 'Cypress', 'Glint'],
  check: false,
};
for (const arg of args) {
  if (arg === '--quanting' || arg === '--baiyin' || arg === '--linting' || arg === '--yihe' || arg === '--chengting' || arg === '--taiting' || arg === '--hanfang' || arg === '--qingjie' || arg === '--suhen' || arg === '--taigen' || arg === '--qinglu' || arg === '--qiye' || arg === '--jianbo' || arg === '--lianjing' || arg === '--shuying' || arg === '--qiuying' || arg === '--qiuzhi' || arg === '--yanbo' || arg === '--yunbo' || arg === '--lanxiu' || arg === '--puying' || arg === '--xili' || arg === '--yuyuan' || arg === '--yanying' || arg === '--yingling' || arg === '--baigu' || arg === '--yuancui' || arg === '--cuiyu') continue;
  if (arg === '--check') options.check = true;
  else if (arg.startsWith('--start=')) options.start = arg.slice(8);
  else if (arg.startsWith('--focus=')) options.focus = [...new Set(arg.slice(8).split(',').filter(Boolean))];
  else throw Error('未知选项 ' + arg);
}
for (const id of [options.start, ...options.focus]) assert(ids.includes(id), '未知机位 ' + id);
const digest = bytes => createHash('sha256').update(bytes).digest('hex');
const source = (side, file) => join(review, version, side, file);

function inspectPools(log, side, courtCount) {
  const old = quanting && side === 'before';
  const leaf = old ? 'M_QingboLeaf' : 'M_QuantingLeaf';
  const current = modern || linting && side !== 'before';
  const water = qiuying && side!=='before' ? 'M_QiuyingWater' : qiuzhi || (yanbo && side !== 'before') ? 'M_YanboWater' : yanbo || (yunbo && side !== 'before') ? 'M_YunboWater' : puying || (xili && side !== 'before') ? 'M_XiliWater' : paving || hanfang && side !== 'before' ? 'M_HanfangWater' : current ? 'M_LintingWater' : old ? 'M_Spring'
    : linting || (baiyin && side === 'after') ? 'M_BaiyinWater' : 'M_QuantingWater';
  if (linting || modern) {
    const grove = current ? 'M_LintingGrove' : 'M_BaiyinGrove';
    assert(log.includes('JC_BAIYIN_GROVE material=' + grove), side + ' 树冠材质不符');
    assert(log.includes('JC_LINTING_BARK material=' + ((yingling || (baigu && side !== 'before')) ? 'M_BaiguBark' : current ? 'M_LintingBark' : 'M_Bark')), side + ' 树皮材质不符');
    assert(log.includes('JC_BAIYIN_TREES count=20 nonblocking=20'), side + ' 柏树数量或碰撞异常');
    const evergreen = yuancui || (cuiyu && side !== 'before') ? 14560 : 10920;
    if (current) assert(log.includes('JC_LINTING_CROWN evergreen=' + evergreen + ' gold=6720 invalid=0'), side + ' 叶簇检查失败');
    assert.equal(log.includes('JC_LINTING_WALK jobs=10 '), modern ? side !== 'serial' : side === 'after', side + ' 预生成标记不符');
  }
  assert(log.includes('JC_QUANTING_POOLS count=9 material=' + water), side + ' 浅池材质不符');
  if (courtCount) assert(log.includes('JC_QUANTING_ZONE zone=court workers=0 material=' + leaf), side + ' 庭院材质不符');
  else assert(!log.includes('JC_QUANTING_ZONE zone=court '), side + ' 机位意外载入主庭院植被');
  assert(log.includes('JC_QUANTING_ZONE zone=walk workers=' + Number(!old && side !== 'serial') + ' material=' + leaf), side + ' 步道植被配置不符');
  const lilies = log.match(/JC_QUANTING_LILIES[^\r\n]*/g) || [];
  assert.deepEqual(lilies, old ? [] : ['JC_QUANTING_LILIES count=45 mesh=SM_QuantingLily collision=0'], side + ' 睡莲配置不符');
}

function inspectBeds(log, side) {
  const autumn = qiuying || qiuzhi && side!=='before';
  const litter = jianbo || (qiye && side !== 'before');
  if (yuancui) {
    if (!baigu && side === 'before') assert(!log.includes('JC_YUANCUI'));
    else if (autumn) {
      assert.match(log, /JC_YUANCUI_CHECK beds=10 verts=127680 far=85120 near=170240 bytes=\d+ hash=[\da-f]{8} invalid=0/);
      assert.match(log, /JC_YUANCUI enabled=1 far=(?:[1-9]|10) beds=10 saved=[1-9]/);
      assert(!log.includes('JC_YUANCUI enabled=0'));
    } else {
      assert.match(log, /JC_YUANCUI_CHECK beds=9 verts=122640 far=81760 near=140000 bytes=\d+ hash=[\da-f]{8} invalid=0/);
      assert.match(log, /JC_YUANCUI enabled=1 far=[1-9] beds=9 saved=[1-9]/);
      assert(!log.includes('JC_YUANCUI enabled=0'));
    }
  }
  if (shuying) {
    assert.deepEqual(log.match(/JC_SHUYING [^\r\n]+/g) || [], !cuiyu && side === 'before' ? [] :
      [autumn ? 'JC_SHUYING bark=168672 invalid=0' : (yingling || (baigu && side !== 'before')) ? 'JC_SHUYING bark=132240 invalid=0' : 'JC_SHUYING bark=111960 invalid=0']);
    assert(log.includes('JC_LIANJING trim=1') && !log.includes('JC_LIANJING trim=0'));
  }
  if (lianjing) {
    const trims = [...log.matchAll(/JC_LIANJING trim=(\d+) casts=(\d+) total=40/g)];
    assert(trims.length && trims.every(m => side === 'before' ? m[1] === '0' && +m[2] === 40 : m[1] === '1' && +m[2] > 0));
    if (side !== 'before') assert(trims.some(m => +m[2] < 40));
  }
  if (jianbo) {
    assert.deepEqual(log.match(/JC_JIANBO [^\r\n]*/g) || [], !shuying && !lianjing && side === 'before' ? [] :
      ['JC_JIANBO material=' + ((yanying || (yingling && side !== 'before')) ? 'M_YinglingWater' : 'M_JianboWater') + ' size=796x1008 collision=0']);
    if (yingling) {
      const poses = [...log.matchAll(/JC_YINGLING x=-19800\.0 y=0\.0 z=([\d.]+) nx=([\d.-]+)/g)];
      if (yanying) assert.deepEqual(log.match(/JC_YANYING [^\r\n]+/g) || [],
        !yuyuan && side === 'before' ? [] : ['JC_YANYING groups=2 instances=9']);
      if (xili) assert.deepEqual(log.match(/JC_XILI [^\r\n]+/g) || [], !puying && side === 'before' ? [] :
        ['JC_XILI pools=9 stones=714 triangles=39984 bank=M_XiliBank']);
      if (yuyuan) assert.deepEqual(log.match(/JC_YUYUAN [^\r\n]+/g) || [], !xili && side === 'before' ? [] :
        ['JC_YUYUAN walls=14 modules=344 lime=M_YuyuanLime collision=0 shadow=0']);
      if (!yanying && side === 'before') assert.equal(poses.length, 0);
      else {
        assert(poses.length >= 2 && poses.every(p => +p[1] >= 3605 && +p[1] <= 3617 && +p[2] < -.995));
        assert(new Set(poses.map(p => p[1])).size > 1, '纸偶未随角色动画更新');
      }
    }
  }
  if (blades) {
    const enabled = jianbo || qiye || side !== 'before';
    const rush = lanxiu || (puying && side !== 'before');
    if (yunbo) assert.deepEqual(log.match(/JC_YUNBO [^\r\n]*/g) || [],
      !qiuzhi && (yanbo ? side==='before' : side!=='before') ? ['JC_YUNBO pools=9 profile=1281x3 material=M_YunboWater'] : []);
    if (yanbo) assert.deepEqual(log.match(/JC_YANBO [^\r\n]*/g) || [],
      (qiuying ? side!=='before' : !qiuzhi && side==='before') ? [] : ['JC_YANBO pools=9 profile=1281x3 material=M_YanboWater']);
    if (qiuying) assert.deepEqual(log.match(/JC_QIUYING [^\r\n]*/g) || [],
      side==='before' ? [] : ['JC_QIUYING pools=9 profile=1281x3 material=M_QiuyingWater']);
    if (lanxiu) assert.deepEqual(log.match(/JC_LANXIU [^\r\n]*/g) || [],
      !yunbo && side === 'before' ? [] : ['JC_LANXIU ridges=3 triangles=53760 cloud=M_LanxiuVeil ready=1']);
    assert.deepEqual(log.match(/JC_PUYING [^\r\n]*/g) || [], rush ? ['JC_PUYING tufts=225 blades=2475 sheaths=900 heads=165'] : []);
    const leaf = rush ? 'M_PuyingLeaf' : litter ? 'M_QiyeLeaf' : 'M_QingluGrass';
    const moss = litter ? 25668 : 11808;
    assert.deepEqual(log.match(/JC_QIYE [^\r\n]*/g) || [], litter ? ['JC_QIYE leaves=1148 seams=36'] : []);
    assert.deepEqual(log.match(/JC_QINGLU [^\r\n]*/g) || [], enabled ? ['JC_QINGLU beds=41 blades=2870 batches=10 material=' + leaf] : []);
    assert.deepEqual(log.match(/JC_QINGLU_CHECK [^\r\n]*/g) || [], enabled ? ['JC_QINGLU_CHECK moving=' + (rush ? 581355 : 464730) + ' moss=' + moss + ' invalid=0'] : []);
  }
  if (ground) {
    assert(log.includes('JC_SUHEN channels=3 traces=16 material=M_SuhenWater'));
    assert.equal(log.includes('JC_TAIGEN trees=20 faces=' + (litter ? 29760 : 23280) + ' invalid=0'), blades || side !== 'before');
    assert.equal(log.includes('JC_TAIGEN_ANCHORS materials=3'), blades || side !== 'before');
  }
  if (suhen) {
    assert.equal(log.includes('JC_SUHEN channels=3 traces=16 material=M_SuhenWater'), side === 'after');
    assert.equal(log.includes('JC_SUHEN channels='), side === 'after');
  }
  if (paving) {
    assert(log.includes('supports=136 ready=1'));
    assert.equal(log.includes('JC_QINGJIE strips=10 slabs=1834 triangles=73360'), ground || suhen || side === 'after');
    assert(log.includes('JC_HANFANG_CHECK zone=walk floral=83248 foliage='+(autumn ? 237504 : 207264)+' invalid=0'));
  }
  const courtCount = paving || baiyin || linting ? 0 : 8;
  if (yihe) {
    assert.deepEqual(log.match(/JC_GARDEN_ZONE [^\r\n]*/g)?.map(line => line.split(' build_ms=')[0]),
      ['JC_GARDEN_ZONE zone=court batches=8 triangles=62932 ready=1'], side + ' 主庭院植被批次或面数不符');
    assert.deepEqual(log.match(/JC_QUANTING_ZONE [^\r\n]*/g),
      ['JC_QUANTING_ZONE zone=court workers=0 material=M_QuantingLeaf'], side + ' 庭院植被材质或区域不符');
  } else inspectPools(log, side, courtCount);
  const beds = log.match(/JC_BED_CHECK [^\r\n]*/g) || [];
  assert.equal(beds.length, (yihe ? 0 : 40) + courtCount, side + ' 植被校验记录不完整');
  let triangles = 0;
  for (const [i, text] of beds.entries()) {
    const bed = text.match(/^JC_BED_CHECK (court|walk) (\d+) verts=(\d+) indices=(\d+) hash=[a-f0-9]{8} centre=X=([\d.-]+) Y=([\d.-]+) Z=([\d.-]+) radius=([\d.]+) collision=0$/i);
    assert(bed && bed[1] === (i < courtCount ? 'court' : 'walk') && +bed[2] === (i < courtCount ? i : i - courtCount) &&
      +bed[3] > 0 && +bed[4] > 0 && +bed[4] % 3 === 0 && +bed[8] > 0, side + ' 植被分区异常 ' + text);
    triangles += Number(bed[4]) / 3;
  }
  if (paving) assert.equal(triangles, autumn ? 1453256 : lanxiu || (puying && side !== 'before') ? 1359704 : (yingling || (baigu && side !== 'before')) ? 1173524 : yuancui || (cuiyu && side !== 'before') ? 1153244 : shuying && (cuiyu || side !== 'before') ? 1080444 : jianbo ? 1041522 : qiye ? (litter ? 1041522 : 1012130) : qinglu ? (side === 'before' ? 938658 : 1012130) : taigen && side !== 'before' ? 938658 : 915378);
  if (yihe) assert.equal(triangles, 62932, side + ' 庭院植被三角面总数不符');
  if (hanfang) {
    const old = side === 'before';
    const [court, walk] = old ? [62932,822994] : [75156,915378];
    assert.equal(triangles, court + walk, side + ' 分区植被面数不符');
    assert.deepEqual(log.match(/JC_GARDEN_ZONE [^\r\n]*/g)?.map(line => line.split(' build_ms=')[0]),
      ['JC_GARDEN_ZONE zone=court batches=8 triangles=' + court + ' ready=1',
       'JC_GARDEN_ZONE zone=walk batches=40 triangles=' + walk + ' ready=1']);
    assert.deepEqual(log.match(/JC_HANFANG_CHECK [^\r\n]*/g) || [], old ? [] : [
      'JC_HANFANG_CHECK zone=court floral=11616 foliage=21056 invalid=0',
      'JC_HANFANG_CHECK zone=walk floral=83248 foliage=207264 invalid=0']);
    assert(log.includes('JC_TINGYING bank=SM_TaitingBank lilies=SM_YiheLilies wet=1'));
  }
  return beds;
}
async function cameraLog(side) {
  const log = await readFile(source(side, 'scene.txt'), 'utf8');
  const original = !verifyBeds && side === 'before';
  const tree = original ? 'SM_Cypress' : modern || yihe || linting || (baiyin && side === 'after') ? 'SM_BaiyinCypress' : 'SM_QingboCypress';
  const water = modern ? 'M_TaitingWater' : taiting ? (side === 'before' ? 'M_ChengtingWater' : 'M_TaitingWater')
    : chengting ? (side === 'before' ? 'M_YiheWater' : 'M_ChengtingWater') : original ? 'M_TingyingWater' : yihe && side === 'after' ? 'M_YiheWater' : 'M_QingboWater';
  assert(log.includes('JC_QINGBO_TREES model=' + tree) && log.includes('JC_YUZHAO meshes=5 water=' + water + ' '), side + ' 树木或水材质不符');
  if (yihe) {
    const mesh = !chengting && side === 'before' ? 'Tingying' : 'Yihe';
    const shore = taiting && side === 'after' ? 'Taiting' : mesh;
    assert.deepEqual(log.match(/JC_TINGYING bank=[^\r\n]*/g),
      ['JC_TINGYING bank=SM_' + shore + 'Bank lilies=SM_' + mesh + 'Lilies wet=1'], side + ' 岸石、睡莲模型或湿痕材质不符');
    assert.deepEqual(log.match(/JC_YUZHAO meshes=[^\r\n]*/g),
      ['JC_YUZHAO meshes=5 water=' + water + ' leaves=12.00 scale=1.00'], side + ' 鱼沼水面或浮叶位置不符');
  }
  assert(log.includes('LogExit: Exiting.'), side + ' 采集尚未正常退出');
  const tide = { BankFull: 125, BankHalf: -352.5, BankDry: -830, Masonry: -830 };
  const map = new Map();
  let camera, view;
  // Read by shot name. Approach loading and frame timing may vary between runs.
  for (const line of log.split(/\r?\n/)) {
    const angle = line.match(/JC_ART_CAMERA eye=(X=.*?) target=(X=.*?) fov=([\d.]+)/);
    if (angle) camera = { eye: angle[1], target: angle[2], fov: Number(angle[3]) };
    const marker = line.match(/JC_QINGBO_VIEW (\w+) frame=(\d+) tide=(-?[\d.]+)/);
    if (marker) {
      assert(camera && !view && marker[2] === '0', side + ' 的静帧记录异常 ' + marker[1]);
      if (modern || yihe || Object.hasOwn(tide, marker[1])) assert.equal(Number(marker[3]), tide[marker[1]] ?? 125, side + ' 水位不符 ' + marker[1]);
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
  if (modern || yihe) assert.deepEqual([...map.keys()], ids, side + ' ' + name + '机位顺序不符');
  assert.equal(log.match(/\bJC_QINGBO_END shots=(\d+)\b/)?.[1], String(ids.length), side + ' 缺少完整采集结束标记');
  const command = log.match(/LogInit: Command Line:\s*(.*)/i)?.[1];
  if (verifyBeds) {
    const flags = command?.toLowerCase().split(/\s+/) ?? [];
    const key = edition.toLowerCase();
    assert(flags.includes('-jinci' + (yingling ? key : cuiyu ? 'shuying' : lianjing ? 'jianbo' : key) + 'study'), side + ' 缺少' + name + '采集参数');
    assert.equal(flags.includes('-jinciold' + key), side === 'before', side + ' 的版本参数不符');
    if (yihe || modern) {
      const legacy = flags.filter(f => f.startsWith('-jinciold'));
      // Early 1.55 captures predate the new range switch.
      if (qiuying && legacy[0] === '-jincioldliangquan') legacy.shift();
      if (qiuzhi && !qiuying && legacy[0] === '-jincioldqiuying') legacy.shift();
      if (yanbo && !qiuzhi && legacy[0] === '-jincioldqiuzhi') legacy.shift();
      if (yunbo && !yanbo && legacy[0] === '-jincioldyanbo') legacy.shift();
      if (lanxiu && !yunbo && legacy[0] === '-jincioldyunbo') legacy.shift();
      if (puying && !lanxiu && legacy[0] === '-jincioldlanxiu') legacy.shift();
      if (xili && !puying && legacy[0] === '-jincioldpuying') legacy.shift();
      if (yuyuan && !xili && legacy[0] === '-jincioldxili') legacy.shift();
      if (yanying && !yuyuan && legacy[0] === '-jincioldyuyuan') legacy.shift();
      if (yingling && !yanying && legacy[0] === '-jincioldyanying') legacy.shift();
      if (baigu && !yingling && legacy[0] === '-jincioldyingling') legacy.shift();
      if (yuancui && !baigu && legacy[0] === '-jincioldbaigu') legacy.shift();
      if (cuiyu && !yuancui && legacy[0] === '-jincioldyuancui') legacy.shift();
      if (shuying && !cuiyu && legacy[0] === '-jincioldcuiyu') legacy.shift();
      if (lianjing && legacy[0] === '-jincioldshuying') legacy.shift();
      if (jianbo && !shuying && !lianjing && legacy[0] === '-jincioldlianjing') legacy.shift();
      if (qiye && legacy[0] === '-jincioldjianbo') legacy.shift();
      if (qinglu && legacy[0] === '-jincioldqiye') legacy.shift();
      if (taigen && legacy[0] === '-jincioldqinglu') legacy.shift();
      if (suhen && legacy[0] === '-jincioldtaigen') legacy.shift();
      if (qingjie && legacy[0] === '-jincioldsuhen') legacy.shift();
      if (hanfang && legacy[0] === '-jincioldqingjie') legacy.shift();
      if (taiting && legacy[0] === '-jincioldhanfang') legacy.shift();
      if (chengting && !taiting && legacy[0] === '-jincioldtaiting') legacy.shift();
      if (yihe && !chengting && legacy[0] === '-jincioldchengting') legacy.shift();
      assert.deepEqual(legacy, side === 'before' ? ['-jinciold' + key] : [], side + ' 额外的旧版本参数');
    }
    if (chengting) {
      const on = taiting || side === 'after';
      const far = new Set(['Causeway', 'Cross', 'Balcony']);
      assert.equal(log.includes('JC_CHENGTING bank=SM_ChengtingBank lilies=SM_ChengtingLilies shared_wet=1'), on);
      assert.deepEqual(log.match(/JC_CHENGTING_VIEW [^\r\n]+/g), ids.map(id => {
        const bank = Number(on && far.has(id));
        const pads = Number(on && (far.has(id) || id === 'Wide'));
        return 'JC_CHENGTING_VIEW ' + id + ' bank=' + bank + ' pads=' + pads + ' buried=' + Number(id === 'BankDry' || id === 'Masonry');
      }), side + ' 远景切换或退水隐藏异常');
    }
  } else if (command && /-JinCiQingboStudy\b/i.test(command))
    assert.equal(/-JinCiOldQingbo\b/i.test(command), side === 'before', side + ' 的版本参数不符');
  return { cameras: map, beds: verifyBeds ? inspectBeds(log, side) : null };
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
    pixels: (lianjing || yuancui) && options.check ? pixels : undefined,
    uri: 'data:image/' + (exact ? 'webp' : 'png') + ';base64,' + (exact ? webp : original).toString('base64'),
    thumbnail: side === 'after' ? 'data:image/webp;base64,' + (await sharp(original)
      .resize(160, 100).webp({ quality: 90 }).toBuffer()).toString('base64') : undefined,
  };
}

async function assemble() {
  const [{ cameras: before, beds: oldBeds }, { cameras: after, beds: newBeds }] =
    await Promise.all(['before', 'after'].map(cameraLog));
  if (ground || hanfang) {
    for (const [i, section] of newBeds.entries()) {
      if (qiuying) {
        assert.equal(section,oldBeds[i],'秋枝网格变化 ' + i);
        continue;
      }
      if (qiuzhi) {
        // Two beds only contain junipers. Layer zero holds the paving verge.
        if (i%4 && ![1,5].includes(Math.floor(i/4))) assert.notEqual(section,oldBeds[i],'金叶网格未更新 ' + i);
        else assert.equal(section,oldBeds[i],'常绿树或地被变化 ' + i);
        continue;
      }
      if (lanxiu) {
        assert.equal(section, oldBeds[i], '沿线植被变化 ' + i);
        continue;
      }
      if (puying) {
        if ([4,8,16,20,24,28,36].includes(i)) assert.notEqual(section, oldBeds[i], '水草未更新 ' + i);
        else assert.equal(section, oldBeds[i], '水草以外网格变化 ' + i);
        continue;
      }
      if (yingling) {
        assert.equal(section, oldBeds[i], '水面以外网格变化 ' + i);
        continue;
      }
      if (baigu) {
        if (i % 4 === 3 && i !== 19) assert.notEqual(section, oldBeds[i], '柏树主干未更新 ' + i);
        else assert.equal(section, oldBeds[i], '柏树以外网格变化 ' + i);
        continue;
      }
      if (yuancui) {
        assert.equal(section, oldBeds[i], '近景原始网格变化 ' + i);
        continue;
      }
      if (shuying) {
        // Bed four contains only a deciduous tree. All other beds change
        // exclusively in sprays for Cuiyu, in both sprays and bark for Shuying.
        if ((i % 4 === 2 || (!cuiyu && i % 4 === 3)) && Math.floor(i / 4) !== 4) assert.notEqual(section, oldBeds[i], '柏树未更新 ' + i);
        else assert.equal(section, oldBeds[i], '柏树以外植被变化 ' + i);
        continue;
      }
      if (jianbo) {
        assert.equal(section, oldBeds[i], '水镜台以外植被变化 ' + i);
        continue;
      }
      if (blades) {
        if (i % 4 === 0) assert.notEqual(section, oldBeds[i], '地被网格未更新 ' + i);
        else assert.equal(section, oldBeds[i], '非地被层变化 ' + i);
        continue;
      }
      if (taigen) {
        if (i % 4 === 2) assert.equal(section,oldBeds[i], '叶冠变化 ' + i);
        else assert.notEqual(section,oldBeds[i], '根区网格未更新 ' + i);
        continue;
      }
      // Ground, canopy and bark keep the same buffers and transforms.
      if (i < 8 ? i % 2 === 1 : i % 4 === 1)
        assert.notEqual(section, oldBeds[i], '灌木网格未更新 ' + i);
      else assert.equal(section, oldBeds[i], '非灌木层变化 ' + i);
    }
    if (options.check) {
      const serial = await cameraLog('serial');
      if (yuancui) {
        const signature = async side => (await readFile(source(side, 'scene.txt'), 'utf8')).match(/JC_YUANCUI_CHECK .+/)[0];
        if (qiuzhi && !qiuying) assert.notEqual(await signature('before'), await signature('after'), '金叶远景未更新');
        else if (baigu) assert.equal(await signature('before'), await signature('after'), '旧版与新版远景叶冠不符');
        assert.equal(await signature('serial'), await signature('after'), '远景生成结果不一致');
      }
      assert.deepEqual(serial.beds, newBeds, '并行与串行网格不同');
      assert.deepEqual(serial.cameras, after, '并行与串行机位不同');
    }
  } else if (linting) {
    // The tree and grass geometry changes between editions. Check that each
    // planting bed keeps its triangle budget, and compare the new builder
    // with its independent serial path down to individual vertex attributes.
    const byBed = beds => Array.from({ length: 10 }, (_, i) => beds.slice(i*4,i*4+4)
      .reduce((sum,line) => sum + Number(line.match(/indices=(\d+)/)[1])/3, 0));
    assert.deepEqual(byBed(newBeds), byBed(oldBeds), '种植带的三角面预算不同');
    if (options.check) {
      const serial = await cameraLog('serial');
      assert.deepEqual(serial.beds, newBeds, '预生成和串行网格不一致');
      assert.deepEqual(serial.cameras, after, '预生成和串行机位不同');
    }
  } else if (verifyBeds) assert.deepEqual(newBeds, oldBeds, '两版的植被网格、位置或碰撞不同');
  const matched = [], payload = [];
  for (const shot of shots) {
    const { id } = shot;
    assert.deepEqual(before.get(id), after.get(id), id + ' 两版相机不同');
    if (id.startsWith('Bank')) assert.deepEqual(after.get(id), after.get('BankFull'), id + ' 水岸视角不一致');
    const [a, b] = await Promise.all(['before', 'after'].map(side => picture(side, id)));
    if ((lianjing || yuancui) && options.check) {
      // Tolerate minor raster noise. Report the share of pixels with an RGB
      // channel delta above eight, separately from serial/parallel noise.
      const serial = await sharp(source('serial', 'JinCi_' + id + '.png')).ensureAlpha().raw().toBuffer();
      const changed = (reference, first = 0, end = H, left = 0) => {
        assert.equal(reference.length, W * H * 4);
        let count = 0;
        for (let i = first * W * 4; i < end * W * 4; i += 4) {
          if (left && (i / 4) % W < left) continue;
          if (Math.abs(reference[i] - b.pixels[i]) > 8 ||
              Math.abs(reference[i+1] - b.pixels[i+1]) > 8 ||
              Math.abs(reference[i+2] - b.pixels[i+2]) > 8) count++;
        }
        return count;
      };
      if (qiuying && goldPools.some(([shot])=>shot===id)) {
        const start = id==='FanWater' ? 170 : 450;
        assert(changed(a.pixels,start) > W * H * .012, id + ' 水中的树影未更新');
        assert(changed(a.pixels,0,start) < W * H * .004, id + ' 水线上方差异过大');
        assert(changed(serial) < W * H * .005, id + ' 树影复拍差异过大');
      }
      if (qiuzhi && !qiuying && goldViews.some(([shot])=>shot===id)) {
        assert(changed(a.pixels) > W * H * .035, id + ' 金叶树未更新');
        assert(changed(serial) < W * H * .005, id + ' 树冠复拍差异过大');
      }
      if (yanbo && !qiuzhi && porticoes.some(([shot]) => shot===id)) {
        assert(changed(a.pixels,435) > W * H * .04, id + ' 檐影未更新');
        // StagePool has a moving tree on the left. Check its roof and wall separately.
        const left = id==='StagePool' ? 600 : 0;
        assert(changed(a.pixels,0,435,left) < (W-left) * 435 * .001, id + ' 水线以上建筑变化');
        assert(changed(a.pixels,0,435) < W * 435 * .01, id + ' 水线以上画面变化');
        assert(changed(serial) < W * H * .005, id + ' 串行复拍差异过大');
      }
      if (yunbo && !yanbo && ['RippleRange','LongSky','EastWater','NorthWater','VeilPool'].includes(id)) {
        assert(changed(a.pixels,530) > W * H * .055, id + ' 云影未更新');
        if (id !== 'VeilPool') assert(changed(a.pixels,0,266) < W * H * .001, id + ' 水线以上画面变化');
        assert(changed(serial) < W * H * .005, id + ' 串行水面复拍差异过大');
      }
      if (lanxiu && !yunbo && ['WestRange','SouthRange','NorthRange','WestCloud','EastPlain'].includes(id)) {
        assert(changed(a.pixels,0,400) > W * H * .04, id + ' 远山或云层未更新');
        // WestCloud is tilted up. The gate frames the mountains down to
        // the top of the enclosing wall at row 887. Other shots show paving.
        const first = id === 'WestCloud' ? 900 : 750;
        assert(changed(a.pixels,first) < W * (H - first) * .005, id + ' 近处通道或墙体意外变化');
        assert(changed(serial) < W * H * .005, id + ' 远景串行复拍差异过大');
      }
      if (puying && !lanxiu && ['Spikes','FanRush','Sheath','BackRush'].includes(id)) {
        assert(changed(a.pixels) > W * H * .025, id + ' 水草未更新');
        assert(changed(serial) < W * H * .005, id + ' 水草串行复拍差异过大');
      }
      if (xili && !puying && ['Gravel','Bend','Still','WetEdge'].includes(id)) {
        assert(changed(a.pixels) > W * H * .025, id + ' 浅岸未更新');
        assert(changed(serial) < W * H * .005, id + ' 串行复拍差异过大');
      }
      if (yuyuan && !xili && ['Drip','Coping','Lime','Plinth'].includes(id)) {
        assert(changed(a.pixels) > W * H * .06, id + ' 院墙未更新');
        assert(changed(serial) < W * H * .005, id + ' 串行复拍差异过大');
      }
      if (yanying && !yuyuan) {
        // The paper figure can drift between launches. Use the serial rerun as
        // a noise floor, but do not accept a lost roof-sized patch of shadow.
        const limit = Math.min(W * H * .04, changed(serial) + W * H * .005);
        assert(changed(a.pixels) < limit, id + ' 檐影变化过大，请检查漏光和投影位置');
      }
      // The two locked shots separate the reflection below the hem from the
      // original model. Compare with serial raster variation at the same pose.
      if (yingling && !yanying && (id === 'Echo' || id === 'ReturnStage')) {
        const split = id === 'Echo' ? 500 : 600;
        const above = changed(a.pixels, 0, split);
        const water = changed(a.pixels, split);
        assert(water > W * H * .01 && water > 10 * changed(serial, split), id + ' 倒影未进入水面');
        assert(above < W * H * .001 + changed(serial, 0, split), id + ' 纸偶主体或岸景异常变化');
        console.log('YINGLING_MASK ' + id + ' water=' + water + ' above=' + above);
      }
      const percent = reference => {
        return (changed(reference) * 100 / (W * H)).toFixed(5) + '%';
      };
      console.log(edition.toUpperCase() + '_RGB8 ' + id + ' before=' + percent(a.pixels) + ' serial=' + percent(serial));
    }
    if (a.hash === b.hash) matched.push(id);
    shot.camera = after.get(id);
    shot.thumbnail = b.thumbnail;
    shot.focus = options.focus.includes(id);
    payload.push('<script type="application/json" id="image-' + id + '">' + JSON.stringify([a.uri, b.uri]) + '</script>');
  }
  assert(yanying || (yuancui && !baigu) || lianjing || matched.length < shots.length, '全部画面均相同，请检查新旧版本');
  if (yingling && !yanying) assert(!matched.includes('Echo'), '纸偶脚下没有画面变化');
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
<title>${name} · 晋水崇影 ${version} 场景对照</title>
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
  <div class="headtools"><b>${name}</b><span>${version}</span></div>
</header>
<main>
<section aria-label="场景对照">
  <div class="row">
    <div class="numbers" aria-live="polite">
      <div class="counter"><b id="num"></b><span> / ${shots.length}</span></div><h2 id="title"></h2>
    </div>
    <div class="group">
      <button type="button" id="prev" class="ctrl" title="上一机位（←）" aria-label="上一机位"><svg viewBox="0 0 20 20"><path d="M13 3l-7 7 7 7"/></svg></button>
      <button type="button" id="next" class="ctrl" title="下一机位（→）" aria-label="下一机位"><svg viewBox="0 0 20 20"><path d="M7 3l7 7-7 7"/></svg></button>
      <button type="button" id="expand" class="ctrl" aria-pressed="false" title="大图（F）" aria-label="大图"><svg viewBox="0 0 20 20"><path id="corners" d="M3 8V3h5m4 0h5v5M3 12v5h5m4 0h5v-5"/></svg><span>大图</span></button>
    </div>
  </div>
  <div class="viewer" id="viewer" tabindex="0" role="slider" aria-label="调整前画面所占宽度" aria-valuemin="0" aria-valuemax="100" aria-valuenow="50" aria-describedby="tip" aria-busy="true">
    <div id="frames" class="frames"><div class="layer"></div></div>
    <span class="label was">${qiuying ? '秋枝 1.78' : qiuzhi ? '檐波 1.77' : yanbo ? '云波 1.76' : yunbo ? '岚岫 1.75' : lanxiu ? '蒲影 1.74' : puying ? '溪砾 1.73' : xili ? '雨垣 1.72' : yuyuan ? '檐影 1.71' : yanying ? '映伶 1.70' : yingling ? '柏骨 1.69' : baigu ? '远翠 1.68' : yuancui ? '翠羽 1.67' : cuiyu ? '疏影 1.66' : shuying ? '敛景 1.65' : lianjing ? '鉴波 1.64' : jianbo ? '栖叶 1.63' : qiye ? '青露 1.62' : qinglu ? '苔根 1.61' : taigen ? '溯痕 1.60' : suhen ? '青阶 1.59' : qingjie ? '含芳 1.58' : hanfang ? '苔汀 1.57' : taiting ? '澄汀 1.56' : chengting ? '漪荷 1.55' : yihe ? '林汀 1.54' : '调整前'}</span><span class="label now">${taigen ? '苔根 1.61' : suhen ? '溯痕 1.60' : qingjie ? '青阶 1.59' : hanfang ? '含芳 1.58' : taiting ? '苔汀 1.57' : chengting ? '澄汀 1.56' : yihe ? '漪荷 1.55' : '调整后'}</span>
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
<footer><span>UE 5.9 实拍　·　${shots.length} 组同机位对照　·　1600 × 1000 无损画面</span><span>${qiuying ? '沿水边看秋叶和青柏的倒影，再退到岸上对照树冠与枝杈。' : qiuzhi ? '从树下看分杈和扇叶，退到水岸对照树冠与机关的距离。' : yanbo ? '从长池看献殿和水镜台，再到北亭对照柱影、梁底和灯笼。' : yunbo ? '由近到远看云色、柏影和瓦墙，再回望东侧开阔的天空。' : lanxiu ? '从屋檐看向远山，再回望东门，检查薄云和日轮。' : puying ? '沿水线看叶鞘与折脊，再向上检查圆茎和褐穗。' : xili ? '从临岸卵石看到池心花影，留意水线与岸石接缝。' : yuyuan ? '拖动分界线，从瓦口、灰泥往下看到青砖墙脚，再回到院内检查门洞视线。' : yanying ? '拖动分界线，检查檐影边缘、门洞亮度与台前树影。两侧均保留瓦当和纸偶倒影。' : yingling ? '从纸偶的裙边向下看倒影，回望山门时核对背面。金环和角色保持原位。' : baigu ? '观察树根外展、分枝下缘的起伏，以及裂纹如何随树干弯曲。两侧使用相同的叶冠和光照。' : yuancui ? '两侧保留同样的近景柏叶。右侧远处的叶簇保留枝梢，每簇减去四个三角面。' : cuiyu ? '两侧使用同一柏叶材质。右侧的叶簇增加了弯曲中脊和斜生短梢。' : shuying ? '小柏树使用弯曲的实体枝条和折叠叶簇，近景仍能看出部分叶片边缘。' : lianjing ? '两侧植被网格相同，右侧按投影距离决定远处草木是否投影。' : jianbo ? '水镜台使用本地静态环境倒影，不包含纸偶和玩家。' : suhen ? '浅渠倒影近似表现古柏、院墙与天空，不含动态角色。' : pools ? '浅池倒影由静态岸景近似生成，不包含走动的人物。' : '草叶随风摆动，水波与光斑位置可能不同。'}</span></footer>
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
  document.title = shot.title + ' · 晋水崇影 ${version} ${name}';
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
    await ready(desktop, ids[0]);
    await desktop.keyboard.press('ArrowLeft');
    await ready(desktop, ids.at(-1));
    await desktop.click('#next');
    await ready(desktop, ids[0]);
    await desktop.click('#prev');
    await ready(desktop, ids.at(-1));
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
    await mobile.locator('.link').nth(ids.length - 2).tap();
    await ready(mobile, ids.at(-2));
    await mobile.tap('#prev');
    await ready(mobile, ids.at(-3));
    await mobile.tap('#expand');
    await mobile.setViewportSize({ width: 844, height: 390 });
    await ready(mobile, ids.at(-3));
    await mobile.screenshot({ path: join(temporary, 'landscape.png') });
    await mobile.tap('#expand');
    await mobile.setViewportSize({ width: 320, height: 568 });
    await ready(mobile, ids.at(-3));
    assert.deepEqual(unexpected, []);
    console.log(edition.toUpperCase() + '_COMPARE_CHECK_OK shots=' + shots.length + ' desktop=1 mobile=1 touch=1 keys=1 offline=1');
  } finally {
    await browser.close();
  }
}

const html = await assemble();
await mkdir(temporary, { recursive: true });
const staging = join(temporary, edition + '-' + process.pid + '.html');
try {
  await writeFile(staging, html);
  if (options.check) await check(staging);
  await rename(staging, output);
} finally {
  await rm(staging, { force: true });
}
console.log(edition.toUpperCase() + '_COMPARE_OK pairs=' + shots.length + ' start=' + options.start + ' focus=' + options.focus.join(',') +
  ' bytes=' + Buffer.byteLength(html) + ' file=' + output);

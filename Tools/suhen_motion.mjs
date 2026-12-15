// Inspect a still-camera shot before video compression.
// Run after Tools/qingbo_reel.sh with the same --suhen, --qinglu, --qiye --jianbo or --yingling flag.
import {createRequire} from 'node:module';
import {homedir} from 'node:os';
import {join} from 'node:path';
import assert from 'node:assert/strict';

const require = createRequire(import.meta.url);
const runtime = join(homedir(), '.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp = require(require.resolve('sharp', {paths: [process.cwd(), runtime]}));

function difference(a,b) {
  let delta=0;
  for(let i=0;i<a.length;i++) delta+=Math.abs(a[i]-b[i]);
  return delta/a.length;
}
function region(a,b,x,y,w,h) {
  let delta=0;
  for(let j=y;j<y+h;j++) {
    const offset=j*1280+x;
    for(let i=offset;i<offset+w;i++) delta+=Math.abs(a[i]-b[i]);
  }
  return delta/(w*h);
}
const leaves=[], tips=[], paving=[], water=[], costume=[], stone=[];
const steps=[], spans=[], window=[];
const edition = process.argv[2] ?? '--suhen';
assert(['--suhen','--qinglu','--qiye','--jianbo','--yingling'].includes(edition));
const [name, start] = edition === '--yingling' ? ['Yingling',90] : edition === '--jianbo' ? ['Jianbo',90] : edition === '--qiye' ? ['Qiye',90] : edition === '--qinglu' ? ['Qinglu',90] : ['Suhen',180];
for (let frame=start;frame<start+90;frame++) {
  const file='Saved/'+name+'/reel/'+name+'_'+String(frame).padStart(4,'0')+'.png';
  const {data,info}=await sharp(file).greyscale().raw().toBuffer({resolveWithObject:true});
  assert.equal(info.width,1280);
  assert.equal(info.height,800);
  assert.equal(info.channels,1);
  if(window.length) steps.push(difference(data,window.at(-1)));
  if(window.length===30) {
    const prev=window.shift();
    spans.push(difference(data,prev));
    if(name==='Yingling') {
      // Reflected sleeve and waist, below the rotating lesson ring. The dry
      // stone path above the pool is a control for whole-frame camera drift.
      costume.push(region(data,prev,490,567,207,176));
      stone.push(region(data,prev,65,119,142,31));
    }
    if(name==='Jianbo'||name==='Yingling') water.push(region(data,prev,800,583,410,175));
    // Same Fibres camera in both editions. Use nearby stone as the noise floor.
    if(name==='Qiye'||name==='Qinglu') {
      leaves.push(region(data,prev,305,625,231,150));
      tips.push(region(data,prev,548,348,140,112));
      paving.push(region(data,prev,60,677,185,88));
    }
  }
  window.push(data);
}
const mean=x=>x.reduce((a,b)=>a+b,0)/x.length;
console.log(name.toUpperCase()+'_MOTION frames=90 meanStep=%s peakStep=%s meanSecond=%s',
            mean(steps).toFixed(3),Math.max(...steps).toFixed(3),mean(spans).toFixed(3));
// Catch a frozen animation or an unexpected cut in this uninterrupted shot.
assert(Math.min(...steps)>0 && mean(spans)>mean(steps),'固定近景没有持续运动');
assert(Math.max(...steps)<5*mean(steps),'固定近景出现突变，请复核画面');
if(leaves.length) {
  console.log('FIBRES pairs=%d leaves=%s tips=%s paving=%s',
              leaves.length,mean(leaves).toFixed(3),mean(tips).toFixed(3),mean(paving).toFixed(3));
  assert(mean(leaves)<2*mean(paving)+.1 && mean(tips)>2*mean(leaves),
         '请检查铺石落叶是否随风滑动、草尖是否停止摆动');
}

if(water.length) {
  console.log('ECHO pairs=%d water=%s',water.length,mean(water).toFixed(3));
  assert(mean(water)>.25,'水镜台池面缺少波动');
}

if(costume.length) {
  console.log('PAPER pairs=%d costume=%s stone=%s', costume.length,
              mean(costume).toFixed(3), mean(stone).toFixed(3));
  assert(mean(costume) > mean(stone)+.25,'请复查水中纸偶的运动与机位稳定性');
}

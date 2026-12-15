// Inspect a still-camera shot before video compression.
// Run after Tools/qingbo_reel.sh with the same --suhen or --qinglu flag.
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
const steps=[], spans=[], window=[];
const edition = process.argv[2] ?? '--suhen';
assert(['--suhen','--qinglu'].includes(edition));
const [name, start] = edition === '--qinglu' ? ['Qinglu',90] : ['Suhen',180];
for (let frame=start;frame<start+90;frame++) {
  const file='Saved/'+name+'/reel/'+name+'_'+String(frame).padStart(4,'0')+'.png';
  const {data,info}=await sharp(file).greyscale().raw().toBuffer({resolveWithObject:true});
  assert.equal(info.width,1280);
  assert.equal(info.height,800);
  assert.equal(info.channels,1);
  if(window.length) steps.push(difference(data,window.at(-1)));
  if(window.length===30) spans.push(difference(data,window.shift()));
  window.push(data);
}
const mean=x=>x.reduce((a,b)=>a+b,0)/x.length;
console.log(name.toUpperCase()+'_MOTION frames=90 meanStep=%s peakStep=%s meanSecond=%s',
            mean(steps).toFixed(3),Math.max(...steps).toFixed(3),mean(spans).toFixed(3));
// Catch a frozen animation or an unexpected cut in this uninterrupted shot.
assert(Math.min(...steps)>0 && mean(spans)>mean(steps),'固定近景没有持续运动');
assert(Math.max(...steps)<5*mean(steps),'固定近景出现突变，请复核画面');

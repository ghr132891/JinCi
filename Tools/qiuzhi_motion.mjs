#!/usr/bin/env node
// Compare the original 30 fps frames, before encoding or chroma subsampling.
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { homedir } from 'node:os';
import { join } from 'node:path';

const require = createRequire(import.meta.url);
const runtime = join(homedir(), '.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp = require(require.resolve('sharp', { paths: [process.cwd(), runtime] }));
// Crown and lower trunk in each 1280x800 view. Fan has no stationary foreground.
const regions = [
  ['Gold', [316,40,912,372], [637,663,689,752]],
  ['Fan', [166,128,906,658], null],
  ['AutumnBank', [388,48,800,298], [591,504,648,577]],
  ['SouthFan', [400,36,970,374], [640,660,704,760]],
  ['GateFan', [310,40,866,305], [584,622,674,704]],
];
function change(a,b,[x0,y0,x1,y1]) {
  let sum=0, count=0;
  for (let y=y0; y<y1; y+=2) for (let x=x0; x<x1; x+=2) {
    const k=y*1280+x;
    sum+=Math.abs(a[k]-b[k]);
    count++;
  }
  return sum/count;
}
function median(values) {
  return values.slice().sort((a,b)=>a-b)[Math.floor(values.length/2)];
}
for (const [index,[label,crown,bark]] of regions.entries()) {
  const leaves=[], trunk=[];
  let previous, first;
  for (let j=0; j<90; j++) {
    const frame=String(index*90+j).padStart(4,'0');
    const path='Saved/Qiuzhi/reel/Qiuzhi_'+frame+'.png';
    const {data,info}=await sharp(path).removeAlpha().greyscale().raw().toBuffer({resolveWithObject:true});
    assert(info.width===1280 && info.height===800 && info.channels===1);
    if (!previous) first=data;
    else {
      leaves.push(change(previous,data,crown));
      if (bark) trunk.push(change(previous,data,bark));
    }
    previous=data;
  }
  const motion=median(leaves), peak=Math.max(...leaves), drift=change(first,previous,crown);
  const base=trunk.length ? median(trunk) : null;
  console.log('JC_QIUZHI_MOTION', label, 'crown='+motion.toFixed(3),
    'trunk='+(base===null?'n/a':base.toFixed(3)), 'peak='+peak.toFixed(3), 'drift='+drift.toFixed(3));
  assert(Math.min(...leaves)>.01 && drift>.5, label+' 树冠停滞');
  assert(peak<Math.max(2,motion*4), label+' 邻帧变化异常');
  if (bark) assert(motion>base, label+' 请检查主干区域和相机稳定性');
}

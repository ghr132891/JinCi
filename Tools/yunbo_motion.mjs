#!/usr/bin/env node
// Check fixed-camera motion before H.264 subsampling. The central lower strip
// is water in all five takes. The upper strip excludes the water in takes 1-4.
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { homedir } from 'node:os';
import { join } from 'node:path';

const require = createRequire(import.meta.url);
const runtime = join(homedir(), '.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp = require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const autumn=process.argv.includes('--qiuying');
const edition=autumn?'Qiuying':process.argv.includes('--yanbo')?'Yanbo':'Yunbo';
const [top,bottom]=autumn?[490,645]:edition==='Yanbo'?[490,650]:[580,744];
const names=autumn?['GoldPool','SouthGold','StageGold','GateGold','FanWater']:edition==='Yanbo'?['OfferingPool','StagePool','PorchPool','SidePool','ReturnPool']:['RippleRange','LongSky','EastWater','NorthWater','VeilPool'];
function delta(a,b,top,bottom) {
  let sum=0, count=0;
  const left=autumn?472:224;
  for (let y=top; y<bottom; y+=3) for(let x=left; x<1280-left; x+=3) {
    const i=y*1280+x;
    sum+=Math.abs(a[i]-b[i]);
    count++;
  }
  return sum/count;
}
const median=values=>values.slice().sort((a,b)=>a-b)[Math.floor(values.length/2)];
for(const [index,name] of names.entries()) {
  const surface=[], background=[];
  let previous, first;
  for(let j=0;j<90;j++) {
    const id=String(index*90+j).padStart(4,'0');
    const path='Saved/'+edition+'/reel/'+edition+'_'+id+'.png';
    const {data,info}=await sharp(path).removeAlpha().greyscale().raw().toBuffer({resolveWithObject:true});
    assert(info.width===1280 && info.height===800 && info.channels===1);
    if(j===0) first=data;
    else {
      surface.push(delta(previous,data,top,bottom));
      // Compare with the far bank and lower trunk, outside the moving canopy.
      const bank=autumn ? (name==='FanWater' ? [22,90] : [286,351]) : [50,170];
      background.push(delta(previous,data,...bank));
    }
    previous=data;
  }
  const water=median(surface), upper=median(background), peak=Math.max(...surface);
  const drift=delta(first,previous,top,bottom);
  console.log('JC_'+edition.toUpperCase()+'_MOTION',name,'water='+water.toFixed(3),'upper='+upper.toFixed(3),
    'peak='+peak.toFixed(3),'drift='+drift.toFixed(3));
  assert(Math.min(...surface)>.02 && drift>.6,name+' 水面停滞');
  assert(peak<Math.max(1.5,water*4),name+' 邻帧亮度突变');
  if(autumn || index<4) assert(water>upper,name+' 请检查天空或相机抖动');
}

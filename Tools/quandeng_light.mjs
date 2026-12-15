#!/usr/bin/env node
// Quantify the projected shadow beyond the base, using the same sun and camera.
// A nearby unshadowed control patch guards against changes to the whole exposure.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {homedir} from 'node:os';
import {join} from 'node:path';
const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const base='Saved/Quandeng/';
const [before,after]=await Promise.all(['before','after'].map(side=>
  sharp(base+side+'/Shadow.png').greyscale().raw().toBuffer()));
function difference(x,y,w,h) {
  let sum=0;
  for (let j=y;j<y+h;j++) for (let i=x;i<x+w;i++) {
    const p=j*1280+i;
    sum+=before[p]-after[p];
  }
  return sum/(w*h);
}
const shade=difference(800,340,160,40);
const control=difference(800,460,160,40);
console.log('Quandeng paving, mean grayscale drop', {shade,control});
assert(shade>25 && Math.abs(control)<6,'Projected shadow or exposure mismatch');
// Test warm paper in the orbit around the first lamp. A material compile
// fallback or a missing plane would leave a black or neutral opening.
const lit=[];
for (let i=0;i<90;i++) {
  const path=base+'reel/Quandeng_'+String(i).padStart(4,'0')+'.png';
  const pixels=await sharp(path).removeAlpha().raw().toBuffer();
  let amber=0;
  for (let y=179;y<380;++y) for (let x=468;x<812;++x) {
    const p=(y*1280+x)*3;
    const r=pixels[p],g=pixels[p+1],b=pixels[p+2];
    if (r>111 && g>68 && r-g>12 && g-b>18) ++amber;
  }
  lit.push(amber);
}
console.log('Lit pixels in 90 close-ups',Math.min(...lit),Math.max(...lit));
assert(Math.min(...lit)>1400,'Paper window missing in the orbit');

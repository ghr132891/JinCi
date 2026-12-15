// UE Metal, 1280x800, fixed 30 fps. Measure change inside each projected
// wavefront against a quiet patch, without depending on exact screenshot hashes.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {homedir} from 'node:os';
import {join} from 'node:path';
const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const base='Saved/Dilu/';
const gray=file=>sharp(base+file+'.png').greyscale().raw().toBuffer();
const tests=[
  ['Bead',[640,344,40,50]],
  ['Rings',[385,409,205,195]],
  ['Arcade',[604,320,242,199]],
  ['BankDry',[385,409,205,195]]
];
for(const [name,area] of tests){
  const [a,b]=await Promise.all(['before','after'].map(side=>gray(side+'/JinCi_'+name)));
  function mean(x,y,w,h){
    let sum=0;
    for(let j=y;j<y+h;j++)for(let i=x;i<x+w;i++){
      const p=j*1280+i;
      sum+=Math.abs(a[p]-b[p]);
    }
    return sum/(w*h);
  }
  const change=mean(...area),control=mean(40,510,180,118);
  console.log(name,change.toFixed(3),control.toFixed(3));
  assert(control<.9,name+' exposure / view shift');
  assert(name==='BankDry' ? change<.9 : change>1.2+control,name+' impact or drain mismatch');
}
// Track the sky highlight across the first drop's last three frames of flight.
const track=[];
for (let i=15;i<=18;i++){
  const a=await gray('reel/Dilu_'+String(i).padStart(4,'0'));
  let peak=0,x=0,y=0,n=0;
  for(let j=330;j<492;j++)for(let k=547;k<685;k++){
    const v=a[j*1280+k];
    if(v>peak) peak=v;
    if(v>143){ x+=k; y+=j; n++; }
  }
  if(i===18) {
    assert(peak<143,'Highlight visible after impact');
    break;
  }
  assert(n>15 && n<280,'Missing bead or overexposed water');
  track.push([x/n,y/n]);
}
const [[x0,y0],[x1,y1],[x2,y2]]=track;
assert(x0>x1+12 && x1>x2+12 && y1>y0+5 && y2-y1>1.5*(y1-y0),'Bead did not accelerate off the rim');
console.log('Droplet centroids',track.map(p=>p.map(Math.round)));

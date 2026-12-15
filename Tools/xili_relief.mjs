// Seamless numeric data for the nine shallow pools. No external image inputs.
// R relief, G mineral tone, B sun-facing slope and cavity shade, A wet stone mask.
import { mkdirSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import assert from 'node:assert/strict';

const out = fileURLToPath(new URL('../Saved/Xili/', import.meta.url));
mkdirSync(out, {recursive:true});
const n=1024, step=256/n, count=n*n;
const index=(x,y)=>(x&(n-1))+n*(y&(n-1));
let seed=710037;
const random=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296);
const clamp=v=>Math.min(1,Math.max(0,v));
const height=new Float32Array(count), tone=new Float32Array(count);
const packed=new Uint8Array(count);
const loop=t=>Math.sin(t*Math.PI*2/n);
const sizes=[7.8,5.6,3.8,2.6,1.7,1.1,.7];
let stones=0;
for(const size of sizes){
  // Test a tighter inner ellipse against earlier stones. Irregular outer
  // shoulders can touch but never overwrite a taller stone.
  for(let t=0;t<Math.ceil(count*step*step/(size*size)*.63);t++){
    const x=Math.floor(random()*n), y=Math.floor(random()*n);
    if(packed[index(x,y)]) continue;
    const a=size*(.73+.51*random())/step,b=a*(.53+.41*random());
    const rot=random()*Math.PI, c=Math.cos(rot),s=Math.sin(rot);
    let open=true;
    for(let j=0;j<12;j++){
      const u=.85*a*Math.cos(Math.PI*j/6),v=.85*b*Math.sin(Math.PI*j/6);
      if(packed[index(x+Math.round(u*c-v*s),y+Math.round(u*s+v*c))])open=false;
    }
    if(!open)continue;
    stones++;
    const colour=.12+.81*random(), h=Math.min(1,step*b*(.101+.096*random()));
    const twist=random()*.28-.14, range=Math.ceil(1.35*a);
    for(let dy=-range;dy<=range;dy++)for(let dx=-range;dx<=range;dx++){
      const u=(c*dx+s*dy)/a,v=(c*dy-s*dx)/b;
      const w=v+.14*u*u+twist*u;
      const d=u*u*(1+twist*v)+w*w*(1-.17*u)+.048*Math.sin(5*u+2*v)*Math.cos(3*v);
      if(d>=1)continue;
      const i=index(x+dx,y+dy),z=h*Math.pow(1-d,.54);
      if(d<.88)packed[i]=1;
      if(z>height[i]){
        height[i]=z;
        tone[i]=colour;
      }
    }
  }
}
const data=Buffer.alloc(18+4*count);
data[2]=2;
data.writeUInt16LE(n,12);
data.writeUInt16LE(n,14);
data[16]=32;
data[17]=40;
let area=0;
for(let y=0;y<n;y++)for(let x=0;x<n;x++){
  const i=index(x,y), k=18+4*i;
  const z=height[i],dx=height[index(x+1,y)]-height[index(x-1,y)];
  const dy=height[index(x,y+1)]-height[index(x,y-1)];
  const shade=(.67+4.7*dx+3.2*dy)/Math.sqrt(1+67*(dx*dx+dy*dy));
  const cavity=clamp(4*(height[index(x-4,y-2)]-z)+2*(height[index(x+3,y+3)]-z));
  const grit=.14*(random()-.5)+.045*loop(13*x+9*y)*loop(17*y-8*x);
  data[k]=Math.round(255*clamp(.19+.77*shade-.36*cavity+grit));
  data[k+1]=Math.round(255*clamp((z>0?tone[i]:.23)+grit));
  data[k+2]=Math.round(255*clamp(z));
  data[k+3]=Math.round(255*clamp(z*24));
  if(z>0)area++;
}
assert(stones>700 && area/count>.35 && area/count<.96);
writeFileSync(out+'T_XiliBed.tga',data);
console.log('JC_XILI_RELIEF',stones,'stones',area/count,'coverage');

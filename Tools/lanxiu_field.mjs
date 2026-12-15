// Tileable density, sunward depth and fine turbulence. Linear RGB, 1024 square.
import { mkdirSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import assert from 'node:assert/strict';

const out = fileURLToPath(new URL('../Saved/Lanxiu/', import.meta.url));
mkdirSync(out, {recursive:true});
const n=1024;
let seed=782498;
const random=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296);
const grid=Float32Array.from({length:n*n},random);
const ease=x=>x*x*(3-2*x);
const mix=(a,b,t)=>a+(b-a)*t;
function field(x,y,s) {
  const q=s-1, a=Math.floor(x*s), b=Math.floor(y*s);
  const u=ease(x*s-a), v=ease(y*s-b);
  const i=(a&q), j=(a+1)&q, r=(b&q)*n, t=((b+1)&q)*n;
  return mix(mix(grid[r+i],grid[r+j],u),mix(grid[t+i],grid[t+j],u),v)-.5;
}
const index=(x,y)=>(x&1023)+n*(y&1023);
const density=new Float32Array(n*n), detail=new Float32Array(n*n);
for(let y=0; y<n; ++y) for(let x=0; x<n; ++x) {
  const i=index(x,y), a=x/n,b=y/n;
  const u=a+.052*field(a,b,8)+.009*field(a,b,32);
  const v=b+.035*field(b,a,8)+.009*field(a,b,16);
  let value=0, grain=0;
  for(let s=4,gain=.69;s<=512;s*=2,gain*=.66) {
    const f=field(u,v,s);
    value+=gain*f;
    if(s>=32) grain+=gain*f;
  }
  density[i]=value+.51;
  detail[i]=.5+2.9*grain;
}
const bytes=Buffer.alloc(18+3*n*n);
bytes[2]=2;
bytes.writeUInt16LE(n,12);
bytes.writeUInt16LE(n,14);
bytes[16]=24;
bytes[17]=32;
const pack=x=>Math.round(Math.max(0,Math.min(1,x))*255);
let area=0;
for(let y=0; y<n; ++y) for(let x=0; x<n; ++x) {
  const i=index(x,y), k=18+3*i;
  const h=density[i];
  const slope=h-.5*(density[index(x-8,y-5)]+density[index(x-27,y-18)]);
  bytes[k]=pack(detail[i]);
  bytes[k+1]=pack(.5+1.7*slope);
  bytes[k+2]=pack(h);
  if(h>.61) ++area;
}
assert(area>.16*n*n && area<.47*n*n);
writeFileSync(out+'T_LanxiuField.tga',bytes);
console.log('JC_LANXIU_FIELD',area/(n*n));

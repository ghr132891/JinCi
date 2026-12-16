#!/usr/bin/env node
// Rasterize real autumn branches, fan meshes and masked shoots in eight directions.
// Run the UE serial tree export first. Coordinates are fractions of trunk height.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {readFile} from 'node:fs/promises';
import {homedir} from 'node:os';
import {join} from 'node:path';

const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const mask=await sharp('Saved/Linting/T_LintingFans.png').raw().toBuffer({resolveWithObject:true});
assert(mask.info.width===1024 && mask.info.height===1024 && mask.info.channels===4);
const north=process.argv.includes('--xingying');
const base=north?'Saved/Xingying':'Saved/Qiuying';
const allPlants=[[-30870,1530,635],[-27234,-1490,660],[-20410,1570,666],[-16834,7250,642],
              [-15058,4740,706],[-9945,-4650,640],[-8520,-7120,650],[-7730,-1520,610]];
const plants=north?allPlants.slice(3,5):allPlants;
// Catch an accidental change to the order of the eight horizontal strips.
const shader=await readFile('Tools/qiuying_import.py','utf8');
for (const [row,plant] of plants.entries()) {
  const tuple=[...plant,north?row+3:row].map(x=>x+'.').join(',');
  assert(shader.includes('float4('+tuple+')'),'tree table mismatch at row '+row);
}
const N=512, size=N*8, height=N*plants.length, buffer=Buffer.alloc(size*height*4);
const depth=new Float32Array(N*N);
const bound=t=>Math.min(255,Math.max(0,Math.round(t)));
function draw(v,a,kind,nx,ny,offset) {
  const b=a+8,c=a+16;
  // Slight upward tilt. The shader uses the same height and width per cell.
  const dx=v[a]*nx+v[a+1]*ny, dy=v[b]*nx+v[b+1]*ny, dz=v[c]*nx+v[c+1]*ny;
  const x0=(.5+(nx*v[a+1]-ny*v[a])/1.96)*N;
  const x1=(.5+(nx*v[b+1]-ny*v[b])/1.96)*N;
  const x2=(.5+(nx*v[c+1]-ny*v[c])/1.96)*N;
  const y0=(1.48-v[a+2]+.12*dx)*N/1.56;
  const y1=(1.48-v[b+2]+.12*dy)*N/1.56;
  const y2=(1.48-v[c+2]+.12*dz)*N/1.56;
  const det=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);
  if (Math.abs(det)<1e-7) return;
  const lowX=Math.max(0,Math.floor(Math.min(x0,x1,x2))), highX=Math.min(N,Math.ceil(Math.max(x0,x1,x2)));
  const lowY=Math.max(0,Math.floor(Math.min(y0,y1,y2))), highY=Math.min(N,Math.ceil(Math.max(y0,y1,y2)));
  for (let y=lowY;y<highY;++y) for(let x=lowX;x<highX;++x) {
    const u=((x+.5-x0)*(y2-y0)-(y+.5-y0)*(x2-x0))/det;
    const w=((y+.5-y0)*(x1-x0)-(x+.5-x0)*(y1-y0))/det;
    const t=1-u-w;
    if (u<0 || w<0 || t<0) continue;
    const d=dx*t+dy*u+dz*w;
    const i=y*N+x;
    if(d>=depth[i]) continue;
    let gain=kind===0?.68:.94;
    if (kind===2) {
      const s=Math.min(1023,Math.floor(1024*(v[a+3]*t+v[b+3]*u+v[c+3]*w)));
      const r=Math.min(1023,Math.floor(1024*(v[a+4]*t+v[b+4]*u+v[c+4]*w)));
      const texel=(r*1024+s)*4;
      if(mask.data[texel+3]<92) continue;
      gain=(.40+mask.data[texel+1]*.0044)*(1-.68*mask.data[texel]/255);
    }
    // The inside of a crown reflects less skylight than outer leaves.
    gain*=.68+.38*(1-y/N)+.36*Math.min(.6,Math.abs(d));
    const j=(offset+y*size+x)*4;
    for(let k=0;k<3;++k)
      buffer[j+k]=bound((t*v[a+5+k]+u*v[b+5+k]+w*v[c+5+k])*gain);
    buffer[j+3]=255;
    depth[i]=d;
  }
}
for(const [row,plant] of plants.entries()) {
  const raw=await readFile(base+'/trees/tree_'+plant[0]+'.bin');
  const v=new Float32Array(raw.buffer,raw.byteOffset,raw.length/4);
  assert.deepEqual([...v.slice(0,3)],plant);
  assert(v.every(Number.isFinite));
  const coverage=[];
  for(let k=0;k<8;++k) {
    depth.fill(Infinity);
    const angle=k*Math.PI/4;
    let p=3;
    for (const layer of [0,1,2]) {
      const count=v[p++];
      assert(count>0 && count%3===0 && p+count*8<=v.length);
      if(layer===1) assert.equal(count,(north && row===1?1750:630)*14*3);
      if(layer===2) assert.equal(count,840*8*3);
      for(let i=0;i<count;i+=3,p+=24)
        draw(v,p,layer,Math.cos(angle),Math.sin(angle),(row*size+k)*N);
    }
    assert.equal(p,v.length);
    let covered=0;
    for(let i=0;i<N*N;++i) if(Number.isFinite(depth[i])) {
      assert(i%N>=4 && i%N<N-4 && i>=4*N && i<N*(N-4),'clipped tree '+plant[0]+' at '+k);
      ++covered;
    }
    coverage.push(covered/(N*N));
  }
  assert(Math.min(...coverage)>.04 && Math.max(...coverage)<.65);
  console.log('JC_QIUYING_ROW',row,plant[0],coverage.map(x=>x.toFixed(3)).join(' '));
}
const img=sharp(buffer,{raw:{width:size,height,channels:4}});
const result=img.resize(2048,height/2,{kernel:'linear'}).png();
const path=base+(north?'/T_XingyingTrees.png':'/T_QiuyingTrees.png');
if(process.argv.includes('--check')) {
  const [actual,expected]=await Promise.all([result.toBuffer(),readFile(path)]);
  assert(actual.equals(expected),'atlas differs from saved bake');
  console.log('JC_QIUYING_REBAKE_OK views='+8*plants.length+' bytes='+actual.length);
} else await result.toFile(path);

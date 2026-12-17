#!/usr/bin/env node
// Orthographic coverage of the native reed and stone triangles above the waterline.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {readFile} from 'node:fs/promises';
import {homedir} from 'node:os';
import {join} from 'node:path';
const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const base='Saved/Yeying';
const header=await readFile('Source/JinCi/NorthBank.h','utf8');
const sites=[...header.matchAll(/{(-?\d+), (-?\d+), (\d+), (\d+), (-?1)}/g)].map(m=>m.slice(1).map(Number));
assert.equal(sites.length,8);
const W=512,H=256,width=W*8,height=H*32;
const img=Buffer.alloc(width*height*3);
const zbuf=new Float32Array(W*H);
const clamp=x=>Math.min(255,Math.max(0,Math.round(x)));

function draw(v,k,offset) {
    const b=k+6,c=k+12;
    const x0=v[k],x1=v[b],x2=v[c],y0=v[k+1],y1=v[b+1],y2=v[c+1];
    const det=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);
    if(Math.abs(det)<1e-7) return;
    const xMin=Math.floor(Math.min(x0,x1,x2)),xMax=Math.ceil(Math.max(x0,x1,x2));
    const yMin=Math.floor(Math.min(y0,y1,y2)),yMax=Math.ceil(Math.max(y0,y1,y2));
    for(let y=yMin;y<yMax;y++) for(let x=xMin;x<xMax;x++) {
        const u=((x+.5-x0)*(y2-y0)-(y+.5-y0)*(x2-x0))/det;
        const w=((y+.5-y0)*(x1-x0)-(x+.5-x0)*(y1-y0))/det;
        const t=1-u-w;
        if(t<0 || u<0 || w<0) continue;
        const z=t*v[k+3]+u*v[b+3]+w*v[c+3];
        if(z<0) continue;
        assert(x>=6 && x<W-6 && y>=6 && y<H-6,'clipped stand');
        const p=y*W+x,d=t*v[k+2]+u*v[b+2]+w*v[c+2];
        if(d>=zbuf[p]) continue;
        zbuf[p]=d;
        const i=(offset+y*width+x)*3;
        // Linear RGB data. R and G store the coverage of blades and stones.
        // B stores the light received by the visible surface, premultiplied.
        img[i]=v[k+4] ? 255 : 0;
        img[i+1]=255-img[i];
        img[i+2]=clamp(t*v[k+5]+u*v[b+5]+w*v[c+5]);
    }
}

let count=0,stones=0;
for(const [row,[x,y]] of sites.entries()) {
    const raw=await readFile(base+'/stands/bank_'+x+'.bin');
    assert.equal(raw.length%96,0);
    const mesh=new Float32Array(raw.buffer,raw.byteOffset,raw.length/4);
    assert(mesh.every(Number.isFinite));
    const v=new Float32Array(mesh.length/8*6);
    for(let i=0;i<mesh.length;i+=8){
        const u=mesh[i+3];
        assert(u===-2 || (u>=2 && u<=3));
        if(u<0) ++stones;
    }
    count+=mesh.length/24;
    const samples=[];
    for(let h=0;h<4;h++) for(let a=0;a<8;a++){
        zbuf.fill(Infinity);
        const az=(a*20-70)*Math.PI/180,el=(h*16+6)*Math.PI/180;
        const sx=Math.sin(az),cy=Math.cos(az),se=Math.sin(el),ce=Math.cos(el);
        for(let i=0,j=0;i<mesh.length;i+=8,j+=6){
            const X=mesh[i],Y=mesh[i+1]*Math.sign(y),Z=mesh[i+2];
            const along=X*sx+Y*cy;
            v[j]=(.5+(X*cy-Y*sx)/256)*W;
            v[j+1]=(88+48*se-(Z*ce-along*se))*H/(98+168*se);
            v[j+2]=along*ce+Z*se;
            v[j+3]=Z;
            v[j+4]=mesh[i+3]>0;
            v[j+5]=(.24*mesh[i+5]+.64*mesh[i+6]+.12*mesh[i+7])*2.8;
        }
        const offset=(row*4+h)*H*width+a*W;
        for(let k=0;k<v.length;k+=18) draw(v,k,offset);
        let covered=0;
        for(const sample of zbuf) if(Number.isFinite(sample)) ++covered;
        samples.push(covered/(W*H));
    }
    assert(Math.min(...samples)>.002 && Math.max(...samples)<.45);
    console.log('JC_YEYING_ROW',row,x,Math.min(...samples).toFixed(4),Math.max(...samples).toFixed(4));
}
assert.equal(stones/3,96*108);
assert.equal(count,33376);
const result=await sharp(img,{raw:{width,height,channels:3}})
    .resize(width/2,height/2,{kernel:'linear'}).png().toBuffer();
const output=base+'/T_YeyingBank.png';
if(process.argv.includes('--check')) assert(result.equals(await readFile(output)));
else {
    const {writeFile}=await import('node:fs/promises');
    await writeFile(output,result,{flag:'wx'});
}
console.log('JC_YEYING_BAKE faces='+count+' views=256 size=2048x4096 bytes='+result.length);

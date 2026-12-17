#!/usr/bin/env node
// Project the water-stage triangles onto the centre plane of each bank.
// Each ray slope has its own depth test. No player data or scene captures.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {readFile,writeFile} from 'node:fs/promises';
import {homedir} from 'node:os';
import {join} from 'node:path';
const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const root='Saved/Suiying/';
const W=2048,H=256;
const image=Buffer.alloc(4096*2048*3);
const depth=new Float32Array(W*H),tile=Buffer.alloc(W*H*3);
const clamp=x=>Math.min(255,Math.max(0,Math.round(x)));

function raster(v,k) {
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
        if(z<0) continue; // Below the waterline.
        assert(x>=6 && x<W-6 && y>=6 && y<H-6,'clipped bank');
        const pixel=y*W+x,d=t*v[k+2]+u*v[b+2]+w*v[c+2];
        if(d>=depth[pixel]) continue;
        depth[pixel]=d;
        // R and G are foliage and grain coverage. B stores premultiplied light.
        tile[pixel*3]=v[k+4]?0:255;
        tile[pixel*3+1]=255-tile[pixel*3];
        tile[pixel*3+2]=clamp(t*v[k+5]+u*v[b+5]+w*v[c+5]);
    }
}

for(const [side,hand] of ['left','right'].entries()){
    const raw=await readFile(root+'Export/Saved/suiying_'+hand+'.bin');
    assert.equal(raw.length,72*(side?21892:20736));
    const mesh=new Float32Array(raw.buffer,raw.byteOffset,raw.length/4);
    assert(mesh.every(Number.isFinite));
    const v=new Float32Array(mesh.length);
    const counts=[];
    for(let h=0;h<4;h++) for(let a=0;a<8;a++){
        tile.fill(0);
        depth.fill(Infinity);
        const slopeX=a*.60-2.10,slopeZ=h*.26+.08;
        for(let j=0;j<v.length;j+=6){
            const x=mesh[j],y=mesh[j+1],z=mesh[j+2];
            v[j]=(480+x-y*slopeX)*W/672;
            v[j+1]=(64-z+y*slopeZ)*H/88;
            v[j+2]=y;
            v[j+3]=z;
            v[j+4]=mesh[j+5]>5.5;
            v[j+5]=(.34*mesh[j+3]+.66*mesh[j+4])*2.1;
        }
        for(let j=0;j<v.length;j+=18) raster(v,j);
        const offset=(side*8+h*2+Math.floor(a/4))*128*4096+(a%4)*1024;
        let leaf=0,seed=0;
        for(let y=0;y<H;y+=2) for(let x=0;x<W;x+=2){
            const dst=(offset+(y/2)*4096+x/2)*3;
            for(let channel=0;channel<3;channel++){
                const i=(y*W+x)*3+channel;
                image[dst+channel]=clamp(.25*(tile[i]+tile[i+3]+tile[i+3*W]+tile[i+3*W+3]));
            }
            leaf+=image[dst]; seed+=image[dst+1];
        }
        assert(leaf>255*1500 && seed>255*45,'missing grass or seed heads');
        counts.push(Math.round((leaf+seed)/255));
    }
    console.log(hand,'faces',mesh.length/18,'coverage',Math.min(...counts),Math.max(...counts));
}
const result=await sharp(image,{raw:{width:4096,height:2048,channels:3}}).png().toBuffer();
const file=root+'T_SuiyingBank.png';
if(process.argv.includes('--check')) assert(result.equals(await readFile(file)));
else await writeFile(file,result,{flag:'wx'});
console.log('JC_SUIYING_BAKE views=64 size=4096x2048 bytes='+result.length);

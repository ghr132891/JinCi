#!/usr/bin/env node
// Rasterize 3 x 5 x 8 orthographic views, with four coverage samples per texel.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {readFile,writeFile} from 'node:fs/promises';
import {homedir} from 'node:os';
import {join} from 'node:path';
const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const root='Saved/Pujing', file=root+'/T_PujingBank.png';
const w=1024,h=512,width=4096,height=4096;
const atlas=Buffer.alloc(width*height*3), depth=new Float32Array(w*h);
const cover=new Uint8Array(w*h), light=new Uint8Array(w*h);
const pools=[-14220,-12650,-11080];

function face(p,a,kind){
    const b=a+5,c=a+10,ax=p[a],ay=p[a+1],bx=p[b],by=p[b+1],cx=p[c],cy=p[c+1];
    const det=(bx-ax)*(cy-ay)-(cx-ax)*(by-ay);
    if(Math.abs(det)<1e-7)return;
    const x0=Math.ceil(Math.min(ax,bx,cx)),x1=Math.floor(Math.max(ax,bx,cx));
    const y0=Math.ceil(Math.min(ay,by,cy)),y1=Math.floor(Math.max(ay,by,cy));
    for(let y=y0;y<=y1;++y)for(let x=x0;x<=x1;++x){
        const v=((x-ax)*(cy-ay)-(y-ay)*(cx-ax))/det;
        const t=((y-ay)*(bx-ax)-(x-ax)*(by-ay))/det;
        const u=1-v-t;
        if(u<0||v<0||t<0||u*p[a+3]+v*p[b+3]+t*p[c+3]<0)continue;
        const idx=y*w+x,d=u*p[a+2]+v*p[b+2]+t*p[c+2];
        if(d>=depth[idx])continue;
        depth[idx]=d;
        cover[idx]=kind;
        light[idx]=Math.round(u*p[a+4]+v*p[b+4]+t*p[c+4]);
    }
}
for(const [pool,x] of pools.entries()){
    const bytes=await readFile(root+'/stands/bank_'+x+'.bin');
    const mesh=new Float32Array(bytes.buffer,bytes.byteOffset,bytes.length/4);
    assert.equal(mesh.length,19224*24);
    assert(mesh.every(Number.isFinite));
    const p=new Float32Array(mesh.length/8*5);
    for(let row=0;row<5;++row)for(let col=0;col<8;++col){
        const az=(20*col-70)*Math.PI/180,el=(6+12*row)*Math.PI/180;
        const sx=Math.sin(az),cy=Math.cos(az),se=Math.sin(el),ce=Math.cos(el);
        const edge=(245*Math.abs(sx)+136*cy)*se+22;
        const top=148*ce+edge;
        depth.fill(Infinity);cover.fill(0);light.fill(0);
        for(let i=0,k=0;i<mesh.length;i+=8,k+=5){
            const x=mesh[i],y=mesh[i+1],z=mesh[i+2],along=x*sx+y*cy;
            p[k]=w*(.5+(x*cy-y*sx)/576)-.5;
            p[k+1]=h*(top-z*ce+along*se)/(top+edge)-.5;
            assert(p[k]>=16&&p[k]<w-16&&p[k+1]>=16&&p[k+1]<h-16);
            p[k+2]=along*ce+z*se;
            p[k+3]=z;
            p[k+4]=Math.min(255,2.7*(.24*mesh[i+5]+.64*mesh[i+6]+.12*mesh[i+7]));
            const u=mesh[i+3];
            assert((u>=2&&u<=3)||(u>=4&&u<=5)||(u>=6&&u<=7));
            if(i%24===16)face(p,k-10,u>=6?2:1);
        }
        let heads=0,leaves=0;
        for(let j=0;j<h;j+=2)for(let i=0;i<w;i+=2){
            const idx=j*w+i;
            const offset=3*(((pool*5+row)*h/2+j/2)*width+col*w/2+i/2);
            let a=0,b=0,l=0;
            for(const m of [idx,idx+1,idx+w,idx+w+1]){
                a+=cover[m]===1;b+=cover[m]===2;l+=light[m];
            }
            atlas[offset]=Math.round(a*63.75);
            atlas[offset+1]=Math.round(b*63.75);
            atlas[offset+2]=Math.round(l/4);
            heads+=b;leaves+=a;
        }
        assert(heads>20&&leaves>1000,[pool,row,col,heads,leaves]);
    }
}
if(process.argv.includes('--check')){
    const raw=await sharp(await readFile(file)).raw().toBuffer();
    assert(raw.equals(atlas),'stale atlas');
}else{
    const png=await sharp(atlas,{raw:{width,height,channels:3}}).png().toBuffer();
    await writeFile(file,png,{flag:'wx'});
}
console.log('PUJING views=120 banks=3 faces=57672 samples=4');

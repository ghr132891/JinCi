// Greyscale luminance profiles on the paired, fixed 1280 x 800 cameras.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {homedir} from 'node:os';
import {join} from 'node:path';
const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const frame=(side,i)=>sharp('Saved/Taijing/'+side+'/Taijing_'+String(i).padStart(4,'0')+'.png')
    .greyscale().raw().toBuffer();
const pair=i=>Promise.all(['before','after'].map(s=>frame(s,i)));

// Compare the visible flower beds and the unchanged interaction prompt.
function diff(a,b,box){
    const [x,y,w,h]=box;
    let sum=0,count=0;
    for(let j=y;j<y+h;j++)for(let i=x;i<x+w;i++){
        const k=1280*j+i;
        const d=Math.abs(a[k]-b[k]);
        sum+=d;
        if(d>=12)count++;
    }
    return [sum/(w*h),count];
}
for(const base of [0,90,180]){
    const box=base===0?[0,345,230,165]:base===90?[550,280,380,225]:[20,350,1240,445];
    let last;
    for(const t of [8,23,38,53,68,83]){
        const [a,b]=await pair(base+t);
        assert(a.length===1280*800 && b.length===a.length);
        const [mean,changed]=diff(a,b,box);
        const [motion,active]=last?diff(b,last,box):[0,0];
        console.log(base+t,mean.toFixed(2),changed,motion.toFixed(2),active);
        const minPixels=base===0?2100:base===90?12000:64000;
        assert(mean>2 && mean<20 && changed>minPixels,'Missing bed or camera shift '+(base+t));
        if(last && base===180)
            assert(motion>.25 && motion<8 && active>1500,'Close-up motion '+(base+t));
        if(!base) {
            const [prompt]=diff(a,b,[472,609,336,42]);
            assert(prompt<1,'Interaction prompt changed');
        }
        last=b;
    }
}

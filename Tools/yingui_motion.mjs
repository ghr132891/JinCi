// Greyscale luminance profiles on the paired, fixed 1280 x 800 cameras.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {homedir} from 'node:os';
import {join} from 'node:path';
const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const frame=(side,i)=>sharp('Saved/Yingui/'+side+'/Yingui_'+String(i).padStart(4,'0')+'.png')
    .greyscale().raw().toBuffer();
const pair=i=>Promise.all(['before','after'].map(s=>frame(s,i)));


function measure(a,b,[x0,y0,x1,y1]){
    assert(a.length===1280*800 && b.length===a.length);
    let sum=0,changed=0;
    for(let y=y0;y<y1;y++)for(let k=y*1280+x0;k<y*1280+x1;k++){
        const d=Math.abs(a[k]-b[k]);
        sum+=d;
        if(d>=10)changed++;
    }
    const n=(x1-x0)*(y1-y0);
    return [sum/n,changed/n];
}
// The gate must change substantially, with a stable patch outside the gate.
for (const [start,gate,control] of [
    [0,[341,144,820,532],[32,35,306,104]],
    [90,[183,119,1033,661],[23,48,119,262]]
]){
    let delta=0,baseline=0;
    for(let i=start;i<start+90;i++){
        const [a,b]=await pair(i);
        delta+=measure(a,b,gate)[1]/90;
        baseline+=measure(a,b,control)[1]/90;
    }
    console.log('gate',start,'changed',delta.toFixed(4),'control',baseline.toFixed(4));
    assert(delta>.25 && baseline<.045);
}

// The landings have different X coordinates. Measure traversal within each take.
for(const side of ['before','after']){
    const start=await frame(side,180);
    const end=await frame(side,269);
    const delta=measure(start,end,[379,195,893,595])[1];
    console.log('return',side,'changed',delta.toFixed(4));
    assert(delta>.3);
}

// Greyscale luminance profiles on the paired, fixed 1280 x 800 cameras.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {homedir} from 'node:os';
import {join} from 'node:path';
const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const frame=(side,i)=>sharp('Saved/Yuanjie/'+side+'/Yuanjie_'+String(i).padStart(4,'0')+'.png')
    .greyscale().raw().toBuffer();
const pair=i=>Promise.all(['before','after'].map(s=>frame(s,i)));

// Compare all frames. A late material bind can reveal the bare treads for
// only one frame and disappear again before the next fixed checkpoint.
let peak=0, peakFrame=0, maxCount=0, maxNear=0;
for(let i=0;i<270;++i){
    const [a,b]=await pair(i);
    assert(a.length===1280*800 && b.length===a.length);
    let sum=0,changed=0;
    for(let k=0;k<a.length;k++){
        const diff=Math.abs(a[k]-b[k]);
        sum+=diff;
        if(diff>=6)changed++;
    }
    const mean=sum/a.length;
    if(mean>peak){peak=mean;peakFrame=i;}
    if(i>=100 && i<=230)maxNear=Math.max(maxNear,mean);
    maxCount=Math.max(maxCount,changed);
    if([20,44,76,77,78,109,144,167,243,244,265].includes(i)) console.log(i,mean.toFixed(5),changed);
    assert(mean<.12 && changed<4000,'Water continuity or camera mismatch '+i);
}
assert(maxNear<.015,'Refraction changed at close range');
console.log('peak',peakFrame,peak.toFixed(5),'changed',maxCount,'close',maxNear.toFixed(5));

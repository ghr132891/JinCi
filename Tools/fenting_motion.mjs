// Greyscale luminance profiles on the paired, fixed 1280 x 800 cameras.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {homedir} from 'node:os';
import {join} from 'node:path';
const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const frame=(side,i)=>sharp('Saved/Fenting/'+side+'/Fenting_'+String(i).padStart(4,'0')+'.png')
    .greyscale().raw().toBuffer();
const pair=i=>Promise.all(['before','after'].map(s=>frame(s,i)));

// Compare at matching times. Check local regions as well as the entire frame
// so a missing bed cannot be hidden by large areas of unchanged paving.
const stats=await Promise.all([0,1,2].map(async shot=>{
    let peak=0,total=0,peakLocal=0,peakCount=0,frame=-1;
    for(let i=shot*90;i<(shot+1)*90;i++) {
        const [a,b]=await pair(i);
        assert(a.length===1280*800 && b.length===a.length);
        let sum=0,count=0;
        const regions=new Uint32Array(160);
        for(let k=0;k<a.length;k++){
            const d=Math.abs(a[k]-b[k]);
            sum+=d;
            if(d>=12)count++;
            regions[16*Math.floor(k/(1280*80))+Math.floor((k%1280)/80)]+=d;
        }
        const mean=sum/a.length;
        if(mean>peak){peak=mean;frame=i;}
        total+=mean;
        peakCount=Math.max(peakCount,count);
        peakLocal=Math.max(peakLocal,Math.max(...regions)/6400);
    }
    return {shot,average:total/90,peak,peakLocal,peakCount,frame};
}));
for(const row of stats){
    console.log(JSON.stringify(row));
    assert(row.average<.15 && row.peak<.5 && row.peakLocal<9 && row.peakCount<6500,
        'Check the planting and camera on shot '+row.shot);
}

// Greyscale luminance profiles on the paired, fixed 1280 x 800 cameras.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {homedir} from 'node:os';
import {join} from 'node:path';
const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const frame=(side,i)=>sharp('Saved/Yurun/'+side+'/Yurun_'+String(i).padStart(4,'0')+'.png')
    .greyscale().raw().toBuffer();
const pair=i=>Promise.all(['before','after'].map(s=>frame(s,i)));


// Average absolute change and signed darkening over preselected regions.
// Include a distant facade and submerged surface as negative controls.
const windows=[
    [[570,360,770,477],[365,22,910,133]],
    [[252,425,1180,758],[200,0,860,111]],
    [[179,365,331,635],[820,227,1180,588]]
];
const stats=[];
for (const [shot,start,end] of [[0,0,90],[1,90,180],[2,180,195],[2,250,270]]) {
    const sums=[0,0,0,0];
    for(let i=start;i<end;i++) {
        const [a,b]=await pair(i);
        assert(a.length===1280*800 && b.length===a.length);
        for (const [j,[x0,y0,x1,y1]] of windows[shot].entries()){
            let delta=0,abs=0;
            for (let y=y0;y<y1;y++)for(let k=y*1280+x0;k<y*1280+x1;k++){
                const diff=a[k]-b[k];
                abs+=Math.abs(diff);
                delta+=diff;
            }
            const n=(end-start)*(x1-x0)*(y1-y0);
            sums[j*2]+=abs/n;
            sums[j*2+1]+=delta/n;
        }
    }
    console.log(start,end,sums.map(v=>v.toFixed(3)));
    stats.push(sums);
}
const [play,close,flooded,exposed]=stats;
for(const [abs,drop,control] of [play,close,exposed]){
    assert(drop>1 && drop<24 && abs<28,'Missing or excessive darkening');
    assert(control<1,'Unrelated geometry changed');
}
assert(flooded[0]<1 && flooded[2]<1,'Bridge film leaked through the water');

// Greyscale luminance profiles on the paired, fixed 1280 x 800 cameras.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {homedir} from 'node:os';
import {join} from 'node:path';
const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const frame=(side,i)=>sharp('Saved/Gongji/'+side+'/Gongji_'+String(i).padStart(4,'0')+'.png')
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
// Check the silhouette, doorway and the reflected strip of silt under
// the opening. The small interior crop must still see the far bank.
const views=[
    [0,90,[256,153,654,423],[30,31,300,98]],
    [90,180,[453,270,862,499],[40,277,320,370]],
    [180,206,[194,27,899,510],[890,38,1142,199]],
    [249,270,[194,27,899,510],[890,38,1142,199]]
];
const stats=[],black=Buffer.alloc(1280*800);
for(const [start,end,crop,control] of views){
    const sums=[0,0,0];
    let low=255,high=0;
    for(let i=start;i<end;i++){
        const [a,b]=await pair(i);
        const values=[...measure(a,b,crop),measure(a,b,control)[0]];
        for(let j=0;j<sums.length;j++)sums[j]+=values[j]/(end-start);
        if(start===90){
            // Through the aperture vs. the keystone and the dark spandrel.
            const mean=box=>measure(b,black,box)[0];
            const contrast=mean([671,444,736,478])-mean([613,318,675,354]);
            low=Math.min(low,contrast);
            high=Math.max(high,contrast);
        }
    }
    if(start===90) {
        console.log('opening contrast',low,high);
        assert(low>14 && high-low<4,'Occluded or unstable water opening');
    }
    console.log(start,end,sums.map(v=>v.toFixed(5)));
    stats.push(sums);
}
const [player,near,flooded,exposed]=stats;
assert(player[1]>.025 && near[1]>.45,'Stair footing not visible');
assert(stats.every(row=>row[2]<.5),'Unexpected HUD or background difference');
// The stone border above the water changes even before the foot is exposed.
assert([flooded,exposed].every(row=>row[1]>.001 && row[1]<.025),'Check tread or water alignment');

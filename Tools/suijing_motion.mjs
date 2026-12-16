// Greyscale luminance profiles on the paired, fixed 1280 x 800 cameras.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {homedir} from 'node:os';
import {join} from 'node:path';
const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const frame=(side,i)=>sharp('Saved/Suijing/'+side+'/Suijing_'+String(i).padStart(4,'0')+'.png')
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

// Pale petals in front of the shaded arch, with no foliage at this height
// in the original. Track the bright centroid, not the changing water below.
function petals(image){
    let n=0,x=0;
    for(let y=293;y<378;y++)for(let i=492;i<631;i++){
        if(image[y*1280+i]>=137){n++;x+=i;}
    }
    return [n,n ? x/n : 0];
}
// Match the unchanged full-detail silhouette, then inspect the entire
// dolly and a fixed crop around the patch centred at the look-at point.
const views=[
    [0,90,[239,222,681,466]],
    [90,180,[120,285,1068,632]],
    [180,210,[370,205,901,636]],
    [210,240,[500,290,750,509]],
    [240,270,[540,330,734,469]]
];
const stats=[];
let maxShift=0;
for(const [start,end,crop] of views){
    let avg=0, peak=0, worst=0, global=0, step=0, last=0;
    for(let i=start;i<end;i++){
        const [a,b]=await pair(i);
        const [d,f]=measure(a,b,crop);
        avg+=d/(end-start);
        peak=Math.max(peak,d);
        worst=Math.max(worst,f);
        global=Math.max(global,measure(a,b,[0,0,1280,800])[1]);
        if(i>start) step=Math.max(step,Math.abs(f-last));
        last=f;
        if(start===90){
            const [n,x]=petals(a),[m,y]=petals(b);
            assert(n>180 && m>180,'Missing flower highlight');
            maxShift=Math.max(maxShift,Math.abs(x-y));
        }
    }
    console.log(start,end,'crop mean, peak, changed peak, whole peak, step',
                [avg,peak,worst,global,step].map(x=>x.toFixed(6)));
    stats.push({avg,peak,worst,global,step});
}
console.log('Max flower centroid offset',maxShift);
const [player,close,inward,middle,far]=stats;
assert(close.avg<.12 && close.worst<.002 && maxShift<.75,'Near foliage changed');
assert(player.worst<.004 && stats.every(s=>s.global<.005),'Unexpected framing drift');
assert(inward.worst<.005 && middle.peak<1.3 && far.peak<1.8,'Loss of plant silhouette');
assert(middle.worst<.02 && far.worst<.025 && Math.max(middle.step,far.step)<.011,
       'Abrupt change during the dolly');

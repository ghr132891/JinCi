// Greyscale luminance profiles on the paired, fixed 1280 x 800 cameras.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {homedir} from 'node:os';
import {join} from 'node:path';
const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const frame=(side,i)=>sharp('Saved/Baijie/'+side+'/Baijie_'+String(i).padStart(4,'0')+'.png')
    .greyscale().raw().toBuffer();
const pair=i=>Promise.all(['before','after'].map(s=>frame(s,i)));


// Compare a stair crop and a control crop at each matched camera position.
// For the draining shot check the same patch both before and after exposure.
function measure(a,b,[x0,y0,x1,y1]){
    assert(a.length===1280*800 && b.length===a.length);
    let sum=0,count=0,contrast=0;
    for(let y=y0;y<y1;y++)for(let k=y*1280+x0;k<y*1280+x1;k++){
        const d=Math.abs(a[k]-b[k]);
        sum+=d;
        if (d>=12)count++;
        contrast+=Math.abs(b[k]-b[k-1280])-Math.abs(a[k]-a[k-1280]);
    }
    const n=(x1-x0)*(y1-y0);
    return [sum/n,count/n,contrast/n];
}
const views=[
    [0,90,[360,172,736,353],[16,22,310,124]],
    [90,180,[435,355,827,605],[999,107,1205,390]],
    [180,198,[444,290,690,487],[880,20,1120,206]],
    [250,270,[444,290,690,487],[880,20,1120,206]]
];
const stats=[];
for(const [start,end,stair,control] of views){
    const sums=[0,0,0,0];
    for(let i=start;i<end;i++){
        const [a,b]=await pair(i);
        const values=[...measure(a,b,stair),measure(a,b,control)[0]];
        for(let j=0;j<sums.length;j++)sums[j]+=values[j]/(end-start);
    }
    console.log(start,end,sums.map(v=>v.toFixed(4)));
    stats.push(sums);
}
const [player,near,flooded,exposed]=stats;
for(const [mean,fraction,edge] of [player,near,exposed]){
    assert(mean>4 && fraction>.18,'Missing stair replacement');
    assert(edge>.2,'Tread edges lost their local contrast');
}
assert(flooded[0]<1,'Stairs changed the flooded surface');
assert(player[3]<3 && [near,flooded,exposed].every(sample=>sample[3]<1),
       'Unrelated parts of the scene changed');

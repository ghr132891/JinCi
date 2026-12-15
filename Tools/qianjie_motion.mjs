// Compare 30 Hz offscreen replays with identical controls and clocks.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {homedir} from 'node:os';
import {join} from 'node:path';
const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const frame=(side,i)=>sharp('Saved/Qianjie/'+side+'/Qianjie_'+String(i).padStart(4,'0')+'.png')
    .greyscale().raw().toBuffer();
async function delta(i) {
    const [a,b]=await Promise.all(['before','after'].map(side=>frame(side,i)));
    let sum=0, count=0, left=1280,right=0,top=800,bottom=0;
    for(let k=0;k<a.length;k++){
        const error=Math.abs(a[k]-b[k]);
        sum+=error;
        if(error<6) continue;
        const x=k%1280,y=Math.floor(k/1280);
        left=Math.min(left,x);right=Math.max(right,x);
        top=Math.min(top,y);bottom=Math.max(bottom,y);
        count++;
    }
    console.log(i,(sum/a.length).toFixed(4),count,left,top,right,bottom);
    return {mean:sum/a.length,count};
}
// A change in the upper pool or HUD can hide a camera mismatch. The
// material should be confined to the submerged section of the stairway.
async function compare(i,box){
    const [a,b]=await Promise.all(['before','after'].map(side=>frame(side,i)));
    const [x,y,width,height]=box;
    let sum=0;
    for(let row=y;row<y+height;row++){
        const start=row*1280+x;
        for(let k=start;k<start+width;k++) sum+=Math.abs(a[k]-b[k]);
    }
    return sum/(width*height);
}
for(const i of [31,38,47]){
    const {count,mean}=await delta(i);
    const top=await compare(i,[0,0,1280,125]);
    assert(count>12000 && mean<12 && top<1,'Approach or HUD mismatch '+i);
}
for(const i of [63,86,109]){
    const wet=await compare(i,[575,255,320,200]);
    const far=await compare(i,[70,665,1140,80]);
    assert(wet>4 && wet<75 && far<1,'West stair or open water mismatch '+i);
    console.log('west',i,wet.toFixed(2),far.toFixed(2));
}
const east=[154,165,173,195,265];
const view=[];
for(const i of east) view.push(await delta(i));
assert(view[0].count>65000 && view[1].count>65000 && view[1].mean<35,
       'Missing east stair transmission');
assert(view[2].count<view[1].count && view[3].count<view[2].count*.45 &&
       view[4].mean<.15,'Unexpected stair cover after drain');

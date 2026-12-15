// Compare 30 Hz offscreen replays with identical controls and clocks.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {homedir} from 'node:os';
import {join} from 'node:path';
const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const frame=(side,i)=>sharp('Saved/Tabo/'+side+'/Tabo_'+String(i).padStart(4,'0')+'.png')
    .greyscale().raw().toBuffer();
async function delta(i,sides=['before','pond']) {
    const [a,b]=await Promise.all(sides.map(side=>frame(side,i)));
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
// Three visible wave trains. The full pond and the revealed deck settle
// back to the same pixels, allowing for temporal sampling of foliage.
for(const i of [64,73,83,90]){
    const {count,mean}=await delta(i);
    assert(count>500 && mean<1,'Missing or unbounded stride disturbance '+i);
}
for(const i of [160,168,173]){
    const {count,mean}=await delta(i);
    assert(count>75 && mean<.5,'No water contact during drain '+i);
}
for(const i of [128,207,261]){
    const {mean}=await delta(i);
    assert(mean<.08,'Lingering wave or camera mismatch '+i);
}

// Compare the same interactive pond with and without the two stair sheets.
const stairs=i=>delta(i,['pond','after']);
for(const i of [30,41,73]){
    const {count,mean}=await stairs(i);
    assert(count>35000 && mean<10,'Stair opening or unrelated view change '+i);
}
const high=await stairs(160), falling=await stairs(173), dry=await stairs(207);
assert(high.count>14000 && falling.count>2500 && falling.count<.75*high.count &&
       dry.count<.12*high.count && dry.mean<.08,'Water does not retreat with the steps');

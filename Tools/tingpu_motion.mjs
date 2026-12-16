// Greyscale luminance profiles on the paired, fixed 1280 x 800 cameras.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {homedir} from 'node:os';
import {join} from 'node:path';
const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const frame=(side,i)=>sharp('Saved/Tingpu/'+side+'/Tingpu_'+String(i).padStart(4,'0')+'.png')
    .greyscale().raw().toBuffer();
const pair=i=>Promise.all(['before','after'].map(s=>frame(s,i)));


// Same camera and time for both variants. Check motion on the near plants
// independently of moving reflections or the enemies in the player shot.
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
const views=[
    [0,90,[283,228,630,468],[18,21,309,107]],
    [90,180,[693,393,1051,598],[883,83,1220,255]],
    [180,186,[251,347,965,718],[920,30,1120,207]],
    [248,270,[251,347,965,718],[920,30,1120,207]]
];
const stats=[];
for(const [start,end,crop,control] of views){
    const sums=[0,0,0];
    // The broad crop includes the animated channel. Restrict the motion
    // comparison to leaves in front of the fixed stone side of the stair.
    const motion=start===90 ? [920,470,1000,590] : crop;
    let first,oldFirst,peak=0,oldPeak=0;
    for(let i=start;i<end;i++){
        const [a,b]=await pair(i);
        first??=b;
        oldFirst??=a;
        const values=[...measure(a,b,crop),measure(a,b,control)[0]];
        for(let j=0;j<sums.length;j++)sums[j]+=values[j]/(end-start);
        peak=Math.max(peak,measure(first,b,motion)[0]);
        oldPeak=Math.max(oldPeak,measure(oldFirst,a,motion)[0]);
    }
    console.log(start,end,sums.map(v=>v.toFixed(4)),oldPeak.toFixed(4),peak.toFixed(4));
    stats.push([...sums,oldPeak,peak]);
}
const [player,near,flooded,exposed]=stats;
assert(player[1]>.015 && near[1]>.20 && exposed[1]>.005,'Missing or occluded foliage');
assert(stats.every(row=>row[2]<1),'Unexpected changes in the control crops');
assert(flooded[0]<1 && flooded[1]<.01,'Bed plants leaked through the pond');
assert(near[4]>near[3]+.15 && near[4]<10,'Missing or excessive motion at the stair foot');

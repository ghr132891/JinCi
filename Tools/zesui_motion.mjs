// Greyscale luminance profiles on the paired, fixed 1280 x 800 cameras.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {homedir} from 'node:os';
import {join} from 'node:path';
const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const frame=(side,i)=>sharp('Saved/Zesui/'+side+'/Zesui_'+String(i).padStart(4,'0')+'.png')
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
const views=[
    [0,90,[239,222,681,466],[24,27,287,105]],
    [90,180,[120,285,1068,632],[690,32,1118,193]],
    [180,186,[0,0,1280,800],[657,19,895,92]],
    [186,211,[102,125,1055,689],[657,19,895,92]],
    [211,270,[102,125,1055,689],[657,19,895,92]]
];
const stats=[],centers=[],light=[],previous=[];
for(const [start,end,crop,control] of views){
    const sums=[0,0,0];
    let last=0,jump=0;
    for(let i=start;i<end;i++){
        const [a,b]=await pair(i);
        const values=[...measure(a,b,crop),measure(a,b,control)[0]];
        for(let k=0;k<sums.length;k++) sums[k]+=values[k]/(end-start);
        if(start===90){
            const [n,x]=petals(b);
            centers.push(x); light.push(n); previous.push(petals(a)[0]);
        }
        if(i>start) jump=Math.max(jump,Math.abs(values[1]-last));
        last=values[1];
    }
    console.log(start,end,sums.map(v=>v.toFixed(5)),jump.toFixed(5));
    stats.push([...sums,jump]);
}
const span=Math.max(...centers)-Math.min(...centers);
const shift=Math.max(...centers.slice(1).map((x,i)=>Math.abs(x-centers[i])));
console.log('petals',Math.min(...light),Math.max(...light),'old',Math.max(...previous),'span',span,'step',shift);
const [player,near,submerged,emerging,dry]=stats;
assert(player[1]>.014 && near[1]>.16 && dry[1]>.08,'Missing foreground growth');
assert(stats.every(s=>s[2]<.5),'Camera, HUD or masonry shifted');
assert(submerged[0]<.12 && submerged[1]<.002,'Vegetation visible above high water');
assert(emerging[1]>.016 && emerging[1]<dry[1] && emerging[3]<.08,'Abrupt reveal at waterline');
assert(Math.max(...previous)<35 && Math.min(...light)>180,'Pale spray missing or obscured');
assert(span>1 && span<12 && shift<2.5,'Frozen or unstable inflorescence');

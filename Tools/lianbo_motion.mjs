// Greyscale luminance profiles on the paired, fixed 1280 x 800 cameras.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {homedir} from 'node:os';
import {join} from 'node:path';
const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const frame=(side,i)=>sharp('Saved/Lianbo/'+side+'/Lianbo_'+String(i).padStart(4,'0')+'.png')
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
// Player reflection, lamps, high water, emergence and uncovered bed.
// The high-water and drained controls must match across the entire frame.
const views=[
    [0,90,[375,454,914,603],[30,36,298,108]],
    [90,180,[506,403,937,724],[485,9,577,185]],
    [180,198,[0,0,1280,800],[110,47,224,138]],
    [210,233,[327,278,945,699],[534,103,686,143]],
    [249,270,[0,0,1280,800],[87,59,217,183]]
];
const stats=[];
for(const [start,end,crop,control] of views){
    const sums=[0,0,0];
    let first,peak=0;
    for(let i=start;i<end;i++){
        const [a,b]=await pair(i);
        first??=b;
        const values=[...measure(a,b,crop),measure(a,b,control)[0]];
        for(let j=0;j<sums.length;j++)sums[j]+=values[j]/(end-start);
        peak=Math.max(peak,measure(first,b,crop)[0]);
    }
    console.log(start,end,sums.map(v=>v.toFixed(4)),peak.toFixed(4));
    stats.push([...sums,peak]);
}

const [player,near,submerged,emerging,exposed]=stats;
assert(player[1]>.03 && near[1]>.11 && emerging[1]>.025);
assert(near[3]>.5 && stats.every(s=>s[2]<.45));
for(const control of [submerged,exposed]){
    assert(control[0]<.22 && control[1]<.003);
}

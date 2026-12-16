// Greyscale luminance profiles on the paired, fixed 1280 x 800 cameras.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {homedir} from 'node:os';
import {join} from 'node:path';
const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const frame=(side,i)=>sharp('Saved/Chulan/'+side+'/Chulan_'+String(i).padStart(4,'0')+'.png')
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
// Player, roof, still submerged, exposed in motion, and just before unlock.
const views=[
    [0,90,[390,138,883,274],[35,20,289,103]],
    [90,180,[240,130,891,548],[1070,530,1240,708]],
    [180,198,[259,105,968,370],[42,30,151,80]],
    [208,221,[259,110,957,329],[1060,57,1220,129]],
    [244,261,[281,104,930,677],[1052,49,1251,153]]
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

const [player,cap,under,emerging,openBed]=stats;
assert(player[1]>.12 && cap[1]>.2);
assert(under[1]<.002 && under[0]<.15);
assert(emerging[1]>.22 && openBed[1]>.16);
assert(stats.every(s=>s[2]<.4));

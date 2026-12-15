// Greyscale luminance profiles on the paired, fixed 1280 x 800 cameras.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {homedir} from 'node:os';
import {join} from 'node:path';
const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const frame=(side,i)=>sharp('Saved/Yindeng/'+side+'/Yindeng_'+String(i).padStart(4,'0')+'.png')
    .greyscale().raw().toBuffer();
const pair=i=>Promise.all(['before','after'].map(s=>frame(s,i)));

// Count bright pixels and check that exposure changes stay local to the passage.
function sample(a,b,[x,y,w,h]) {
    let old=0,now=0,delta=0,prior=0,current=0;
    for(let j=y;j<y+h;j++) for(let i=x;i<x+w;i++) {
        const k=1280*j+i;
        if(a[k]>=225) old++;
        if(b[k]>=225) now++;
        prior+=a[k];
        current+=b[k];
        delta+=Math.abs(a[k]-b[k]);
    }
    return [old,now,Math.round(prior/(w*h)),Math.round(current/(w*h)),delta/(w*h)];
}
const areas=[[405,156,380,292],[85,425,212,142],[0,0,450,620]];
const control=[[950,176,245,235],[450,270,395,156],[758,135,97,63]];
for(let shot=0;shot<3;shot++) for(const tick of [8,23,38,53,68,83]){
    const i=shot*90+tick;
    const [a,b]=await pair(i);
    assert(a.length===1280*800 && b.length===a.length);
    const [old,now,prior,current,difference]=sample(a,b,areas[shot]);
    const reference=sample(a,b,control[shot])[4];
    assert(old>[4000,1100,32000][shot] && now<old*.25,'White spill on the stair '+i);
    assert(current>36 && difference>12,'Dark or unchanged passage '+i);
    assert(reference<2,'Unrelated wall, bridge or shrine changed '+i);
    console.log(i,old,now,prior,current,difference.toFixed(2),reference.toFixed(2));
}

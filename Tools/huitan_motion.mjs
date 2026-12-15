// Greyscale luminance profiles on the paired, fixed 1280 x 800 cameras.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {homedir} from 'node:os';
import {join} from 'node:path';
const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const frame=(side,i)=>sharp('Saved/Huitan/'+side+'/Huitan_'+String(i).padStart(4,'0')+'.png')
    .greyscale().raw().toBuffer();
const pair=i=>Promise.all(['before','after'].map(s=>frame(s,i)));
function mean(p,left,right,slope,y0,height) {
    assert(p.length===1280*800 && left>=0 && right<=1280 && slope>=0 && y0>=0 &&
           Math.round(y0+slope*(right-1))+height<=800,'Sample outside frame');
    let sum=0;
    for(let x=left;x<right;x++){
        const y=Math.round(y0+slope*x);
        for(let j=0;j<height;j++)sum+=p[(y+j)*1280+x];
    }
    return sum/((right-left)*height);
}
function delta([a,b],top=0,bottom=800) {
    let sum=0;
    for(let i=top*1280;i<bottom*1280;i++) sum+=Math.abs(a[i]-b[i]);
    return sum/((bottom-top)*1280);
}

// Follow the former straight wall rather than a horizontal slice through
// the steps. Compare a strip in the shadow with adjacent open water.
for(const i of [62,86,109,155,165]){
    const west=i<150;
    const strip=west?[560,866,.42,174,50]:[451,i===155?793:680,.5,i===155?152:230,55];
    const pool=west?[560,866,.42,285,35]:[451,i===155?793:680,.5,i===155?295:380,35];
    const ab=await pair(i);
    const [oldBank,bank]=ab.map(p=>mean(p,...strip));
    const [oldPool,water]=ab.map(p=>mean(p,...pool));
    console.log(i,'strip, adjacent',...[oldBank,bank,oldPool,water].map(v=>v.toFixed(2)));
    assert(bank-oldBank>10 && bank<95,'Dark stripe or blown water '+i);
    assert(Math.abs(water-bank)<Math.abs(oldPool-oldBank)*.65,'Bank still discontinuous '+i);
    assert(delta(ab,0,100)<.5,'Dry masonry changed '+i);
}
for(const i of [31,38,47]){
    const ab=await pair(i);
    console.log(i,'approach',delta(ab).toFixed(3),'upper',delta(ab,0,110).toFixed(3));
    assert(delta(ab)>.05 && delta(ab)<12 && delta(ab,0,110)<1,'Approach mismatch '+i);
}
const drain=[];
for(const i of [155,165,173,178,192,205,265]){
    const diff=delta(await pair(i));
    console.log(i,'drain',diff.toFixed(4));
    drain.push(diff);
}
assert(drain[0]>6 && drain[1]>drain[2] && drain[2]>1 && drain[3]<1 &&
       drain[4]<.5 && drain[5]<.3 && drain[6]<.12,'Unexpected residual after drain');

// Check the rendered 1280 x 800 HUD and the three world-space inlays.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {homedir} from 'node:os';
import {join} from 'node:path';
const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const frame=(side,i)=>sharp('Saved/Zhijin/'+side+'/Zhijin_'+String(i).padStart(4,'0')+'.png')
    .removeAlpha().raw().toBuffer();
const pair=i=>Promise.all(['before','after'].map(s=>frame(s,i)));

// Arrow ink is gold, or jade when a preparation is complete.
// Compare the centroid of the triangular tip against the expected view direction.
function arrow(data,row,jade) {
    const centre=(72+26*row)*1280/1300;
    const y=Math.round(centre);
    let n=0,sx=0,sy=0;
    for(let v=y-12;v<=y+12;v++) for(let u=921;u<=945;u++){
        const k=(1280*v+u)*3;
        const r=data[k],g=data[k+1],b=data[k+2];
        if(jade ? g>175 && g>r+42 && b>140 : r>189 && g>141 && r>b+50) {
            n++;sx+=u+.5-948*1280/1300;sy+=v+.5-centre;
        }
    }
    return [n,+(sx/n).toFixed(2),+(sy/n).toFixed(2)];
}
let smallest=10;
for (let i=0;i<180;i++){
    const b=await frame('after',i);
    assert.equal(b.length,1280*800*3);
    const t=(i%90)/89;
    const a=i<90?0:Math.PI*(t*t*(3-2*t)-.5);
    const c=Math.cos(a),s=Math.sin(a);
    const directions=[[-s,-c],[-c,s],[c,-s]];
    for (let j=0;j<3;j++){
        const [n,x,y]=arrow(b,j,i>=90&&j===1);
        const [dx,dy]=directions[j];
        const dot=x*dx+y*dy;
        smallest=Math.min(smallest,dot);
        assert(n>55 && n<150 && dot>.9,'Arrow or status mismatch at '+i+' row '+j);
    }
}
console.log('540 direction and colour checks, minimum projection',smallest.toFixed(2));
const seals=[[190,460],[646,81],[1082,425]];
for(const i of [186,216,251]){
    const [a,b]=await pair(i);
    for(const [x,y] of seals){
        let changed=0;
        for(let v=y-60;v<y+60;v++) for(let u=x-60;u<x+60;u++){
            const k=(1280*v+u)*3;
            if(Math.abs(a[k]-b[k])>22)changed++;
        }
        console.log(i,x,y,changed);
        assert(changed>1500,'Missing inlay at '+x+','+y);
    }
}

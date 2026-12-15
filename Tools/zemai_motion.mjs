// Greyscale luminance profiles on the paired, fixed 1280 x 800 cameras.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {homedir} from 'node:os';
import {join} from 'node:path';
const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const frame=(side,i)=>sharp('Saved/Zemai/'+side+'/Zemai_'+String(i).padStart(4,'0')+'.png')
    .greyscale().raw().toBuffer();
const pair=i=>Promise.all(['before','after'].map(s=>frame(s,i)));


// All coordinates refer to the 1280 x 800 study. The last shot has a
// locked camera, so compare consecutive frames over the same bed area.
const difference=(a,b,[x0,y0,x1,y1])=>{
    assert(a.length===1280*800 && b.length===a.length);
    let sum=0;
    for(let y=y0;y<y1;y++)for(let k=y*1280+x0;k<y*1280+x1;k++)
        sum+=Math.abs(a[k]-b[k]);
    return sum/((x1-x0)*(y1-y0));
};
const player=[202,410,434,611],puddle=[329,536,685,775];
const upper=[0,0,1280,300],stone=[630,426,763,532];
const bed=[26,492,437,766];
const stats={player:0,puddle:0,upper:0,stone:0,flooded:0,exposed:0};
let previous,peak=[0,0],peakFrame=[0,0],ripples=0;
for(let i=0;i<270;i++) {
    const images=await pair(i);
    const change=rect=>difference(...images,rect);
    if(i<90) stats.player+=change(player)/90;
    else if(i<180){
        stats.puddle+=change(puddle)/90;
        stats.upper+=change(upper)/90;
        if(i>90) ripples+=difference(images[1],previous[1],puddle)/89;
    }else{
        stats.stone+=change(stone)/90;
        if(i<198) stats.flooded+=change(bed)/18;
        if(i>=250) stats.exposed+=change(bed)/20;
        if(i>198)for(let j=0;j<2;j++){
            const step=difference(images[j],previous[j],bed);
            if(step>peak[j]){peak[j]=step;peakFrame[j]=i;}
        }
    }
    previous=images;
}
console.log(stats,{peak,peakFrame,ripples});
assert(stats.player>5 && stats.puddle>5 && stats.exposed>1,'Missing low-water trails');
assert(stats.flooded<1 && stats.upper<1 && stats.stone<1,'Change outside the exposed bed');
assert(ripples>.02 && ripples<4,'Stalled or unstable puddle');
assert(peak[0]>8 && peak[1]<peak[0]*.8,'Bed still appears in a single step');

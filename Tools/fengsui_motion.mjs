// Greyscale luminance profiles on the paired, fixed 1280 x 800 cameras.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {homedir} from 'node:os';
import {join} from 'node:path';
const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const frame=(side,i)=>sharp('Saved/Fengsui/'+side+'/Fengsui_'+String(i).padStart(4,'0')+'.png')
    .greyscale().raw().toBuffer();
const pair=i=>Promise.all(['before','after'].map(s=>frame(s,i)));

// Each cut holds the camera for three seconds. Compare the centre of the
// wind column and check that the HUD hasn't been obscured by either lift.
function diff(a,b,box){
    const [x,y,w,h]=box;
    let sum=0,count=0;
    for(let j=y;j<y+h;j++)for(let i=x;i<x+w;i++){
        const k=1280*j+i;
        const d=Math.abs(a[k]-b[k]);
        sum+=d;
        if(d>=12)count++;
    }
    return [sum/(w*h),count];
}
for(const base of [0,90,180]){
    const box=base===0?[370,120,455,497]:[245,70,800,654];
    let last;
    for(const t of [8,23,38,53,68,83]){
        const [a,b]=await pair(base+t);
        assert(a.length===1280*800 && b.length===a.length);
        const [mean,changed]=diff(a,b,box);
        const [motion,active]=last?diff(b,last,box):[0,0];
        console.log(base+t,mean.toFixed(2),changed,motion.toFixed(2),active);
        assert(mean>6 && mean<32 && changed>(base?60000:30000),'Missing dial or camera shift '+(base+t));
        if(last) assert(motion>2 && motion<14 && active>(base?24000:10000),'Wind motion '+(base+t));
        if(!base) {
            const [hud]=diff(a,b,[12,10,312,108]);
            assert(hud<1,'HUD changed');
        }
        last=b;
    }
}

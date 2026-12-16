// Matched camera and tide. Compare all colour channels including gold glints.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {homedir} from 'node:os';
import {join} from 'node:path';
const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));

const frame=(side,i)=>sharp(join('Saved/Shoulan',side,'Shoulan_'+String(i).padStart(4,'0')+'.png'))
    .removeAlpha().toColourspace('srgb').raw().toBuffer();
// Local test for the warm pool of light below the nearer stone lantern.
// A dark or frozen glint could disappear in a full-frame mean.
function glint(rgb) {
    let count=0;
    for(let y=492;y<625;y++) for(let x=607;x<773;x++){
        const p=3*(1280*y+x);
        if(rgb[p]>135 && rgb[p]-rgb[p+2]>44) count++;
    }
    return count;
}
const pixels=1280*800;
for (const start of [0,90,180]) {
    const lights=[];
    let avg=0, peak=0, worst=0;
    for(let i=start;i<start+90;i++){
        const [a,b]=await Promise.all(['before','after'].map(s=>frame(s,i)));
        assert(a.length===3*pixels && b.length===a.length);
        if(start===90){
            const old=glint(a), current=glint(b);
            assert(Math.abs(old-current)<Math.max(20,old*.08), 'lamp area changed at '+i);
            lights.push(current);
        }
        let sum=0, changed=0;
        for(let j=0;j<a.length;j+=3) {
            const r=Math.abs(a[j]-b[j]),g=Math.abs(a[j+1]-b[j+1]),bl=Math.abs(a[j+2]-b[j+2]);
            sum+=r+g+bl;
            if(Math.max(r,g,bl)>=10) changed++;
        }
        avg+=sum/(90*a.length);
        peak=Math.max(peak,sum/a.length);
        worst=Math.max(worst,changed/pixels);
    }
    console.log(start,'RGB mean',avg,'peak',peak,'worst ratio >=10',worst);
    if(lights.length){
        console.log('lit pixels',Math.min(...lights),Math.max(...lights));
        assert(Math.min(...lights)>100 && Math.max(...lights)-Math.min(...lights)>100);
    }
    assert(avg<.23 && peak<1 && worst<.012);
}

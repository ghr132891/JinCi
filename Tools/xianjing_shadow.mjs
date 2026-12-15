// UE Metal, 1280x800, fixed 30 fps. Compare shadow edges, global luminance and coverage.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {homedir} from 'node:os';
import {join} from 'node:path';
const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const base='Saved/Xianjing/';
const gray=file=>sharp(base+file+'.png').greyscale().raw().toBuffer();
const views='Play Entry Threshold Ridge Water Hall Carving Skirt Tiles North NorthFoot South SouthFoot Back'.split(' ');
for(const name of views){
  const [a,b]=await Promise.all(['before','after'].map(side=>gray(side+'/'+name)));
  let sum=0,signed=0,large=0,worst=0;
  for(let i=0;i<a.length;i++){
    const d=b[i]-a[i];
    signed+=d;
    sum+=Math.abs(d);
    large+=Math.abs(d)>16;
    worst=Math.max(worst,Math.abs(d));
  }
  // Grey values are in [0,255]. Allow the thin serrated edge of a tile
  // shadow to change, but reject a missing roof or a global exposure shift.
  const changed=large/a.length;
  assert(sum/a.length<1.0 && Math.abs(signed/a.length)<.8 && changed<.015,
         name+' shadow coverage / exposure mismatch');
  if(name==='Play')assert(changed<.002,'Too much change in gameplay view');
  if(name==='Ridge'||name==='Hall')assert(changed>.0001,name+' no measurable shadow substitution');
  console.log(name, (sum/a.length).toFixed(3),(signed/a.length).toFixed(3),(100*large/a.length).toFixed(3),worst);
}

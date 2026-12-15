// Validate motion from the fixed camera, independently of the two moving shots.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {homedir} from 'node:os';
import {join} from 'node:path';
const require=createRequire(import.meta.url);
const runtime=join(homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp=require(require.resolve('sharp',{paths:[process.cwd(),runtime]}));
const read=name=>sharp('Saved/Baixi/'+name+'.png').greyscale().raw().toBuffer();
const mean=(a,b)=>{
  let sum=0;
  for(let i=0;i<a.length;i++)sum+=Math.abs(a[i]-b[i]);
  return sum/a.length;
};
const frame=i=>read('reel/Baixi_'+String(i).padStart(4,'0'));
const still=await frame(0);
const samples=[];
for(let i=5;i<90;i+=5)samples.push(mean(still,await frame(i)));
assert(Math.max(...samples)>2 && Math.max(...samples)<22,'Still or unstable canopy');
assert(Math.min(...samples)>.2,'Repeated wind frame');
console.log('Fixed camera wind range',Math.min(...samples),Math.max(...samples));
for(const name of ['Play','Fork','Needles','Fan','Ridge','Top','Tiles','Floor','Walk']){
  const delta=mean(await read('before/'+name),await read('after/'+name));
  if(name==='Play')assert(delta<3,'Gameplay view obstructed');
  if(['Needles','Fork','Fan','Top'].includes(name))assert(delta>4 && delta<55,'Unexpected canopy: '+name);
  if(name==='Floor')assert(delta>.25 && delta<20,'Ground shadow coverage');
  console.log(name,delta.toFixed(3));
}

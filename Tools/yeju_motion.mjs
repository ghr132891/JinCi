#!/usr/bin/env node
// Measure two independent silhouettes against the paving in the gate close-up.
// Use original frames to avoid compression noise in the gold/green boundary.
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { homedir } from 'node:os';
import { join } from 'node:path';
const require = createRequire(import.meta.url);
const runtime = join(homedir(), '.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp = require(require.resolve('sharp', { paths: [process.cwd(), runtime] }));
const heads = [], buds = [];
for (let frame = 0; frame < 90; ++frame) {
  const path = 'Saved/Yeju/reel/Yeju_' + String(frame).padStart(4, '0') + '.png';
  const {data, info} = await sharp(path).removeAlpha().raw().toBuffer({resolveWithObject: true});
  assert(info.width === 1280 && info.height === 800 && info.channels === 3);
  function centroid(left, top, right, bottom, minimum) {
    let area = 0, sum = 0;
    for (let y = top; y < bottom; ++y) {
      for (let x = left; x < right; ++x) {
        const i = (y * info.width + x) * 3;
        const r = data[i], g = data[i+1], b = data[i+2];
        if (r > 155 && r - g > 6 && g - b > 35 && r - b > 64) {
          ++area;
          sum += x;
        }
      }
    }
    assert(area > minimum, 'Missing flower in frame '+frame);
    return sum / area;
  }
  heads.push(centroid(410,155,860,537,9500));
  buds.push(centroid(102,400,371,711,2500));
}
const span = v => Math.max(...v) - Math.min(...v);
const delta = v => Math.max(...v.slice(1).map((x,i)=>Math.abs(x-v[i])));
const mean = v => v.reduce((a,b)=>a+b)/v.length;
const slope = (v,w) => v.reduce((s,x,i)=>s+(x-mean(v))*(w[i]-mean(w)),0);
const correlation = slope(heads,buds)/Math.sqrt(slope(heads,heads)*slope(buds,buds));
console.log('Yeju wind in pixels', {head:span(heads),bud:span(buds),headStep:delta(heads),budStep:delta(buds),correlation});
assert(span(heads)>5 && span(buds)>3 && span(heads)>span(buds), 'Stem bend or branch weighting missing');
assert(delta(heads)<6 && delta(buds)<6 && correlation>.89, 'Unstable head or side branch');

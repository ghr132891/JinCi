#!/usr/bin/env node
// node Tools/puying_motion.mjs after bash Tools/qingbo_reel.sh --puying
// Fixed Spikes shot, nearest brown head against grey paving. Work on the
// original frames so chroma subsampling cannot hide gaps in the thin stem.
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { homedir } from 'node:os';
import { join as joinPath } from 'node:path';

const require = createRequire(import.meta.url);
const runtime = joinPath(homedir(), '.cache/codex-runtimes/codex-primary-runtime/dependencies/node');
const sharp = require(require.resolve('sharp', { paths: [process.cwd(), runtime] }));
const span = values => Math.max(...values) - Math.min(...values);
const tips = [], collars = [], offsets = [];
for (let frame = 90; frame < 180; ++frame) {
  const path = 'Saved/Puying/reel/Puying_' + String(frame).padStart(4, '0') + '.png';
  const {data, info} = await sharp(path).removeAlpha().raw().toBuffer({resolveWithObject: true});
  assert(info.width === 1280 && info.height === 800 && info.channels === 3);
  const head = [], stem = [];
  for (let y = 300; y <= 550; ++y) {
    const brown = [], straw = [];
    for (let x = 700; x <= 790; ++x) {
      const i = (y * info.width + x) * 3;
      const r = data[i], g = data[i+1], b = data[i+2];
      if (r - g > 39 && g - b > 10) brown.push(x);
      if (r - b > 50 && g - b > 33 && r > 140) straw.push(x);
    }
    if (brown.length >= 8) head.push({y, x: (brown[0] + brown.at(-1)) / 2});
    if (y >= 500 && straw.length >= 3) stem.push({y, x: straw[0]});
  }
  assert(head.length > 150 && head.length < 200, '褐穗轮廓异常 ' + frame);
  const end = head.at(-1);
  const join = stem.find(p => p.y > end.y && Math.abs(p.x - end.x) < 10);
  assert(join && join.y - end.y <= 3, '茎穗间出现空隙 ' + frame);
  const shaft = stem.find(p => p.y === 540);
  assert(shaft && Math.abs(shaft.x - end.x) <= 10, '茎秆偏移 ' + frame);
  offsets.push(shaft.x - end.x);
  tips.push(head[0].y);
  collars.push(end.y);
}
console.log('JC_PUYING_MOTION frames=90 tipY=' + span(tips) + ' collarY=' + span(collars) + ' relativeX=' + span(offsets));
assert(span(tips) >= 2 && span(collars) >= 2, '穗头静止');
assert(span(offsets) <= 5, '穗头相对茎秆晃动过大');

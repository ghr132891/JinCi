"""Check the drain, wet bronze, keyboard approach and return-point activation."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import require
from jilu_check import route, timing
from xiyin_check import frames
from yuyin_check import read_capture


def walk(base, name, timed=False):
    data, log = route(base, name, timed)
    enabled = name not in ('before', 'Base01', 'Base04')
    require('-JinCiLiuhenStudy' in log and ('-JinCiOldLiuhen' in log) != enabled,
            'wrong edition')
    warm = re.findall(r'JC_LIUHEN resident=(\d+) requested=(\d+)', log)
    sync = 'bAllowAsynchronousShaderCompiling=False' in log
    require(len(warm) == int(sync and enabled), 'unexpected material preparation')
    if warm:
        require(int(warm[0][0]) > 0 and log.index('JC_LIUHEN resident=') < log.index('JC_READY '),
                'late or empty material preparation')
    events = re.findall(r'JC_LIUHEN_RUN i=(\d+) bronze=([-.\d]+) rest=(\d) light=([-.\d]+) cue=\[(.*?)\]', log)
    idx, level, rest, light = np.array([r[:4] for r in events], float).T
    cues = [r[4] for r in events]
    require(np.array_equal(idx, data[:, 1]), 'bronze timeline')
    tide = np.array(re.findall(r'JC_JILU_RUN i=\d+ tide=([-.\d]+)', log), float)
    require(np.allclose(level, tide if enabled else -9999., rtol=0, atol=.01), 'bronze waterline')
    require(not rest[:300].any() and not light[:300].any(), 'return outside disc')
    if enabled:
        require(cues[299] == '返回区 0.2 m  ·  按 W' and not any(cues[:270]), 'west approach')
    else:
        require(not any(cues), 'cue in reference')
    if not timed:
        hit, = np.flatnonzero(np.diff(rest) == 1) + 1
        require(log.count('JC_GUILIAN_REST ') == 1 and 610 < hit < 629 and
                np.all(rest[hit:]) and not light[:hit].any() and
                np.all(np.diff(light[hit:]) >= 0) and light[-1] > .5, 'confirmation')
        if enabled:
            require('返回区 2.7 m  ·  按 S' in cues[590:600] and
                    '停步设置返回点' in cues[600:hit] and
                    cues[-1] == '莲心返回点已启用', 'reverse approach')
        print(name, 'return frame', hit, 'inlay', light[-1], cues[299], cues[-1])
    return data, log


def compare(base):
    poses, movie = [], []
    for name in ('before', 'after'):
        data, _ = walk(base, name)
        poses.append(data[:, 1:])
        movie.append(frames(base/name/'Saved/Xiyin', 'Xiyin', 630))
    require(np.allclose(*poses, atol=.1, rtol=0), 'player drift')
    for i in (10, 25, 140, 200, 270, 299, 595, 617, 629):
        shots = [np.asarray(Image.open(seq[i]).convert('RGB'), dtype=np.int16) for seq in movie]
        require(all(s.shape == (800, 1280, 3) for s in shots), 'resolution')
        diff = np.max(np.abs(shots[1]-shots[0]), axis=2)
        change = diff > 6
        body = change[330:730, 220:1060].sum()
        title = change[24:65, 896:1255].sum()
        print(i, 'bridge', body, 'title', title)
        if i == 10:
            # Initial skylight completion can differ by several frames. Check
            # the error distribution, then compare settled paving separately.
            water = diff[330:730, 220:1060]
            print('high-water mean and p99', water.mean(), np.percentile(water, 99))
            require(body < 1000 and water.mean() < 1 and np.percentile(water, 99) <= 6,
                    'high water changed')
        if i in (140, 200, 595):
            require(body < 1000, 'change outside lotus')
        if i in (299, 617, 629):
            require(body > 3000 and title > 200, 'missing bronze or heading')


def profile(base, dwell):
    if not dwell:
        timing(base)
    previous = None
    for name in ('Base01', 'New02', 'New03', 'Base04'):
        data, log = walk(base, name, True)
        require(('-JinCiLiuhenApproach' in log) == dwell and
                ('bAllowAsynchronousShaderCompiling=False' in log) != dwell, 'wrong mode')
        cols, rows = read_capture(log, user_dir=base/name, expected_frames=690 if dwell else 450)
        coords = [cols.index('View/Pos'+axis) for axis in 'XYZ']
        camera = np.array([[float(rows[int(i)][k]) for k in coords] for i in data[:389, 0]])
        require(previous is None or np.allclose(previous, camera, atol=.25, rtol=0), 'camera drift')
        previous = camera
        ms = np.array([float(r[cols.index('FrameTime')] or 0) for r in rows])
        start = int(data[0, 0])
        run = ms[data[:389, 0].astype(int)]
        require(np.isfinite(run).all() and min(run) > 0, 'invalid times')
        shaders = [(int(a), int(b)) for a, b in re.findall(r'JC_CHUGUANG frame=(\d+) sky=\d shaders=(\d)', log)]
        print(name, 'compiling at', [f for f, busy in shaders if busy],
              'material requests', re.findall(r'JC_LIUHEN resident=\d+ requested=(\d+)', log))
        print(name, 'initial / walk ms', round(sum(ms[:start]), 1), round(sum(run), 1),
              'drain p95 and peak', *np.percentile(run[16:121], [95, 100]).round(2),
              '>40 ms frames', np.flatnonzero(run > 40).tolist())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('mode', choices=('keys', 'views', 'timing', 'async'))
    args = parser.parse_args()
    if args.mode == 'keys':
        walk(args.folder, 'keys')
    elif args.mode in ('timing', 'async'):
        profile(args.folder, args.mode == 'async')
    else:
        compare(args.folder)
    print('PASS', args.mode)

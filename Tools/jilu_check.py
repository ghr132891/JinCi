"""Natural pond drainage and dry west stair crossing with keyboard controls."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import require
from xiyin_check import frames, track
from yuyin_check import read_capture


def route(base, name, timed=False):
    data, log, rows, active = track(base, name, timed, side=True)
    if '-JinCiLiuhenStudy' in log:
        active = True  # Both versions keep Jilu paving on the return-point route.
    require('-JinCiJiluStudy' in log and ('-JinCiOldJilu' in log) != active and
            'JC_YURUN surfaces=3 material=M_YurunStone' in log and
            'JC_HUITAN material=M_HuitanSteps_Jierong' in log and
            'JC_WANGSHUI beams=6 boards=80 wood=6012 metal=15312 sections=2 invalid=0 collision=0' in log,
            'wrong scene')
    require(log.count('JC_JILU mesh=') == int(active) and
            ('JC_JILU mesh=SM_YuZhaoDeck material=M_JiluStone bound=1 collision=0' in log) == active,
            'deck binding')
    events = re.findall(r'JC_JILU_RUN i=(\d+) tide=([-.\d]+) stone=([-.\d]+) dry=(\d)', log)
    require(len(events) == len(rows) and log.count('JC_DRAINED') == 1, 'missing water data')
    idx, level, stone, dry = np.array(events, float).T
    _, i, x, y, z, yaw, floor, wet, gust = data.T
    t = np.clip((i-15)/105., 0, 1)
    require(np.array_equal(i, idx) and np.allclose(level, stone, atol=.01, rtol=0) and
            np.allclose(level, 125.-955.*t*t*(3.-2.*t), atol=.02, rtol=0) and
            np.all(dry[:120] == 0) and np.all(dry[121:] == 1), 'waterline mismatch')
    require(not gust.any() and np.all(abs(y[:300]) < .1) and np.all(abs(yaw[:300]) < .1) and
            abs(x[130]+3370) < .2 and x[290] > -600 and floor[290], 'missed causeway')
    if active:
        require('按 W 走向桥心' in rows[130][-2] and '按 W 走向桥心' in rows[190][-2],
                'missing forward hint')
    if not timed:
        require(np.all(abs(abs(yaw[390:])-180) < .1) and abs(y[390]-330) < .2 and
                abs(y[444]-76.55) < .15 and x[595] > -650 and floor[595], 'reverse approach')
        if active:
            require('按 D 横移' in rows[390][-2] and '按 S 走向桥心' in rows[444][-2],
                    'missing reverse hint')
    print(name, 'dry from', int(idx[dry > 0][0]), 'final X', x[299], 'tide error',
          round(float(np.max(abs(level-stone))), 4))
    return data, log

def timing(base):
    poses = None
    print('GPU median / P95 ms for drain, approach, stair, paving, raking angle')
    for name in ('Base01', 'New02', 'New03', 'Base04'):
        data, log = route(base, name, timed=True)
        require('Tracing Screenshot' not in log and '-csvGpuStats' in log, 'capture flags')
        cols, rows = read_capture(log, user_dir=base/name, expected_frames=450)
        keys = ('GPUTime', 'View/PosX', 'View/PosY', 'View/PosZ')
        table = np.array([[float(r[cols.index(k)]) for k in keys] for r in rows])
        samples = table[data[:389, 0].astype(int)]
        if poses is None:
            poses = samples[:, 1:]
        require(np.allclose(poses, samples[:, 1:], atol=.25, rtol=0), 'camera mismatch')
        values = []
        for start, end in ((16, 121), (121, 145), (145, 177), (180, 270), (309, 380)):
            gpu = samples[start:end, 0]
            require(np.isfinite(gpu).all() and np.min(gpu) > 0, 'invalid GPU time')
            values.extend((np.median(gpu), np.sort(gpu)[int(np.ceil(.95*len(gpu)))-1]))
        print(name, *(round(float(v), 2) for v in values))
        # GPUTime alone can conceal wait spikes near the low-water transition.
        elapsed = np.array([float(r[cols.index("FrameTime")]) for r in rows])
        frames_ms = elapsed[data[:389, 0].astype(int)]
        require(np.isfinite(frames_ms).all() and min(frames_ms) > 0, 'invalid frame duration')
        print(name, 'frames over 90 ms', np.flatnonzero(frames_ms > 90).tolist(),
              'longest ms', round(float(max(frames_ms)), 2))


def compare(base):
    paths, seq = [], []
    for name in ('before', 'after'):
        data, _ = route(base, name)
        paths.append(data[:, 1:])
        seq.append(frames(base/name/'Saved/Xiyin', 'Xiyin', 630))
    require(np.allclose(*paths, rtol=0, atol=.1), 'player drift')
    for i in (10, 35, 45, 90, 140, 175, 205, 256, 315, 345, 375, 394, 512):
        shots = []
        for files in seq:
            with Image.open(files[i]) as im:
                require(im.size == (1280, 800), 'resolution')
                shots.append(np.asarray(im.convert('RGB'), dtype=np.int16)[124:710])
        change = np.max(abs(shots[0]-shots[1]), axis=2)
        count = np.count_nonzero(change > 8)
        delta = (shots[1]-shots[0]).mean(axis=2)
        print(i, 'pixels', count, 'dark/light', np.sum(delta < -8), np.sum(delta > 8))
        if i == 10:
            require(count < 1000, 'high water changed')
        if i in (205, 345):
            require(count > 5000, 'no retained film')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('mode', choices=('keys', 'views', 'timing'))
    args = parser.parse_args()
    if args.mode == 'keys':
        route(args.folder, 'keys')
    elif args.mode == 'timing':
        timing(args.folder)
    else:
        compare(args.folder)
    print('PASS', args.mode)

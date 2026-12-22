"""West descent, camera-relative input, south gallery fittings and GPU cost."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image

from check_playtest import require
from xiyin_check import frames, track
from yuyin_check import read_capture


def route(base, name, mode):
    timed = mode == 'timing'
    back = mode == 'back'
    data, log, rows, active = track(base, name, timed, side=True)
    require('-JinCiWangshuiStudy' in log and ('-JinCiOldWangshui' in log) != active and
            ('-JinCiWangshuiBack' in log) == back and ('-JinCiWangshuiBeam' in log) == (mode == 'beam')
            and 'JC_RANGZHU slots=5 pieces=7' in log and 'JC_HUITAN material=M_HuitanSteps_Jierong ' in log
            and 'JC_GUOSUN material=M_Fengsui leaves=81 tris=26016 collision=0' in log, 'wrong scene')
    require(log.count('JC_WANGSHUI ') == int(active) and
            ('JC_WANGSHUI beams=6 boards=80 wood=6012 metal=15312 sections=2 invalid=0 collision=0' in log) == active,
            'landing batch or collision')
    _, i, x, y, z, yaw, floor, wet, gust = data.T
    require(np.all(abs(abs(yaw[:149])-(180 if back else 0)) < .1) and
            np.all(floor[:149]) and np.all(abs(y[:92]) < .1) and
            abs(x[85]+3356.55) < .1 and abs(y[147]+853.45) < .1 and
            x[81] < -3400 <= x[82] and abs(z[82]-242.15) < .1, 'descent')
    if active:
        down, bank = ('S', 'D') if back else ('W', 'A')
        require(all(r[-2] == f'循青带  ·  按 {down} 下阶' for r in rows[:82]) and
                all(r[-2].endswith('沿岸按 '+bank) for r in rows[82:123]), 'early turn or missing key')
    else:
        require('向左乘风' in rows[58][-2] and '从左侧' in rows[59][-2] and
                '沿岸按 W+A' in rows[60][-2], 'unexpected baseline')
    side = '后方' if back else '前方'
    require(side+'深水 3.5 m' in rows[85][-1] and '乘风上廊' in rows[147][-1] and
            np.array_equal(i[:300][gust[:300] > 0], np.arange(149, 217)) and
            np.all(floor[217:300]) and np.all(z[217:300] > 980) and
            np.all(abs(y[217:300]+3500) < 20) and '铜羽处按空格' in rows[275][-2], 'warning or flight')
    if not timed:
        require('后方深水 1.4 m' in rows[420][-1] and '退上西阶' in rows[420][-2] and
                x[500] < -3400 and floor[500], 'reverse shallow approach')
    return data, log


def timing(base):
    poses = None
    print('GPU median / P95 ms for approach, flight, roof, shallows, drainage')
    for name in ('Base01', 'New02', 'New03', 'Base04'):
        data, log = route(base, name, 'timing')
        require('Tracing Screenshot' not in log and '-csvGpuStats' in log, 'capture flags')
        cols, rows = read_capture(log, user_dir=base/name, expected_frames=450)
        keys = ('GPUTime', 'View/PosX', 'View/PosY', 'View/PosZ')
        table = np.array([[float(r[cols.index(k)]) for k in keys] for r in rows])
        samples = table[data[:389, 0].astype(int)]
        if poses is None:
            poses = samples[:, 1:]
        require(np.allclose(poses, samples[:, 1:], atol=.25, rtol=0), 'camera mismatch')
        values = []
        for start, end in ((68, 131), (154, 190), (216, 276), (302, 330), (352, 380)):
            gpu = samples[start:end, 0]
            require(np.isfinite(gpu).all() and np.min(gpu) > 0, 'invalid GPU time')
            values.extend((np.median(gpu), np.sort(gpu)[int(np.ceil(.95*len(gpu)))-1]))
        print(name, *(round(float(v), 2) for v in values))


def compare(base, mode):
    seq, paths = [], []
    for name in ('before', 'after'):
        data, _ = route(base, name, mode)
        paths.append(data[:, 1:])
        seq.append(frames(base/name/'Saved/Xiyin', 'Xiyin', 630))
    require(np.allclose(*paths, rtol=0, atol=.1), 'different player paths')
    for i in (59, 85, 156, 165, 174, 185, 205, 245, 315, 345, 375, 420):
        images = []
        for files in seq:
            with Image.open(files[i]) as im:
                require(im.size == (1280, 800), 'capture size')
                images.append(np.asarray(im.convert('RGB'), dtype=np.int16))
        diff = np.max(abs(images[0]-images[1]), axis=2) > 8
        pixels = np.count_nonzero(diff[125:710])
        print(i, 'changed pixels outside HUD', pixels)
        if i == 59:
            require(np.count_nonzero(diff[:125, 890:]) > 100, 'missing descent hint')
        if i == 165 or (mode == 'beam' and i == 345):
            require(pixels > 5000, 'invisible trim')
        if i == 185:
            require(pixels > 18000, 'missing boards')
        if mode == 'views' and i in (315, 345, 375):
            require(pixels < 1000, 'unexpected change at the waterline')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('mode', choices=('keys', 'back', 'views', 'beam', 'timing'))
    args = parser.parse_args()
    if args.mode in ('keys', 'back'):
        route(args.folder, 'keys', args.mode)
    elif args.mode == 'timing':
        timing(args.folder)
    else:
        compare(args.folder, args.mode)
    print('PASS', args.mode)

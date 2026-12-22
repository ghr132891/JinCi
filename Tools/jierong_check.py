"""Compare the submerged stair entrance, drainage and camera-relative safety prompts."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import require
from xiyin_check import frames, track
from yuyin_check import read_capture


def route(base, name, timed=False, east=False):
    data, log, rows, active = track(base, name, timed, side=True)
    material = "Jierong" if active else "Zhaojie"
    require('-JinCiJierongStudy' in log and ('-JinCiJierongEast' in log) == east and
            ('-JinCiOldJierong' in log) != active and 'JC_TINGZHAO pair=1' in log and
            'JC_CHENGJIE steps=8' in log and
            f'JC_HUITAN material=M_HuitanSteps_{material} pool=M_YingboPool wake=M_YingboWake' in log and
            f'JC_YUANJIE far=0 material=MID_M_HuitanSteps_{material}_' in log, 'route or stair material')
    for side in ('-', ''):
        require(f'JC_TABO_STAIR x={side}3125.0 half=125.0 width=840.0 collision=0' in log, 'stair surface')
    _, i, x, y, z, yaw, floor, wet, gust = data.T
    require(abs(x[85]+3356.55)<.2 and abs(y[85])<.1 and floor[85] and
            '前方深水 3.5 m' in rows[85][-1] and '乘风上廊' in rows[147][-1] and
            np.array_equal(i[:300][gust[:300]>0], np.arange(149,217)) and
            floor[275] and z[275]>980. and y[275]<-3450., 'descent or wind')
    if timed:
        return data, log
    expected = ('右侧' if east else '后方') if active else '前方'
    require(abs(x[390]-(3440 if east else -3440))<.1 and
            np.all(np.abs(y[390:451])<.1) and np.all(np.abs(y[451:])<.25) and
            np.all(np.abs(np.abs(yaw[390:])-(90 if east else 180))<.1), 'wrong orientation')
    seen = []
    for j in range(390,438):
        msg = rows[j][-1]
        if not msg:
            continue
        match = re.fullmatch(r'(\S+)深水 (\d\.\d) m  ·  限 3 秒(  ·  Ctrl 缓行)?',msg)
        require(match and match[1]==expected, f'{j}: {msg}')
        cm = abs(x[j])-3000.
        require(-.01<=cm-float(match[2])*100<10.01,'wrong gap')
        seen.append(j)
    require(400 in seen and 420 in seen and 435 in seen and
            np.allclose(abs(x[420:436]),abs(x[420]),atol=.1) and
            3100<abs(x[420])<3200 and floor[420] and
            '浅水折返' in rows[439][-1] and any('已回到岸上' in r[-1] for r in rows[440:451]) and
            abs(x[490])>3400 and floor[490] and not rows[490][-1], 'shallow stop and dry return')
    print(name, rows[420][-1], 'stop', x[420], 'dry', x[490])
    return data, log


def band(image):
    # Five strips to the right of the player. Compare a five-row trough
    # with both shoulders so the overall gradient does not count as a seam.
    luma = np.asarray(image.convert('L'), dtype=float)
    strips = luma[480:533,610:800].reshape(53,5,38).mean(axis=2)
    lo = int(np.argmin(np.median(strips,axis=1)[16:28]))+16
    left = strips[lo-14:lo-8].mean(axis=0)
    right = strips[lo+9:lo+15].mean(axis=0)
    low = strips[lo-2:lo+3].mean(axis=0)
    return np.median(.5*(left+right)-low)


def timing(base):
    poses = None
    print('GPU median / P95 ms: descent, wind, near, drainage')
    for name in ('Base01','New02','New03','Base04'):
        data, log = route(base, name, timed=True)
        require('Tracing Screenshot' not in log, 'screenshots during timing')
        cols, rows = read_capture(log, user_dir=base/name, expected_frames=450)
        table = np.array([[float(row[cols.index(k)]) for k in
                          ('GPUTime','View/PosX','View/PosY','View/PosZ')] for row in rows])
        samples = table[data[:389,0].astype(int)]
        if poses is None:
            poses = samples[:,1:]
        require(np.allclose(poses,samples[:,1:],atol=.25,rtol=0), 'camera drift')
        stats = []
        for lo, hi in ((68,131),(160,226),(302,330),(330,366)):
            gpu = samples[lo:hi,0]
            require(np.isfinite(gpu).all() and np.min(gpu)>0, 'invalid GPU times')
            stats.extend((np.median(gpu), np.sort(gpu)[int(np.ceil(.95*len(gpu)))-1]))
        print(name, *(round(float(m),2) for m in stats))


def compare(base, mode):
    tracks, seqs = [], []
    for name in ('before','after'):
        data, _ = route(base, name, east=mode in ('east','sideways'))
        tracks.append(data[:,1:])
        if mode in ('views','sideways'):
            seqs.append(frames(base/name/'Saved/Xiyin', 'Xiyin',630))
    require(np.allclose(*tracks, rtol=0,atol=.1),'different routes')
    if not seqs:
        return
    losses = []
    for files in seqs:
        values = []
        for i in range(85,96):
            with Image.open(files[i]) as im:
                require(im.size==(1280,800),'different frame size')
                values.append(band(im))
        losses.append(float(np.median(values)))
        print('band min / median / max', *(round(v,2) for v in (min(values),losses[-1],max(values))))
    require(losses[0]>10 and abs(losses[1])<.4*losses[0], 'inlet stripe')
    for i in (85,106,225,307,327,346,371,385,421,443,510):
        images = []
        for files in seqs:
            with Image.open(files[i]) as im:
                require(im.size==(1280,800) and np.asarray(im.convert('L')).std()>8, 'invalid frame')
                images.append(np.asarray(im.convert('RGB'),dtype=np.int16)[160:680])
        count = int((np.max(abs(images[0]-images[1]),axis=2)>8).sum())
        print(i, 'changed pixels', count)
        if i in (85,307):
            require(count>1000,'missing visible water transition')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=['keys','west','east','views','sideways','timing'])
    args=parser.parse_args()
    if args.mode=='timing':
        timing(args.base)
    elif args.mode=='keys':
        route(args.base,'keys')
    else:
        compare(args.base,args.mode)

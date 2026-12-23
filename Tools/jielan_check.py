"""Compare the bridge stairs in play, during drainage and on both return paths."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image

from check_playtest import require
from jierong_check import band
from qibo_check import timing
from xiyin_check import track

FRAMES = (48, 70, 80, 85, 87, 89, 91, 93, 95, 107, 130, 147, 217, 301, 307, 319, 327, 333, 340, 352, 371, 385, 394, 405, 414, 420, 433, 439, 445, 452, 465, 490)


def route(base, name, timed=False):
    data, log, rows, active = track(base, name, timed, side=True)
    material = 'Jielan' if active else 'Jierong'
    east, slant = name.startswith('east'), name.endswith('Slant')
    require('-JinCiJielanStudy' in log and ('-JinCiOldJielan' in log) != active and
            ('-JinCiJierongEast' in log) == east and ('-JinCiJielanSlant' in log) == slant and
            'JC_PUZHAO pair=1' in log and 'JC_CHENGJIE steps=8' in log and
            f'JC_HUITAN material=M_HuitanSteps_{material} pool=M_YingboPool wake=M_YingboWake' in log and
            f'JC_YUANJIE far=0 material=MID_M_HuitanSteps_{material}_' in log, 'wrong stair edition')
    for x0 in (-3125, 3125):
        require(f'JC_TABO_STAIR x={x0}.0 half=125.0 width=840.0 collision=0' in log, 'missing stair')
    _, i, x, y, z, yaw, floor, _, gust = data.T
    require(abs(x[85]+3356.55)<.2 and abs(y[85])<.1 and floor[85] and
            '前方深水 3.5 m' in rows[85][-1] and '乘风上廊' in rows[147][-1] and
            np.array_equal(i[:300][gust[:300]>0], np.arange(149,217)) and
            floor[275] and z[275]>980. and y[275]<-3450., 'descent or wind')
    if timed:
        return data, log
    side, key, deep = ('东','A','右侧') if east else ('西','W','后方')
    require(abs(x[390]-(3440 if east else -3440))<.1 and
            abs(abs(yaw[420])-(90 if east else 180))<.1 and
            np.max(abs(y[390:490]))<2. and np.allclose(abs(x[420:436]),3146.55,atol=.2)
            and floor[420], 'wrong approach or stop')
    for j in (420, 433):
        if j == 433 and slant:
            key, deep = ('S+A','右前方') if east else ('W+D','左后方')
            require(abs(yaw[j]-135)<.1,'camera did not turn')
        goal, warning = rows[j][-2:]
        require(warning == f'{deep}深水 1.4 m  ·  限 3 秒' and
                (goal == f'沿{side}阶上岸  ·  按 {key}') == active, f'{name} {j} {goal} {warning}')
        print(name, j, goal, warning)
    require('浅水折返' in rows[439][-1] and any('已回到岸上' in r[-1] for r in rows[440:451]) and
            abs(x[490])>3400 and floor[490] and not rows[490][-1] and
            not any('阶上岸  ·  按' in r[-2] for r in rows[452:]), 'return or lingering prompt')
    return data, log


def risers(base):
    # At a vertical riser the reconstructed hit can straddle the tread wrap.
    # Check two strips of water away from the player, controls and warning.
    for i in (420,433,439):
        with Image.open(base/'after/Saved/Xiyin'/f'Xiyin_{i:04d}.png') as im:
            require(im.size==(1280,800),'unexpected riser view')
            luma = np.asarray(im.convert('L'),dtype=np.int16)
        strips = np.column_stack((luma[650:729,80:410],luma[650:729,742:1070]))
        jumps = int(np.count_nonzero(abs(np.diff(strips,axis=0))>16))
        print(i,'riser jumps',jumps)
        require(jumps<1600,'broken horizontal bands across the submerged steps')


def compare(base, views):
    old, new = (route(base, n)[0] for n in ('before','after'))
    require(np.allclose(old[:,1:],new[:,1:],rtol=0,atol=.1),'different paths')
    if not views:
        for n in ('east','westSlant','eastSlant'):
            route(base,n)
        return
    risers(base)
    strips = []
    for i in FRAMES:
        pair, seam = [], []
        for n in ('before','after'):
            with Image.open(base/n/'Saved/Xiyin'/f'Xiyin_{i:04d}.png') as im:
                require(im.size==(1280,800) and np.asarray(im.convert('L')).std()>8,'invalid frame')
                pair.append(np.asarray(im.convert('RGB'),dtype=np.int16))
                seam.append(band(im))
        if 85<=i<=95:
            strips.append(seam)
        delta = np.abs(pair[1]-pair[0]).max(axis=2)
        changed = (delta[160:680]>5).sum()
        local = (delta[410:582,610:800]>5).sum()
        print(i,'scene',changed,'stairs',local)
        if i in (85,89,93):
            require(local>100,'missing player view change')
        if i in (307,319,327):
            require(changed>1000,'missing submerged detail')
        if i in (371,385):
            require(changed<100,'dry step changed')
    before, after = np.median(strips,axis=0)
    print('mouth contrast',round(before,2),round(after,2))
    require(abs(after)<max(5.,abs(before)+2.),'dark line at mouth')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('mode',choices=('views','keys','timing'))
    args = parser.parse_args()
    if args.mode == 'timing':
        timing(args.base,route)
    else:
        compare(args.base,args.mode=='views')
    print('PASS',args.mode)

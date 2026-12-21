"""Compare live south-court keyboard runs at 1280 x 800, 30 Hz."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image


def inspect(root,side):
    log=(root/(side+'.log')).read_text(errors='replace')
    water='M_LiangquanWater'+('' if side=='before' else '_Guanquan')
    assert re.findall(r'JC_LIANGQUAN cups=SM_Liangquan water=(\w+)',log)==[water]
    assert re.findall(r'JC_LIANGQUAN_START large=(\d)',log)==['5','2']
    assert re.findall(r'JC_LIANGQUAN_STOP large=(\d) small=(\d)',log)==[('2','3'),('0','2')]
    assert 'JC_LIANGQUAN_PROOF old=0 clue=1' in log and 'LogExit: Exiting.' in log
    assert not re.search('JC_FAIL|: Error:|Fatal error:|Failed to compile Material|Ensure condition failed',log)
    if side!='tap':
        view=re.findall(r'JC_GUANQUAN frame=(\d+) amount=([\d.]+) yaw=([\d.-]+)',log)
        assert [(int(f),float(a)) for f,a,_ in view]==[(114,1),(174,1),(187,0),(240,1),(302,0)],view
        assert all(abs(float(yaw)+90)<.1 for _,_,yaw in view)
        offset=re.search(r'JC_GUANQUAN_MOVE amount=0.000 held=1 x=([\d.-]+)',log)
        assert offset and float(offset[1])>-16090
    else:
        for cue in ('frame=114 goal=观察两杯的水位变化 prompt=引泉中','frame=178 goal=小杯已满',
                    'frame=314 goal=大杯已空'):
            assert cue in log,cue
    folder=root/side/'Saved'/('YardGuide' if side=='tap' else 'Guanquan')
    assert sorted(p.name for p in folder.glob('Flow_*.png'))==[f'Flow_{i:04d}.png' for i in range(270)]
    return folder


def pixels(folder,i):
    with Image.open(folder/f'Flow_{i:04d}.png') as im:
        assert im.size==(1280,800)
        return np.array(im.convert('RGB'),dtype=np.int16)


def compare(root):
    new,old,tap=[inspect(root,side) for side in ('after','before','tap')]
    # Same controller movement and held E. Look for a local water change
    # without shifting the table edge, the stone paving or the HUD.
    areas=[]
    for i in (*range(32,122,3),*range(163,190,3)):
        diff=np.abs(pixels(new,i)-pixels(old,i)).max(axis=2)
        areas.append([np.count_nonzero(region>8) for region in
                      (diff[175:462,175:551],diff[302:530,737:1025],diff[:110],diff[550:600])])
    a=np.asarray(areas)
    print('Median changed pixels, high / low cup, upper HUD, stone:',np.median(a,axis=0))
    assert np.median(a[:,0])>6000 and np.median(a[:,1])>1000
    assert np.median(a[:,2])<100 and np.median(a[:,3])<100
    # Hold and tap are different actions. Check actual return after release
    # in the first run before the second pass tests movement cancellation.
    delta=[]
    for i in (1,64,143,185):
        box=np.s_[190:565,220:1030]
        delta.append(np.abs(pixels(new,i)[box]-pixels(tap,i)[box]).mean())
    print('Hold vs tap RGB difference, start / watch / release / watch:',np.round(delta,3))
    assert max(delta[0],delta[2])<3 and min(delta[1],delta[3])>18
    print('PASS tap, hold, release, walk-away, two pour outcomes, clue and B2 isolation')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    compare(parser.parse_args().folder)

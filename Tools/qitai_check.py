"""Check the offering hall facing and both corner approaches."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import require
from xiyin_check import frames, track
from yuyin_check import read_capture


def replay(base, name, timed=False, ferns=False):
    data, log, rows, active = track(base, name, timed, side=True)
    reverse = name == 'reverse'
    require(('-JinCiJiejueStudy' in log) == ferns and ('JC_JIEJUE ' in log) == (ferns and active),
            'wrong fern study')
    if ferns:
        require(('-JinCiOldJiejue' in log) != active, 'wrong fern switch')
    stone = ferns or active
    _, i, x, y, z, yaw, floor, _, gust = data.T
    require('-JinCiQitaiStudy' in log and ('-JinCiOldQitai' in log) != stone and
            ('-JinCiQitaiReverse' in log) == reverse and
            ('JC_QITAI runs=5 courses=5 blocks=199' in log) == stone and
            'JC_FENAN mesh=SM_Puxian4 wet=1 cast=1 collision=0' in log and
            'JC_QIBO pair=1' in log and 'JC_POND tide=-830' not in log, 'wrong terrace or bank')
    require(log.count('JC_FENGSUI_USE upper=0 seconds=2.25 signs=2') == (1 if timed else 2) and
            np.all(floor[:149]) and np.all(floor[217:389]) and
            np.array_equal(i[gust > 0], np.r_[149:217] if timed else np.r_[149:217, 560:628]) and
            '乘风上廊' in rows[145][-1] and z[225] > 980 and y[225] < -3450, 'lift or landing')
    rings = re.findall(r'JC_TINGZHAO_RING player=([-.\d]+),([-.\d]+) centre=([-.\d]+),([-.\d]+)', log)
    require(len(rings) == log.count('JC_TINGZHAO_RING ') == 1 and
            np.allclose(np.array(rings[0], float), [-3138.08, -1850., -2888., -1850.], atol=.1, rtol=0) and
            re.findall(r'JC_YINPU_POOL rings=(\d+)', log) == ['1', '0'] and
            all('左侧深水' in r[-1] and '按 D' in r[-2] for r in rows[44:65]) and
            all(r[-2].endswith('按 W') and '深水' not in r[-1] for r in rows[86:120]), 'bank warning')
    if not timed:
        sign, key = (-1, 'A') if reverse else (1, 'D')
        require(np.all(floor[390:560]) and abs(y[390]-sign*1200) < .1 and
                abs(yaw[390]+sign*90) < .1 and abs(x[415]+3970) < .1 and
                abs(y[415]-sign*910.17) < .2 and abs(x[462]+3376.55) < .2 and
                abs(y[462]-y[415]) < .2, 'side approach, wall stop or corner clearance')
        corner_end = 435 if ferns and not reverse else 441
        if ferns and not reverse:
            for turn, angle, side in ((452, -105., '右'), (457, -75., '左')):
                expected = f'向{side}转 15°' if active else '对准西阶'
                require(abs(yaw[turn]-angle) < .1 and expected in rows[turn][-2] and
                        abs(yaw[turn+3]+90.) < .1 and '按 W' in rows[turn+3][-2],
                        'camera correction or forward key missing')
        require(all(('绕过台基' in r[-2]) == stone and
                    (not stone or f'按 {key} 横移' in r[-2]) for r in rows[390:corner_end]) and
                all('绕过台基' not in r[-2] for r in rows[corner_end:]) and
                ('乘风上廊' in rows[462][-1] if reverse else '按 W' in rows[462][-2]) and
                '乘风上廊' in rows[558][-1] and floor[-1] and y[-1] < -3450 and z[-1] > 980,
                'corner cue, wind prompt or return landing')
        print(name, rows[415][-2], rows[462][-2:], 'land', data[-1, 2:5])
    return data, log


def compare(base, images, ferns):
    names = ('before', 'after')
    poses = [replay(base, n, ferns=ferns)[0][:, 1:] for n in names]
    require(np.allclose(*poses, atol=.1, rtol=0), 'movement changed')
    if not images:
        replay(base, 'reverse', ferns=ferns)
        return
    shots = [frames(base/n/'Saved/Xiyin', 'Xiyin', 630) for n in names]
    indices = (50, 100, 200, 301, 345, 385, 415, 452, 457, 462, 475, 557) if ferns else (50, 100, 301, 345, 385, 415, 435)
    for index in indices:
        a, b = [np.asarray(Image.open(seq[index]).convert('RGB'), dtype=np.int16) for seq in shots]
        require(a.shape == b.shape == (800, 1280, 3), 'resolution')
        changed = abs(b-a).max(axis=2) > 8
        count = changed[210:670, 100:1200].sum()
        print(index, 'total / stone region', changed.sum(), count)
        if ferns:
            if index in (200, 415, 557):
                require(changed.sum() < 500, 'unrelated change on the landing, wall or vent')
            elif index < 200:
                require(changed[240:430, 540:900].sum() > 150, 'missing southern ferns')
            elif index < 390:
                require(count > 15000, 'missing fern close-up')
            else:
                require(changed[245:620, :450].sum() > 1200, 'missing northern ferns')
        else:
            require(count > (90000 if index >= 300 else 17000), 'no visible stone change')


def timing(base, ferns):
    reference = None
    for name in ('Base01', 'New02', 'New03', 'Base04'):
        data, log = replay(base, name, True, ferns)
        require('Tracing Screenshot' not in log and '-csvGpuStats' in log, 'not a timing run')
        cols, rows = read_capture(log, user_dir=base/name, expected_frames=450)
        keys = ('FrameTime', 'GPUTime', 'View/PosX', 'View/PosY', 'View/PosZ')
        values = np.array([[float(rows[int(n)][cols.index(k)]) for k in keys] for n in data[:389, 0]])
        pose = np.hstack((data[:389, 1:], values[:, 2:]))
        require(np.isfinite(values).all() and values[:, :2].min() > 0 and
                (reference is None or np.allclose(reference, pose, atol=.25, rtol=0)), 'timing or pose')
        reference = pose
        for part, a, b in (('walk', 12, 149), ('lift', 149, 217), ('corner', 300, 330), ('side', 330, 385)):
            print(name, part, 'frame and GPU median/p95',
                  np.percentile(values[a:b, :2], [50, 95], axis=0).T.round(2).tolist())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('mode', choices=('keys', 'views', 'timing'))
    parser.add_argument('--jiejue', action='store_true', help='check fern joints and both mouse corrections')
    args = parser.parse_args()
    if args.mode == 'timing':
        timing(args.base, args.jiejue)
    else:
        compare(args.base, args.mode == 'views', args.jiejue)
    print('PASS', args.mode)

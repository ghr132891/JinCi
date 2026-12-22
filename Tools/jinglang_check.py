"""Follow both pools from the hall to the theatre. Take the rubbing twice."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import inspect_chixi, inspect_guihuan, inspect_jinglang, inspect_quanan, inspect_xianbian, require
from xiyin_check import frames
from yuyin_check import read_capture


def read_walk(text):
    return re.findall(r'\[\s*(\d+)\]LogTemp: Display: JC_JINGLANG_RUN i=(\d+) x=([-.\d]+) y=([-.\d]+) '
                      r'z=([-.\d]+) yaw=([-.\d]+) pitch=([-.\d]+) near=(-?\d+) rub=(\d) '
                      r'pages=(\d+) clues=(\d+) goal=\[(.*?)\] tip=\[(.*?)\]', text)


def replay(base, name):
    text = (base/(name+'.log')).read_text(errors='replace')
    active = name not in ('before', 'Base01', 'Base04')
    require('-JinCiJinglangStudy' in text and 'LogExit: Exiting.' in text and
            'JC_JINGLANG_END frames=800 pages=2' in text and
            not re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|'
                          r'JC_SAVE |JC_LOAD |JC_LIUZHAN_STEP |JC_LIANGQUAN_START ', text), 'route or save')
    inspect_jinglang(name, text, active)
    inspect_xianbian(name, text)
    inspect_guihuan(name, text)
    inspect_quanan(name, text)
    require(inspect_chixi(name, text) == 8460 and text.count('JC_APPROACH ready=1 visit=1') == 1 and
            re.findall(r'JC_RUBBING id=(\d+) count=(\d+) new=(\d)', text) ==
            [('1', '1', '1'), ('1', '1', '0')], 'garden, visit or duplicate rubbing')
    rows = read_walk(text)
    require(len(rows) == 800, 'incomplete route')
    data = np.array([r[:-2] for r in rows], float)
    _, i, x, y, z, yaw, pitch, near, rub, pages, clues = data.T
    require(np.isfinite(data).all() and np.array_equal(i, np.arange(800)) and
            np.all(abs(yaw-180.) < .05) and np.all(abs(pitch+9.) < .05) and np.max(abs(z-3692.15)) < 5 and
            abs(x[0]+7300.) < .1 and np.all(np.diff(x[50:640]) < -19.) and np.max(abs(y[:665])) < .1 and
            np.max(abs(x[650:]+19353.46)) < .2 and np.all(np.diff(y[676:693]) > 19.) and
            abs(y[-1]-493.45) < .2 and np.array_equal(near, np.where(i >= 689, 1, -1)) and
            np.array_equal(rub, i >= 689) and np.array_equal(pages, 2*(i >= 716)) and not clues.any(),
            'pillar, lamp, range, input or progress')
    goals, tips = [r[-2] for r in rows], [r[-1] for r in rows]
    require('南院试水 D' in goals[130] and '北院听瓦 A' in goals[130], 'lost side choices')
    if active:
        require(all('水镜台' in g and '按 W ' in g for g in goals[163:638]) and
                all('北侧柱' in t for t in tips[163:638]) and
                all('倒字' in g and '按 A ' in g for g in goals[638:689]) and
                all('按 E 拓印' in g for g in goals[689:716]) and
                all('已收录' in g for g in goals[716:]) and 'Tab' in tips[-1], 'misleading route')
        for a, b in ((163, 638), (676, 689)):
            require(np.all(np.diff([float(g.split()[-2]) for g in goals[a:b]]) < 0), 'distance')
    else:
        require('直行至献殿' in goals[375], 'unexpected control')
    print(name, goals[375], goals[665], goals[689], goals[-1])
    return data, text


def timing(base, reader=replay, count=860, segments=(('fork', 40, 164), ('pools', 164, 480), ('stage', 480, 640), ('walk', 40, 640))):
    reference = None
    for name in ('Base01', 'New02', 'New03', 'Base04'):
        data, log = reader(base, name)
        require('Tracing Screenshot' not in log and '-csvGpuStats' in log, 'invalid timer')
        cols, rows = read_capture(log, user_dir=base/name, expected_frames=count)
        keys = ('FrameTime', 'GPUTime', 'GPU/Prepass', 'GPU/Basepass', 'GPU/ShadowDepths',
                'View/PosX', 'View/PosY', 'View/PosZ')
        values = np.array([[float(rows[int(n)][cols.index(k)]) for k in keys] for n in data[:, 0]])
        pose = np.hstack((data[:, 1:], values[:, 5:]))
        require(np.isfinite(values).all() and values[:, :2].min() > 0 and
                (reference is None or np.allclose(reference, pose, atol=.25, rtol=0)), 'timing or pose')
        reference = pose
        for part, a, b in segments:
            print(name, part, 'frame / gpu / depth / base / shadow median and p95',
                  np.percentile(values[a:b, :5], [50, 95], axis=0).T.round(2).tolist())


def compare(base, images):
    names = ('before', 'after')
    poses = [replay(base, n)[0][:, 1:] for n in names]
    require(np.allclose(*poses, atol=.1, rtol=0), 'movement or actions changed')
    if not images:
        return
    shots = [frames(base/n/'Saved/Jinglang', 'Walk', 800) for n in names]
    for index in (36, 96, 130, 163, 240, 315, 380, 455, 510, 610, 641, 688, 720, 785):
        a, b = [np.asarray(Image.open(seq[index]).convert('RGB'), dtype=np.int16) for seq in shots]
        require(a.shape == b.shape == (800, 1280, 3), 'resolution')
        error = abs(b-a).max(axis=2)
        centre = error[110:680]
        print(index, 'scene pixels above 8 / 32', (centre > 8).sum(), (centre > 32).sum())
        require((centre > 32).mean() < .01 and (centre > 8).mean() < .05, f'scene drift at {index}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('mode', choices=('keys', 'views', 'timing'))
    args = parser.parse_args()
    if args.mode == 'timing':
        timing(args.base)
    else:
        compare(args.base, args.mode == 'views')
    print('PASS', args.mode)

"""Verify side gates, the lantern-lined turn and the actual E transfer to the offering hall."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import inspect_chixi, inspect_guihuan, inspect_quanan, require
from xiyin_check import frames
from yuyin_check import read_capture, read_capture_file


def replay(base, name):
    text = (base / (name+'.log')).read_text(errors='replace')
    active = '-JinCiXianfangStudy' in text or name not in ('before', 'Base01', 'Base04')
    north, side = name.startswith('north'), name.endswith('side')
    require('LogExit: Exiting.' in text and '-JinCiGuihuanStudy' in text and
            ('-JinCiGuihuanNorth' in text) == north and ('-JinCiGuihuanSide' in text) == side and
            f'JC_GUIHUAN_END frames=510 entered=1 clue={int(not north)}' in text and
            not re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|'
                          r'JC_SAVE |JC_LOAD |JC_LIUZHAN_STEP |JC_LIANGQUAN_START ', text), 'route or save')
    inspect_guihuan(name, text, active)
    inspect_quanan(name, text)
    require(inspect_chixi(name, text) == 8460, 'missing near bank')
    rows = re.findall(r'\[\s*(\d+)\]LogTemp: Display: JC_GUIHUAN_RUN i=(\d+) x=([-.\d]+) y=([-.\d]+) '
                      r'z=([-.\d]+) yaw=([-.\d]+) walk=(\d) ready=(\d) goal=\[(.*?)\] hint=\[(.*?)\]', text)
    require(len(rows) == 510, 'incomplete route')
    data = np.array([r[:-2] for r in rows], float)
    _, i, x, y, z, yaw, walk, ready = data.T
    sign = -1 if north else 1
    require(np.isfinite(data).all() and np.array_equal(i, np.arange(510)) and
            np.all(abs(x[:340]+9166.54) < .1) and abs(y[0]*sign+5530.) < .1 and
            np.all(sign*np.diff(y[20:288]) > 19.) and np.all(abs(y[300:471]*sign+36.54) < .2) and
            np.all(np.diff(x[350:450]) > 19.) and abs(x[470]+7033.09) < .2 and
            np.all(abs(yaw[340:470]-(sign*90 if side else 0)) < .1) and
            np.array_equal(walk, i < 471) and np.array_equal(ready, (i >= 441) & (i < 471)) and
            np.all(abs(x[471:]+4200.) < .1) and np.all(abs(y[471:]) < .1) and
            np.ptp(z[:471]) < 12. and 500 < z[-1] < 506, 'blocked walk, wrong ring or E transfer')
    goals = [r[-2] for r in rows]
    hints = [r[-1] for r in rows]
    if active:
        require('灯笼下方' in hints[165] and all('两盏石灯' in h for h in hints[197:282]) and
                all('朱门前' in h for h in hints[282:441]), 'conflicting lower hint')
        lateral = 'D' if north else 'A'
        key = lateral if side else 'W'
        require(all('先回中轴' in g and '按 W ' in g for g in goals[197:282]) and
                all(f'按 {lateral} ' in g for g in goals[282:301]) and
                all('前往金环' in g and f'按 {key} ' in g for g in goals[330:441]) and
                all('按 E' not in g for g in goals[197:441]) and
                all('按 E 入献殿' in g for g in goals[441:471]), 'wrong turn or premature E')
        if not side and '-JinCiJieyinStudy' in text and '-JinCiOldJieyin' not in text:
            require(all(g=='前往金环' for g in goals[307:325]) and '按 W ' in goals[330],
                    'key flicker or missing handoff after gate turn')
        elif not side:
            require('转' in goals[307] and ('W+D' if north else 'W+A') in goals[314], 'mid-turn guidance')
        for a, b in ((197, 282), (350, 441)):
            dist = [float(g.split()[-2]) for g in goals[a:b]]
            require(np.all(np.diff(dist) < 0.), 'non-decreasing distance')
    else:
        require('按 E 入献殿' in goals[205], 'wrong control')
    print(name, goals[205], goals[284], goals[350], 'E', int(i[ready > 0][0]), x[-1], z[-1])
    return data, text


def timing(base):
    reference = None
    for name in ('Base01', 'New02', 'New03', 'Base04'):
        data, log = replay(base, name)
        require('Tracing Screenshot' not in log and '-csvGpuStats' in log, 'invalid timer')
        if '-JinCiXianfangStudy' in log:
            paths = list((base/name/'Saved/Profiling/CSV').glob('Profile*.csv'))
            require(len(paths)==1 and paths[0].name in log, 'missing project capture')
            cols, rows = read_capture_file(paths[0],570)
        else:
            cols, rows = read_capture(log, user_dir=base/name, expected_frames=570)
        keys = ('FrameTime', 'GPUTime', 'GPU/Prepass', 'GPU/Basepass', 'GPU/ShadowDepths',
                'View/PosX', 'View/PosY', 'View/PosZ')
        values = np.array([[float(rows[int(n)][cols.index(k)]) for k in keys] for n in data[:, 0]])
        pose = np.hstack((data[:, 1:], values[:, 5:]))
        require(np.isfinite(values).all() and values[:, :2].min() > 0 and
                (reference is None or np.allclose(reference, pose, atol=.25, rtol=0)), 'timing or pose')
        reference = pose
        for part, a, b in (('gate', 16, 200), ('axis', 205, 295), ('ring', 340, 465)):
            print(name, part, 'frame / gpu / depth / base / shadow median and p95',
                  np.percentile(values[a:b, :5], [50, 95], axis=0).T.round(2).tolist())
            # A single pause may fall below p95. Keep its route index and
            # thread timings so a later pass can check the same position.
            threads=('GameThreadTime','RenderThreadTime','RHIThreadTime')
            if all(k in cols for k in threads):
                peak=a+int(values[a:b,0].argmax())
                costs=[float(rows[int(data[peak,0])][cols.index(k)]) for k in threads]
                require(np.isfinite(costs).all(),'invalid thread timing')
                print(name,part,'over33ms',int((values[a:b,0]>33.33).sum()),
                      'peak_i',peak,'frame / gpu / game / render / rhi',
                      np.array([*values[peak,:2],*costs]).round(2).tolist())
                # Report every hitch with its position. These counters overlap
                # and are not additive. Older captures omit some columns.
                counters=('DrawSceneCommand_StartDelay','Exclusive/RenderThread/RDG',
                          'Exclusive/RenderThread/EventWait/Visibility','Exclusive/GameThread/EventWait')
                available=[(k,cols.index(k)) for k in counters if k in cols]
                for idx in a+np.flatnonzero(values[a:b,0]>33.33):
                    row=rows[int(data[idx,0])]
                    detail={k:round(float(row[j]),2) for k,j in available if row[j]}
                    print(name,part,'hitch',int(idx),'xy',data[idx,2:4].tolist(),
                          'frame / gpu',values[idx,:2].round(2).tolist(),detail)


def compare(base, images):
    names = ('before', 'after')
    poses = [replay(base, n)[0][:, 1:] for n in names]
    require(np.allclose(*poses, atol=.1, rtol=0), 'movement changed')
    if not images:
        for name in ('north', 'side', 'northside'):
            replay(base, name)
        return
    shots = [frames(base/n/'Saved/Guihuan', 'Walk', 510) for n in names]
    for index in (0, 55, 100, 143, 166, 185, 205, 246, 293, 313, 338, 381, 440, 463, 505):
        a, b = [np.asarray(Image.open(seq[index]).convert('RGB'), dtype=np.int16) for seq in shots]
        require(a.shape == b.shape == (800, 1280, 3), 'resolution')
        error = abs(b-a).max(axis=2)
        error[:165, 860:] = 0
        error[670:] = 0
        # Startup exposure settles during the first steps. Check both distant
        # silhouette retention and the close view after facing the doors.
        if index:
            require((error > 8).sum() < 9400 and (error > 40).sum() < 800 and error.mean() < .4,
                    f'distant architecture or light mismatch at {index}')
        if index in (338, 381, 440, 463, 505):
            require((error > 8).sum() < 600, f'changed nearby doors, lights or hall at {index}')
        print(index, 'pixels >8 / >40 / mean', (error > 8).sum(), (error > 40).sum(), round(error.mean(), 3))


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

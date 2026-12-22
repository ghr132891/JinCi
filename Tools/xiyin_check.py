"""West bank ground cover, safe cues, launch and far-bank comparisons."""
import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image

from check_playtest import inspect_wanting, require
from diaojie_check import leap
from guilian_check import read
from yuyin_check import read_capture


def site(log, new, bank=False):
    if bank:
        require('-JinCiWantingStudy' in log and ('-JinCiOldWanting' in log) != new
                and ('JC_WANTING ' in log) == new, 'wrong shoreline')
        new = True  # Both takes include the west understory.
    require(('-JinCiOldXiyin' in log) != new, 'wrong west bank')
    triangles = inspect_wanting('west', log)
    require((triangles > 126108) == new and
            log.count(f'JC_GARDEN_ZONE zone=court batches=8 triangles={triangles} ready=1') == 1,
            'wrong court layers or plant count')


def walk(base, name, timed=False, bank=False):
    log = read(base, name, True)
    active = name not in ('before', 'Base01', 'Base04')
    site(log, active, bank)
    require('-JinCiXiyinStudy' in log and 'JC_SAVE ' not in log and 'JC_LOAD ' not in log,
            'unexpected walk or save')
    rows = re.findall(r'\[\s*(\d+)\]LogTemp: Display: JC_XIYIN_RUN i=(\d+) x=([-.\d]+) y=([-.\d]+) z=([-.\d]+) '
                      r'yaw=([-.\d]+) floor=(\d) wet=([-.\d]+) gust=(\d) goal=\[(.*?)\] prompt=\[(.*?)\]', log)
    require(len(rows) >= 389 if timed else len(rows) == 630 and 'JC_XIYIN_END frames=630' in log, 'short walk')
    data = np.array([r[:-2] for r in rows], float)
    _, i, x, y, z, yaw, floor, wet, gust = data.T
    require(np.isfinite(data).all() and np.array_equal(i, np.arange(len(i))) and not wet.any(), 'timeline or water')
    require(np.all(floor[:226] == 1) and np.all(abs(x[:226]+3380) < 1.)
            and np.all(np.diff(y[35:220]) <= .1) and abs(y[220]+854) < 3., 'blocked path')
    require('乘风上廊' in rows[224][-1] and np.all(floor[294:300] == 1)
            and np.all(z[294:300] > 980.) and np.all(y[294:300] < -3450.), 'missed wind pad')
    if active or bank:
        require('对准西阶' in rows[0][-2] and rows[63][-2].endswith('按 W'), 'wrong initial cue')
    if not timed:
        require(np.all(floor[390:560] == 1) and np.all(abs(x[414:560]+3363.) < 2.)
                and '乘风上廊' in rows[557][-1] and floor[-1] and z[-1] > 980. and y[-1] < -3450.,
                'reverse approach or landing')
        require(np.array_equal(i[gust > 0], np.r_[226:294, 560:628]), 'flight count or time')
        if bank:
            expected = ('左侧' if active else '前方') + '深水  ·  入水后 3 秒内离开'
            require(all(r[-1] == expected for r in rows[390:404]), 'wrong water direction or missing time limit')
        if active or bank:
            require('按 D' in rows[390][-2] and '深水' in rows[390][-1], 'missing near-water cue')
            require(all(r[-2].endswith('按 S') and '深水' not in r[-1] for r in rows[414:475]),
                    'reverse direction or false warning')
        print(name, 'dry arrivals', *data[224, 2:5], *data[557, 2:5], 'landing', *data[-1, 2:5])
    return data, log


def frames(folder, stem, count):
    files = sorted(folder.glob(f'{stem}_*.png'))
    require(files == [folder / f'{stem}_{n:04d}.png' for n in range(count)], 'capture list')
    return files


def capture(base, far, bank=False):
    shots = []
    tracks = []
    for name in ('before', 'after'):
        path = base / name
        if far:
            log = read(path, 'leap', True)
            site(log, name == 'after')
            leap(path, True)
            coords = re.findall(r'JC_DIAOJIE_LEAP i=(\d+) x=([-.\d]+) y=([-.\d]+) z=([-.\d]+)', log)
            tracks.append(np.array(coords, float))
            shots.append(frames(path / 'leap/Saved/Guilian', 'Guilian', 150))
        else:
            tracks.append(walk(base, name, bank=bank)[0][:, 1:])
            shots.append(frames(path / 'Saved/Xiyin', 'Xiyin', 630))
    require(np.allclose(*tracks, atol=.1, rtol=0), 'walks do not match')
    samples = (0, 49, 95, 181, 303, 345, 385, 440, 610)
    if bank:
        samples = sorted((*samples, 341, 390))
    for n in ((63, 78, 109) if far else samples):
        pair = []
        for shot in shots:
            with Image.open(shot[n]) as image:
                require(image.size == (1280, 800) and np.asarray(image.convert('L'))[160:680].std() > 8, 'empty frame')
                pair.append(np.asarray(image.convert('RGB'), dtype=np.int16)[160:680])
        changed = np.max(abs(pair[0]-pair[1]), axis=2) > 8
        diff = np.count_nonzero(changed)
        print(n, 'changed pixels', diff)
        if bank:
            if n == 341:
                # Fixed 1280x800 view, 160 rows trimmed. Relief must show
                # above the bed joint but leave the lower course clear.
                cap = changed[250:360, 620:1080].mean()
                lower = changed[450:520, 620:1080].mean()
                print('cap / lower course fractions', round(cap, 4), round(lower, 4))
                require(cap > .15 and lower < .08, 'hidden cap or obscured lower course')
            if n in (303, 345, 385):
                require(diff > 2400, 'missing shoreline geometry')
            if n in (390, 440):
                require(diff > 300, 'shoreline missing in playable view')
        elif n in (0, 303, 345, 385):
            require(diff > 10000, 'missing ground cover')
        if far and n == 78:
            require(diff > 400, 'missing foliage seen from bridge')


def timing(base, bank=False):
    poses = None
    print('GPU median / P95 (ms) walking, flight and close-up')
    for name in ('Base01','New02','New03','Base04'):
        data, log = walk(base, name, True, bank)
        require('Tracing Screenshot' not in log, 'screenshots during profiling')
        cols, rows = read_capture(log, user_dir=base/name, expected_frames=450)
        samples = np.array([[float(row[cols.index(k)]) for k in
                             ('GPUTime', 'View/PosX', 'View/PosY', 'View/PosZ')] for row in rows])
        selected = samples[data[:389, 0].astype(int)]
        if poses is None:
            poses = selected[:, 1:]
        require(np.allclose(poses, selected[:, 1:], atol=.25, rtol=0), 'different cameras')
        stats = []
        for lo, hi in ((36, 138), (226, 294), (304, 389)):
            gpu = selected[lo:hi, 0]
            require(np.isfinite(gpu).all() and np.min(gpu) > 0, 'invalid GPU results')
            stats.extend([np.median(gpu), np.sort(gpu)[int(np.ceil(.95*len(gpu)))-1]])
        print(name, *(round(float(m), 2) for m in stats))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('mode', choices=['views', 'keys', 'timing', 'leap'])
    parser.add_argument('--wanting', action='store_true', help='compare shoreline and directional warning')
    args = parser.parse_args()
    if args.wanting and args.mode == 'leap':
        parser.error('leap is only available for the understory comparison')
    if args.mode == 'keys':
        walk(args.base, 'keys', bank=args.wanting)
    elif args.mode == 'timing':
        timing(args.base, args.wanting)
    else:
        capture(args.base, args.mode == 'leap', args.wanting)

"""Compare the first-channel ginkgo in UE branch, distance and wind studies."""
import argparse
from itertools import groupby
from pathlib import Path
import re

from check_playtest import (inspect_channels, inspect_fan_range, inspect_garden,
                            inspect_paving, inspect_quming, require)
from frame_report import read_rows, read_view, view_drift
from zhenxi_check import inspect, sky_clear

SHOTS = 'Play Avenue Leader Cross Near Retreat Return Lateral Wind'.split()
TIMES = [f'Time{i:02d}' for i in range(24)]
GATE = (54, 120, 180, 210, 246)


def gap_length(clear):
    return max((sum(1 for _ in rows) for sky, rows in groupby(clear) if sky), default=0)


def check_beds(old, new):
    require(len(old) == len(new) == 40, 'missing planting batch')
    require([i for i in range(40) if old[i] != new[i]] == [1, 3], 'unrelated planting changed')
    for i in (1, 3):
        # Vertices, indices, hash, bounds and collision.
        a, b = old[i], new[i]
        require(a[2] != b[2] and a[1] == b[1], 'mesh hash or triangle count')
        # A thicker shoot can move the outer bark bounds by a fraction of a cm.
        def bounds(row):
            hit = re.fullmatch(r'centre=X=([-\d.]+) Y=([-\d.]+) Z=([-\d.]+) radius=([\d.]+) collision=0', row[3])
            require(hit is not None, 'wrong bounds or blocking geometry')
            return tuple(map(float, hit.groups()))
        require(all(abs(x-y) <= (0 if i == 1 else .1) for x, y in zip(bounds(a), bounds(b))),
                'planting envelope changed')
        require(int(a[0]) - int(b[0]) == (0 if i == 1 else 96*9), 'unexpected branch count')


def log_for(path, active):
    log = path.read_text(errors='replace')
    require('LogExit: Exiting.' in log and not re.search(
        r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material', log), str(path))
    args = re.findall(r'LogInit: Command Line: (.*)', log)
    require(len(args) == 1 and ('-JinCiOldXingzhi' in args[0].split()) != active, 'wrong edition')
    require('JC_GARDEN_ZONE zone=walk batches=40 triangles=1986130 ready=1' in log and
            'JC_BAIYIN_TREES count=20 nonblocking=20' in log, 'wrong scene')
    return log


def gate_log(path, active):
    log = log_for(path, active)
    require('JC_ART_CAMERA eye=X=-29460.000 Y=-1360.000 Z=3770.000 '
            'target=X=-27234.000 Y=-1490.000 Z=3975.000 fov=83.0' in log and
            'JC_YUANXING_LOD far=1 reset=1 x=-29460 y=-1360 fov=83.0' in log and
            'JC_CHUYE menu=0' in log and 'JC_GATE_SKY active=1' in log and sky_clear(log) is not None,
            'wrong gate camera, LOD or lighting')
    return log


def gate(base):
    import numpy as np
    from PIL import Image

    for side in ('GateOld', 'GateNew'):
        log = gate_log(base / (side + '.log'), side == 'GateNew')
        shots = re.findall(r'\[\s*(\d+)\]LogCore: Display: Tracing Screenshot "Frame(\d+)" taken with size: 1920 x 1080', log)
        require(shots == [(str(i), str(i)) for i in GATE] and '-fps=30' in log, 'missing gate images')
        for n in GATE:
            with Image.open(base / side / f'Saved/Screenshots/MacEditor/Frame{n}.png') as img:
                require(img.size == (1920, 1080), 'wrong resolution')
                pixels = np.asarray(img.convert('RGB'), dtype=np.int16)
            # The original 18 rows of uninterrupted sky, at the same framing as 1.180.
            r, g, b = pixels[308:326, 1042:1118].transpose(2, 0, 1)
            total = r + g + b
            clear = ((total > 475) & (r-b < 19)).all(axis=1)
            gap = gap_length(clear)
            # Reject passing clouds, a deleted tip and a solid mass in place of a twig.
            tip = pixels[277:308, 1060:1090]
            yellow = np.count_nonzero(tip[:, :, 0] - tip[:, :, 2] > 25)
            contrast = (np.median(total, axis=1) - total[:, 25:36].min(axis=1)) / 3
            distinct = int((contrast >= 20).sum())
            print(side, n, f'gap={gap} visible={distinct}/18 yellow={yellow} contrast={contrast.mean():.2f}')
            require(yellow > 90 and (total > 475).mean() > .85, 'missing tip or obscured sky')
            if side == 'GateNew':
                require(gap <= 2 and distinct >= 16, 'broken spur')
            else:
                require(gap >= 14 and distinct <= 4, 'baseline no longer reproduces gap')


def views(base):
    import numpy as np
    from quying_check import frame

    beds, cameras, motion = [], [], []
    for side in ('before', 'after'):
        log = log_for(base / (side + '.log'), side == 'after')
        require('-JinCiXingzhiStudy' in log and 'JC_SHUXING_END frames=33' in log, 'wrong study')
        inspect_garden(side, log, ('walk',), jianshi=True, taihen=True, yanjie=True, suifeng=True,
                       qutai=True, yuantai=False, shuxing=True, xingye=True, luoxing=True, qucao=True, yeshao=True)
        inspect_channels(side, log, chengli=True, piaoxing=True, huilan=True)
        inspect_quming(side, log)
        inspect_paving(side, log, chentong=True, qushi=True, runpo=True)
        inspect_fan_range(side, log, travel=True)
        for stamp in ('JC_SHUYING bark=184420 invalid=0', 'JC_LINTING_CROWN evergreen=15960 gold=5880 invalid=0',
                      'JC_YUANXING_CHECK near=126000 far=50400 invalid=0', 'JC_LUOXING_CHECK contacts=480 invalid=0'):
            require(stamp in log, stamp)
        states, far = [], None
        for line in log.splitlines():
            if 'JC_YUANXING_LOD ' in line:
                far = int(re.search(r'far=(\d)', line)[1])
            if 'JC_QUYING_VIEW shot=' in line:
                states.append(far)
        require(states == [0, 1, 0, 0, 0, 1, 0, 0, 1] + [1]*24, 'wrong visible mesh')
        require(re.findall(r'JC_QUYING_VIEW shot=(\w+)', log) == SHOTS + TIMES, 'shot order')
        cameras.append(re.findall(r'JC_ART_CAMERA eye=[^\r\n]+', log))
        rows = re.findall(r'JC_BED_CHECK walk (\d+) verts=(\d+) indices=(\d+) hash=(\w+) ([^\r\n]+collision=0)', log)
        require([int(row[0]) for row in rows] == list(range(40)), 'bed order or collision')
        beds.append([row[1:] for row in rows])
        crown = np.stack([frame(base, side, name)[260:473, 577:833].copy() for name in TIMES])
        steps = abs(np.diff(crown, axis=0)).mean(axis=(1, 2, 3))
        require(min(steps) > .2 and max(steps) < 3*np.median(steps), 'frozen or jumping foliage')
        motion.append(steps.mean())
        print(side, f'wind={steps.mean():.4f} peak={max(steps):.4f}')
    require(len(cameras[0]) == 8 and cameras[0] == cameras[1], 'camera mismatch')
    require(.7*motion[0] < motion[1] < 1.3*motion[0], 'wind amplitude')
    check_beds(*beds)
    for name in SHOTS:
        old, new = [frame(base, side, name) for side in ('before', 'after')]
        mae = abs(old-new).mean()
        print(name, f'mean RGB difference={mae:.4f}')
        require(min(old.std(), new.std()) > 10, 'blank shot')
        if name in ('Leader', 'Lateral'):
            require(mae > .1, 'unchanged close-up')
        elif name in ('Play', 'Avenue', 'Retreat', 'Wind'):
            require(mae < 1., 'unintended wide shot change')


def bench(base):
    poses = []
    for name in ('GateOld1', 'GateNew1', 'GateNew2', 'GateOld2'):
        log = gate_log(base / (name + '.log'), 'New' in name)
        require('Tracing Screenshot' not in log and 't.MaxFPS 0' in log and '-benchmark' not in log, 'wrong profile')
        path = base / (name + '.csv')
        inspect(path)
        header, rows, _ = read_rows(path)
        poses.extend(read_view(header, rows))
    require(not view_drift(poses), 'camera drift')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('gate', type=Path)
    parser.add_argument('views', type=Path)
    parser.add_argument('--bench', type=Path)
    args = parser.parse_args()
    gate(args.gate)
    views(args.views)
    if args.bench:
        bench(args.bench)

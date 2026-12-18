"""Check UE channel section pairs, return trip hysteresis and matching captures."""
import argparse
from pathlib import Path
import re

from check_playtest import inspect_channels, inspect_garden, inspect_quming, require
from qutai_check import frame


def check(base):
    shots = 'Play Walk Ripple West Root Edge East Five Nine Shade Breeze Approach Out Far Back Return Lens'.split()
    cameras, patches = [], []
    for side in ('before', 'after'):
        log = (base/(side+'.log')).read_text()
        new = side == 'after'
        require('JC_YUANTAI_END frames=17' in log and ('-JinCiOldYuantai' in log) != new, side)
        inspect_channels(side, log, quying=True)
        inspect_quming(side, log)
        inspect_garden(side, log, ('walk',), jianshi=True, taihen=True, yanjie=True,
                       suifeng=True, qutai=True, yuantai=new)
        pins, verts = (290, 15102) if new else (170, 9486)
        require(f'JC_YANJIE_WIND pinned={pins} vertices={verts}' in log, side+' spike wind')
        require(re.findall(r'JC_QINGLU_CHECK [^\r\n]* invalid=(\d+)', log) == ['0'], side+' ground validation')
        require(re.findall(r'JC_QUTAI_VIEW shot=(\w+)', log) == shots, side+' frames')
        cameras.append(re.findall(r'JC_ART_CAMERA eye=[^\r\n]+', log))
        rows = re.findall(r'JC_BED_CHECK walk (\d+) (.*?) (centre=.*? collision=\d+)', log)
        require([int(i) for i, _, _ in rows] == list(range(40)), side+' missing components')
        patches.append(rows)
        if not new:
            require('JC_YUANTAI_LOD' not in log, side+' range enabled')
            continue
        states = {}
        current = None
        for line in log.splitlines():
            lod = re.search(r'JC_YUANTAI_LOD far=(\d+) saved=(\d+)', line)
            if lod:
                current, saved = map(int, lod.groups())
                require(0 <= current <= 6 and saved == current*8952, line)
            if 'JC_QUTAI_VIEW shot=' in line:
                states[line.split('shot=')[-1].strip()] = current
        require([states[s] for s in shots[-6:]] == [5,4,5,5,4,0], str(states))
        require(states['West'] == 3 and states['Play'] == 5, str(states))
    require(len(cameras[0]) == 15 and cameras[0] == cameras[1], 'unmatched camera transforms')
    require(cameras[0][-5] == cameras[0][-3], 'outbound and inbound views differ')
    for old, new in zip(*patches):
        require(old[2] == new[2] and old[2].endswith('collision=0'), str(new))
        if old[0] not in ('0', '12'):
            require(old == new, 'unrelated bed changed '+old[0])
    for shot in shots:
        old, new = [frame(base, side, shot) for side in ('before', 'after')]
        diff = abs(new-old)
        changed = int((diff.max(axis=2) > 15).sum())
        print(f'{shot:10} far={states[shot]}  mean={diff.mean():.4f}  max={diff.max()}  changed={changed}')
        require(new.std() > 10 and diff.mean() < .25 and changed < .002*1400*850, shot+' image mismatch')
    print('Yuantai OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('base', type=Path)
    check(parser.parse_args().base)

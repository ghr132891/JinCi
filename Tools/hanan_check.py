"""Verify the two east pools and the direction on returning to the paper figure."""
import argparse
from pathlib import Path
import re
from zlib import crc32

import numpy as np

from check_playtest import inspect_baiyi, inspect_chiwen, require
from chiwen_check import view, walk_data
from jinglang_check import timing
from shilu_check import rig, snapshots


def walk(base, name):
    current = name in ('after', 'south', 'New02', 'New03')
    data, log, rows = walk_data(base, name, circle=True, active=True, west=False,
                                south=name.startswith('south'), grouped=True, shelf=current)
    require(rig(name, log, stone=True) == current and '-JinCiHananStudy' in log and
            ('-JinCiOldHanan' in log) != current, 'unexpected comparison')
    inspect_baiyi(name, log)
    require(all('回中轴' in r[-2] for r in rows[283:445]) and
            all('按 W ' in r[-2] and '水镜台' in r[-2] for r in rows[445:540]), 'lost way back')
    return data, log


def archive(base, name):
    current = name == 'current'
    write, resume = [(base/f'{name}-{phase}.log').read_text(errors='replace') for phase in ('Write', 'Resume')]
    for log in (write, resume):
        require('LogExit: Exiting.' in log and '-JinCiHananArchive' in log and
                ('-JinCiOldHanan' in log) != current and
                not re.search('JC_FAIL|: Error:|Fatal error:|Ensure condition failed', log), 'archive run')
        inspect_chiwen(name, log, grouped=True, shelf=current)
    require('JC_HANAN_RECORD stations=2 invalid=8' in write and
            'JC_HANAN_WRITE manual=1 auto=2' in write and
            f'JC_HANAN_RESUME manual=1 auto=2 lessons=3 retry=1 canal={int(current)}' in resume and
            'JC_SAVE ' not in resume, 'manual record altered autosave')
    records = list((base/name/'Saved/SaveGames').glob('*.sav'))
    require(len(records) == 3 and len({p.stem[:-2] for p in records}) == 1, 'unexpected slots')
    data = {}
    for p in records:
        require(re.fullmatch('JinCi_ArchiveTest_[0-9A-F]{32}_[ABM]', p.stem), 'profile')
        d = data[p.stem[-1]] = p.read_bytes()
        require(len(d) == 45 and d[:2] == b'JC' and (d[2], d[24]) == ((6, 4) if current else (4, 2))
                and d[7] == 0 and d[23] == 3 and crc32(d[:-4]) == int.from_bytes(d[-4:], 'little'),
                'station or checksum')
    def serial(d):
        return int.from_bytes(d[-8:-4], 'little')
    auto = max((data['A'], data['B']), key=serial)
    require(data['M'][21] == 2 and auto[21] == 3 and data['M'][33:37] == auto[33:37] and
            list(map(int, re.findall(r'JC_LOAD (\d+) floor=0', resume))) ==
            [serial(auto), serial(data['M']), serial(auto)], 'slot selection')
    rows = re.findall(r'JC_HANAN_BOOK read=1 step=(\d+) lessons=3 pages=(\d+) lock=(-?\d+) rest=(\d) '
                      r'wave=([\d.]+) x=-20370.0 goal=\[([^\]]+)\]', resume)
    require([int(r[0]) for r in rows] == list(range(1, 7)), 'landing')
    for step, pages, lock, rest, wave, goal in rows:
        practising = step in ('3', '4')
        require(pages == ('2' if step in ('1', '6') else '1') and
                (lock, rest) == (('23', '0') if practising else ('-1', '1')) and
                (float(wave) > 0) == practising and
                ('第三渠' in goal) == (current and not practising), 'route after recovery')
    print(name, 'version', auto[2], 'manual / auto', serial(data['M']), serial(auto), rows[1], rows[-1])


def compare(base, pair):
    trails = [walk(base, name)[0][:, 1:] for name in pair]
    require(np.allclose(*trails, atol=.1, rtol=0), 'camera or runner moved')
    frames = [35, *range(84, 103), 130, 175, 210, 290, 314, 330, *range(342, 363), 383, 460, 515, 615]
    results = []
    for name in pair:
        images = snapshots(base, name, frames)
        road = view(images[210])[407:469, 1160:1260].mean(axis=2)
        shore = np.stack([view(images[i])[200:450, 300:1190].mean(axis=2) for i in range(342, 363)])
        far = shore[:, :8, 16:572]
        water = shore[:, 28:115, 32:650]
        stones = shore[:, 191:229, 320:]
        lip = shore[:, 241:249, 320:]
        values = np.array([road.mean(), np.percentile(road, 95), far.mean(), water.mean(),
                           water.std(), stones.mean(), lip.mean(), abs(np.diff(shore, axis=0)).mean()])
        print(name, 'road, p95, far, centre, contrast, shelf, edge, motion', values.round(3))
        require(np.isfinite(values).all() and 0 < values[-1] and water.std() > 3, 'blank or static')
        highlights = [view(images[i])[407:469, 1160:1260].mean(axis=2) for i in (175, 210)]
        require(all(np.mean(x > 249.) < .02 for x in highlights), 'clipping during walk')
        results.append(values)
    old, new = results
    require(new[1] < 250 and new[5] > new[6] and new[5]-new[2] > old[5]-old[2] and
            new[-1] < old[-1]*1.4+.2,
            'clipped sun, lost shelf or unstable reflections')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('mode', choices=('keys', 'views', 'timing', 'archive'))
    args = parser.parse_args()
    if args.mode == 'views':
        for pair in (('before', 'after'), ('southbase', 'south')):
            compare(args.base, pair)
    elif args.mode == 'timing':
        timing(args.base, walk, 700, (('fork', 40, 164), ('bank', 305, 362),
                                     ('turn', 362, 417), ('walk', 35, 605)))
    elif args.mode == 'archive':
        for name in ('prior', 'current'):
            archive(args.base, name)
    else:
        for name in ('after', 'south'):
            walk(args.base, name)
    print('PASS', args.mode)

"""Verify both B1 return routes and the B2 partial-load playthrough."""
import argparse
from pathlib import Path
import re


def verify(log):
    if re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed', log):
        raise ValueError('UE failure')
    expected = []
    for step in range(1, 24):
        floor = int(step in (3, 7, 22, 23) or 9 <= step <= 19)
        faces = ('3012' if step < 10 or step == 14 else '0012' if step <= 15 else
                 {16: '0112', 17: '0212', 18: '0222'}.get(step, '0232'))
        expected.append((str(step), str(floor), faces, '0/0'))
    for step, cups in enumerate(['0/0', '5/0', '5/0', '2/3', '2/3', '5/0', '5/0', '5/0', '5/0', '0/0'], 30):
        expected.append((str(step), '2', '0231', cups))
    steps = re.findall(r'JC_GUILIU step=(\d+) floor=(\d) faces=(\d{4}) cups=(\d/\d)', log)
    if steps != expected:
        errors = [(a,b) for a,b in zip(steps, expected) if a != b]
        raise ValueError(f'Unexpected shrine state: {errors[:2]}, {len(steps)} of {len(expected)} steps')
    pours = re.findall(r'JC_LIUZHAN_STEP key=(\d) large=(\d) small=(\d) solved=(\d)', log)
    if [''.join(p) for p in pours] != ['1500', '5230', '6500', '0000',
                                        '1500', '5230', '4200', '5020', '1520', '5431']:
        raise ValueError(f'Unexpected transfer or duplicate commit: {pours}')
    pos = 0
    for event in ('LoadMap(/Game/Maps/L_JinCi_Detail)', 'JC_WALK_COMPLETE', 'JC_STEALTH', 'JC_DRAINED',
                  'JC_GUILIU step=3 ', 'JC_GUILIU step=8 ', 'JC_GUILIU step=14 ', 'JC_GUILIU step=20 ',
                  '返回镇水前殿', 'JC_GUILIU step=23 ', 'JC_STEP 15 ', 'JC_GUILIU step=32 ',
                  'JC_LIUZHAN_STEP key=5 large=2 small=3', '返回引泉回廊', 'JC_GUILIU step=33 ',
                  'JC_GUILIU step=39 ', 'JC_SHRINE 8 turns, cups 4/3', 'JC_PUMP 1', 'JC_PUMP 2',
                  'JC_REWARD wedge and cloak', 'JC_JOURNAL verified damaged-save fallback',
                  'JC_PALACE_COMPLETE plunge=1', 'JC_RAFTERS_COMPLETE order=210', 'JC_FLUSH cleared=1',
                  'JC_SANCTUM_PASS mask=3', 'JC_ENDING_LOAD used=2 prepared=3', 'JC_REPLAY_RETURN',
                  'JC_PASS full court traversal', 'LogExit: Exiting.'):
        start = log.find(event, pos)
        if start == -1:
            raise ValueError(f'Missing or out of order: {event}')
        pos = start + len(event)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('log', type=Path)
    verify(parser.parse_args().log.read_text(errors='replace'))
    print('PASS B1 two entrances, shrine reset and reload, B2 interrupted exit, reload, reverse, reset and finale')

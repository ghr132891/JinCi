"""Check all six knot orders, the unarmed retreat and the return to the pillar."""
import argparse
from itertools import permutations
from pathlib import Path
import re


def verify(log, order):
    if re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed', log):
        raise ValueError('UE failure')
    expected = []
    mask = 0
    for n in order:
        mask |= 1 << int(n)
        expected.append((n, str(mask)))
    if re.findall(r'JC_KNOT id=(\d) mask=(\d)', log) != expected:
        raise ValueError(f'Unexpected knot order or repeated release for {order}')
    events = [
        'LoadMap(/Game/Maps/L_JinCi_Detail)', 'JC_WALK_COMPLETE', 'JC_STEALTH', 'JC_DRAINED',
        'JC_PALACE_COMPLETE plunge=1', 'JC_RAFTERS ready=1', 'JC_KNOT ',
        'JC_WEIGHT_DROP mask=7 armed=0', f'JC_SANSUO order={order} mask=7 pillar=0',
        'JC_SLUICE opened', 'JC_FLUSH cleared=1', 'JC_CONFIRM ready=1 replay=0',
        'JC_SANSUO missing=G available=1 used=0', '回到殿前  ·  探索成果已保留',
        'JC_SANSUO load=1 latch=1 pillar=0 mask=7', 'JC_SANSUO armed=1 mask=7 latch=1',
        f'JC_RAFTERS_COMPLETE order={order}', 'JC_CONFIRM ready=3 replay=0',
        'JC_SANCTUM_BEGIN mask=3 expected=2', 'JC_SANCTUM_PASS mask=3 used=2',
        'JC_ENDING_LOAD used=2 prepared=3', 'JC_CONFIRM ready=3 replay=1',
        'JC_REPLAY_RETURN retained=2', 'JC_PASS full court traversal', 'LogExit: Exiting.'
    ]
    pos = 0
    for event in events:
        start = log.find(event, pos)
        if start < 0:
            raise ValueError(f'{order} missing or out of sequence: {event}')
        pos = start + len(event)
    for name in ('JC_RAFTERS ready=', 'JC_WEIGHT_DROP ', 'JC_SLUICE opened', 'JC_FLUSH cleared=',
                 'JC_SANSUO armed=', 'JC_SANCTUM_PASS ', 'JC_PASS full court'):
        if log.count(name) != 1:
            raise ValueError(f'{order} unexpected count for {name}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    folder = parser.parse_args().folder
    for i, digits in enumerate(permutations('012'), 1):
        sequence = ''.join(digits)
        verify((folder / f'route{i}.txt').read_text(errors='replace'), sequence)
        print(f'PASS {sequence} single counterweight, missing G, retreat, return, pillar and finale')

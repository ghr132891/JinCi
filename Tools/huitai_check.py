"""Check the loft-first playthrough including interrupted return journeys."""
import argparse
from pathlib import Path
import re


def verify(log):
    if re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed', log):
        raise ValueError('UE failure')
    events = ['LoadMap(/Game/Maps/L_JinCi_Detail)', 'JC_WALK_COMPLETE', 'JC_STEALTH',
              'JC_DRAINED', 'JC_HUITAI_FIRST drained=1 bells=0 wedge=0',
              'JC_RAFTERS_COMPLETE order=210', 'JC_SLUICE opened',
              'JC_HUITAI_FORK pillar=1 latch=1 wedge=0', 'JC_SHRINE', 'JC_PLUNGE foe=5']
    for room, direction, destination in ((3, 1, 0), (0, -1, 3)):
        use = f'JC_HUITAI_E from={room} dir={direction} wedge=0 locked=1'
        events += [f'JC_HUITAI_CALL dock={room}', f'JC_HUITAI_RETAP dock={room} ignored=1',
                   f'JC_HUITAI_DOCK dock={room}', use, f'JC_HUITAI_RESTORE dock={room} wedge=0 lift=0', use]
        if room == 3:
            events += ['JC_HUITAI_BLOCKED dock=3 retry=1', use]
        events += [f'JC_HUITAI_ARRIVE dock={destination} wedge=0']
    events += ['JC_REWARD wedge and cloak',
               'JC_HUITAI_LOAD pillar=1 latch=1 wedge=1 cloak=1 drained=1 bells=0',
               'JC_JOURNAL verified damaged-save fallback', 'JC_HUITAI_ARRIVE dock=0 wedge=1',
               'JC_PALACE_COMPLETE plunge=1 loftfirst=1', 'JC_ZHADAO_CROSS', 'JC_FLUSH cleared=1',
               'JC_SANCTUM_PASS mask=3', 'JC_ENDING_LOAD used=2 prepared=3',
               'JC_REPLAY_RETURN', 'JC_HUITAI_RECORD docks=4 invalid=20',
               'JC_PASS full court traversal', 'LogExit: Exiting.']
    pos = 0
    for item in events:
        start = log.find(item, pos)
        if start == -1:
            raise ValueError(f'Missing or out of sequence: {item}')
        pos = start + len(item)
    for key, number in [('JC_HUITAI_CALL ', 2), ('JC_HUITAI_DOCK ', 2),
                        ('JC_HUITAI_RESTORE ', 2), ('JC_HUITAI_E ', 5),
                        ('JC_HUITAI_BLOCKED ', 1), ('JC_HUITAI_RETAP ', 2), ('JC_HUITAI_ARRIVE ', 3), ('JC_REWARD ', 1),
                        ('JC_SLUICE opened', 1), ('JC_FLUSH cleared=1', 1), ('JC_RAFTERS_COMPLETE ', 1)]:
        if log.count(key) != number:
            raise ValueError(f'Unexpected count for {key}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('log', type=Path)
    verify(parser.parse_args().log.read_text(errors='replace'))
    print('PASS loft, sluice, B3, lift reload in both directions, deferred reward, gate, finale')

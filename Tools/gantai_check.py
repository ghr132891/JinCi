"""Check interrupted wheel input, B3 retreat, fall and retry in a full journey."""
import argparse
from pathlib import Path
import re


def verify(log):
    if re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed', log):
        raise ValueError('UE failure')
    events = [
        'LoadMap(/Game/Maps/L_JinCi_Detail)', 'JC_WALK_COMPLETE', 'JC_STEALTH',
        'JC_DRAINED', 'JC_SHRINE 8 turns, cups 4/3', 'JC_PASSAGE 2 -> 3  听水潭',
        'JC_GANTAI west-release room=3 level=0', 'JC_GANTAI west-clear room=3 level=0',
        'JC_PUMP 1', 'JC_POOL level=1', 'JC_GANTAI middle room=3 level=1',
        'JC_PASSAGE 3 -> 2  返回引泉回廊', 'JC_GANTAI withdraw room=2 level=0',
        'JC_PASSAGE 2 -> 3  听水潭', 'JC_GANTAI reenter room=3 level=0',
        'JC_GANTAI entrance room=3 level=0', 'JC_PUMP 1', 'JC_GANTAI mid-drain room=3 level=0',
        'JC_LOAD 1 floor=3', 'JC_GANTAI reload room=3 level=0', 'JC_PUMP 1', 'JC_POOL level=1',
        'JC_GANTAI middle room=3 level=1', 'JC_GANTAI east-release room=3 level=1',
        'JC_GANTAI east-clear room=3 level=1', 'JC_PASSAGE 3 -> 3  跌入水槽',
        'JC_GANTAI east-rescue room=3 level=1 life=90 hold=0.00',
        'JC_GANTAI held-locked room=3 level=1 life=90 hold=0.00',
        'JC_PASSAGE 3 -> 3  回到干台', 'JC_GANTAI retry room=3 level=0 life=100 hold=0.00',
        'JC_PASSAGE 3 -> 3  跌入水槽', 'JC_GANTAI west-rescue room=3 level=0 life=90 hold=0.00',
        'JC_PUMP 1', 'JC_POOL level=1', 'JC_GANTAI middle room=3 level=1',
        'JC_PUMP 2', 'JC_POOL level=2', 'JC_GANTAI low room=3 level=2', 'JC_PLUNGE foe=5',
        'JC_REWARD wedge and cloak', 'JC_JOURNAL verified damaged-save fallback',
        'JC_PALACE_COMPLETE plunge=1', 'JC_RAFTERS_COMPLETE order=210', 'JC_FLUSH cleared=1',
        'JC_SANCTUM_PASS mask=3', 'JC_ENDING_LOAD used=2 prepared=3', 'JC_REPLAY_RETURN',
        'JC_PASS full court traversal', 'LogExit: Exiting.'
    ]
    pos = 0
    for item in events:
        i = log.find(item, pos)
        if i < 0:
            raise ValueError(f'Missing or out of order: {item}')
        pos = i + len(item)
    for pattern, order in ((r'JC_PUMP (\d+)', '11112'), (r'JC_POOL level=(\d+)', '1112')):
        if ''.join(re.findall(pattern, log)) != order:
            raise ValueError('Pump ran twice or wrong water level')
    for side in ('west', 'east'):
        for state in ('release', 'clear'):
            samples = re.findall(rf'JC_GANTAI {side}-{state} .*?hold=([.\d]+)', log)
            if len(samples) != 1 or not (0.45 <= float(samples[0]) < 0.5 if state == 'release'
                                         else float(samples[0]) == 0):
                raise ValueError(f'Unexpected {side} {state}: {samples}')
    for key in ('JC_REWARD ', 'JC_GANTAI retry ', 'JC_GANTAI east-rescue ', 'JC_GANTAI west-rescue ', 'JC_PASS full court'):
        if log.count(key) != 1:
            raise ValueError(f'Unexpected count for {key}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('log', type=Path)
    verify(parser.parse_args().log.read_text(errors='replace'))
    print('PASS two interrupts, withdrawal, mid-drain reload, two falls, held E, retry, reward and finale')

"""Verify the south aisle and the rear spring on the same journey."""
import argparse
from pathlib import Path
import re


def verify(log):
    if re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed', log):
        raise ValueError('UE failure')
    events = ['LoadMap(/Game/Maps/L_JinCi_Detail)', 'JC_WALK_COMPLETE', 'JC_DRAINED',
              'JC_HOUQUAN_STATE state=1 screen=1 floor=1', 'JC_PALACE_COMPLETE',
              'JC_RAFTERS_COMPLETE', 'JC_FLUSH cleared=1']
    for opened in (0, 1):
        events.extend(f'JC_HOUQUAN open={opened} stop={i} ' for i in range(6))
        if not opened:
            events.extend(['JC_OFFERING reachable=1', 'JC_HOUQUAN_STATE state=0 screen=0 floor=0',
                           'JC_HOUQUAN_STATE state=2 screen=0 floor=1', 'JC_SANCTUM_PASS mask=3',
                           'JC_ENDING_LOAD used=2 prepared=3', 'JC_REPLAY_RETURN'])
    events.extend(['JC_HOUQUAN_RESCUE stable=1 retained=1', 'JC_PASS full court traversal', 'LogExit: Exiting.'])
    pos = 0
    for event in events:
        start = log.find(event, pos)
        if start < 0:
            raise ValueError(f'Missing or out of order: {event}')
        pos = start + len(event)
    points = re.findall(r'JC_HOUQUAN open=(\d) stop=(\d) pos=X=([-.\d]+) Y=([-.\d]+) Z=([-.\d]+).*?goal=([^\r\n]*)', log)
    if len(points) != 12:
        raise ValueError('Expect one outbound and return walk in each phase')
    for won, step, x, y, z, hint in points:
        if step == '2':
            goal, height, cue = (10080, 272, '山脚回泉口') if won == '1' else (6111, 1022, '殿后格窗')
            if abs(float(x)-goal)>16 or abs(float(y)+2420)>40 or abs(float(z)-height)>8 or cue not in hint:
                raise ValueError(f'Wrong endpoint or hint: {x} {y} {z} {hint}')
        if step == '5' and (abs(float(x)-4550)>18 or abs(float(y))>18):
            raise ValueError('Failed to return to the hall')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('log', type=Path)
    verify(parser.parse_args().log.read_text(errors='replace'))
    print('PASS screen collision, spring, south aisle, return to hall')

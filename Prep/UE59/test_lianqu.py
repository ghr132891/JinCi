from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'Tools'))
from check_playtest import inspect_lianqu


class AxialLilies(unittest.TestCase):
    def test_instance_readback(self):
        summary = ('JC_TEMPLE_WALK pieces=4291 supports=136 ready=1\n'
                   'JC_QUANTING_LILIES count=45 mesh=SM_QuantingLily collision=0\n')
        offsets = (-913., -655., -55., 204., 911.)
        rows = ''.join(f'JC_LIANQU x={x} y={y*s} id={i} dx={offset} dy=48.0 scale=0.96 match=1\n'
                       for x, y in ((-12650,1110),(-22600,1020)) for s in (-1,1)
                       for i, offset in enumerate(offsets))
        ok = summary+rows
        inspect_lianqu('all', ok*2)
        for bad in (summary, rows, ok+rows, ok.replace('45 mesh', '44 mesh'),
                    ok.replace('id=4', 'id=2'), ok.replace('match=1', 'match=0', 1),
                    ok.replace('48.0', '294.0'), ok.replace('0.96', '0.0'),
                    ok.replace('-655.0', '-710.0'), ok.replace('1110', '3970'),
                    ok+'-JinCiOldLianqu'):
            with self.assertRaises(ValueError):
                inspect_lianqu('bad', bad)

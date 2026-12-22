from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'Tools'))
from check_playtest import inspect_shilu


class CourtStone(unittest.TestCase):
    def test_material_binding(self):
        walk = 'JC_TEMPLE_WALK pieces=4291 supports=136 ready=1\nJC_TAIGEN_ANCHORS materials=3\n'
        flags = 'JC_SHILU court=M_ShiluCourt count=6 bound=1\n'
        before = flags.replace('M_ShiluCourt', 'M_QingjieCourt')
        inspect_shilu('repeat', (walk+flags)*2)
        inspect_shilu('previous', '-JinCiOldShilu\n'+walk+before, active=False)
        for bad in ('', before, flags*2, flags+'-JinCiOldShilu', flags.replace('6', '5'),
                    flags.replace('bound=1', 'bound=0')):
            with self.assertRaises(ValueError):
                inspect_shilu('invalid', walk+bad)

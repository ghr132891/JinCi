from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'Tools'))
from check_playtest import inspect_tongxiu


class CourtWeathering(unittest.TestCase):
    def test_packages(self):
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Tongxiu")',
                      (ROOT/'Config/DefaultGame.ini').read_text())
        for key in ('Stone','Bronze','Lacquer','Carving'):
            raw = (ROOT/'Content/Tongxiu'/f'M_Tongxiu{key}.uasset').read_bytes()
            self.assertEqual(raw[:4],bytes.fromhex('c1832a9e'))
            for texture in ('T_Limestone_C','T_Limestone_N'):
                self.assertIn(('/Game/Courtyard/Textures/'+texture).encode(),raw)

    def test_slots(self):
        header = 'JC_TEMPLE_WALK pieces=4291\n'
        labels = 'stone=M_TongxiuStone bronze=M_TongxiuBronze carving=M_TongxiuCarving lacquer=M_TongxiuLacquer'
        pair = header+''.join(f'JC_TONGXIU mesh=SM_Taimu{s} {labels}\n' for s in ('Stele','Arch'))
        old = '-JinCiOldTongxiu '+header
        inspect_tongxiu('previous', old, active=False)
        inspect_tongxiu('loaded', pair*2)
        for broken in (header, pair+header, pair.replace('Stele','Arch'), pair.replace('Bronze','Stone'),
                       pair+'Failed to compile Material', pair+old, pair+'Failed to load /Game/Tongxiu/M'):
            with self.assertRaises(ValueError):
                inspect_tongxiu('bad', broken)
        with self.assertRaises(ValueError):
            inspect_tongxiu('fallback',old+pair,active=False)

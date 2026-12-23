"""The ten road patches must use the selected finish on every approach."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'Tools'))
from check_playtest import inspect_lushi


class RoadTests(unittest.TestCase):
    def test_material_and_overlay(self):
        sizes = (157, 59, 59, 787, 97, 97, 192, 97, 97, 192)
        log = ''.join(f'JC_LUSHI_ROAD strip={i} count={n} material=M_LushiRoad collision=0\n'
                      for i, n in enumerate(sizes))
        log += 'JC_QINGJIE strips=10 slabs=1834 triangles=73360\nJC_TEMPLE_WALK pieces=4291\n'
        old = log.replace('M_LushiRoad', 'M_QingjieRoad')
        inspect_lushi('two visits', log*2)
        inspect_lushi('control', old, False)
        for bad in (old, log.replace('collision=0', 'collision=1', 1),
                    log.replace('count=787', 'count=786'), log.replace('strip=7', 'strip=8'),
                    log.replace('M_LushiRoad', 'M_QingjieRoad', 1), log+'-JinCiOldLushi'):
            with self.assertRaises(ValueError):
                inspect_lushi('bad second visit', log+bad)

    def test_cook(self):
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Lushi")',
                      (ROOT/'Config/DefaultGame.ini').read_text().splitlines())
        self.assertTrue((ROOT/'Content/Lushi/M_LushiRoad.uasset').is_file())
        self.assertIn('/Game/Lushi/M_LushiRoad.M_LushiRoad',
                      (ROOT/'Source/JinCi/GardenEdition.h').read_text())

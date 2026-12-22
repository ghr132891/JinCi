"""Return from either side court with the ring transfer available only at the goal."""
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'Tools'))
from check_playtest import inspect_guihuan


class WalkTiers(unittest.TestCase):
    start = 'JC_YANYING groups=2 instances=9\nJC_TEMPLE_WALK pieces=4303 supports=136 ready=1\n'
    models = ''.join(f'JC_GUIHUAN mesh=SM_Guihuan{name} pieces={n} slots=6 collision=0 shadow=0\n'
                     for name, n in (('Roof', 8), ('Lights', 8), ('North', 3), ('South', 7)))

    def test_reload_and_control(self):
        inspect_guihuan('return', (self.start+self.models)*3)
        inspect_guihuan('old', '-JinCiOldGuihuan\n'+self.start, False)

    def test_fallback_or_missing_group(self):
        for bad in ('', self.models.replace('GuihuanRoof', 'XianDian_Roof'),
                    self.models.replace('collision=0', 'collision=1'), self.models.replace('slots=6', 'slots=5'),
                    self.models.replace('shadow=0', 'shadow=1'), self.models+'-JinCiOldGuihuan',
                    self.models.replace('pieces=3', 'pieces=7'), self.models+self.models):
            with self.assertRaises(ValueError):
                inspect_guihuan('bad', self.start+bad)
        with self.assertRaises(ValueError):
            inspect_guihuan('shadow', self.start.replace('instances=9', 'instances=8')+self.models)

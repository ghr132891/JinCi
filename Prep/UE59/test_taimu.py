from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'Tools'))
from check_playtest import inspect_taimu


class SideCourtyards(unittest.TestCase):
    def test_assets(self):
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Taimu")',
                      (ROOT/'Config/DefaultGame.ini').read_text())
        for label in ('Stele', 'Arch'):
            mesh = ROOT/'Content/Taimu'/f'SM_Taimu{label}.uasset'
            self.assertEqual(mesh.read_bytes()[:4], bytes.fromhex('c1832a9e'))

    def test_live_mesh(self):
        ok = ('JC_TEMPLE_WALK pieces=4291\n'
              'JC_TAIMU mesh=SM_TaimuStele pieces=4 slots=5 lods=3 collision=0 shadow=1\n'
              'JC_TAIMU mesh=SM_TaimuArch pieces=1 slots=7 lods=3 collision=0 shadow=1\n')
        inspect_taimu('rebuild', ok*2)
        old = ok.replace('SM_Taimu', 'SM_').replace('lods=3', 'lods=1')
        inspect_taimu('prior', '-JinCiOldTaimu '+old, active=False)
        for bad in (old, ok.replace('pieces=4','pieces=1'), ok.replace('slots=7','slots=5'),
                    ok.replace('shadow=1','shadow=0'), ok.replace('collision=0','collision=2'),
                    ok.replace('lods=3','lods=1'), ok+'-JinCiOldTaimu'):
            with self.assertRaises(ValueError):
                inspect_taimu('bad', bad)

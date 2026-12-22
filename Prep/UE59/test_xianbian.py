"""Validate the three approach inscriptions across a return to the walk."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'Tools'))
from check_playtest import inspect_xianbian


class HallBoard(unittest.TestCase):
    sites = ('JC_YUNBIAN mesh=SM_YunbianGate x=-29702 z=519 slots=2 collision=0 shadow=1\n'
             'JC_YUNBIAN mesh=SM_YunbianStage x=-19370 z=587 slots=2 collision=0 shadow=1\n')
    board = 'JC_XIANBIAN mesh=SM_Xianbian x=-6932 z=519 slots=2 collision=0 shadow=1\n'
    walk = 'JC_TEMPLE_WALK pieces=4291 supports=136 ready=1\n'

    def test_builds(self):
        inspect_xianbian('revisit', (self.sites+self.board+self.walk)*2)
        inspect_xianbian('old', '-JinCiOldXianbian\n'+self.sites+self.walk.replace('4291', '4303'), False)

    def test_incomplete_or_unsafe(self):
        normal = self.sites+self.board+self.walk
        for bad in (self.sites+self.walk, self.board+self.walk, normal+self.board,
                    normal.replace('4291', '4303'), normal.replace('-6932', '-6930'),
                    normal.replace('slots=2', 'slots=1'), normal.replace('shadow=1', 'shadow=0'),
                    normal.replace('collision=0', 'collision=1'), normal+'-JinCiOldXianbian'):
            with self.assertRaises(ValueError):
                inspect_xianbian('bad', normal+bad)

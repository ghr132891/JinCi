from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'Tools'))
from check_playtest import inspect_jinglang


class Theatre(unittest.TestCase):
    def test_binding(self):
        walk = 'JC_TEMPLE_WALK pieces=4291 supports=136 ready=1\n'
        eaves = 'JC_JINGLANG mesh=SM_JinglangEaves pieces=1 slots=6 collision=0 shadow=0\n'
        gallery = 'JC_JINGLANG mesh=SM_JinglangGallery pieces=4 slots=7 collision=0 shadow=1\n'
        ok = walk+eaves+gallery
        inspect_jinglang('visit', ok*2)
        inspect_jinglang('control', '-JinCiOldJinglang '+walk, False)
        for bad in (walk, walk+gallery, ok+eaves, ok.replace('slots=7', 'slots=6'),
                    ok.replace('shadow=0', 'shadow=1'), ok.replace('pieces=4 ', 'pieces=3 '),
                    ok.replace('collision=0', 'collision=1'), ok+'-JinCiOldJinglang'):
            with self.assertRaises(ValueError):
                inspect_jinglang('broken', ok+bad)

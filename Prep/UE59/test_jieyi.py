"""Generated bed, stair coordinates and fallback checks without starting UE."""
from pathlib import Path
import math
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'Tools'))
import check_playtest
import chihen
import gongying
import jieyi
import nizong


class Jieyi(unittest.TestCase):
    def test_preserves_bridge_and_shoes(self):
        folder = ROOT / 'Content/Gongying'
        prior = (folder / 'M_ChihenBed.uasset').read_bytes()
        new = (folder / 'M_JieyiBed.uasset').read_bytes()
        for part in (jieyi.glint, jieyi.bank):
            self.assertNotIn(part.encode(), prior)
            self.assertEqual(new.count(part.encode()), 1)
        for part in (chihen.bank, chihen.glint, nizong.contact):
            self.assertEqual(new.count(part.encode()), 1)
        reflection = new.replace(jieyi.glint.encode(), b'').replace(chihen.glint.encode(), b'')
        self.assertIn(gongying.reflection.encode(), reflection)
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Gongying")',
                      (ROOT / 'Config/DefaultGame.ini').read_text().splitlines())

    def test_octagonal_shoes_and_cell_edges(self):
        self.assertAlmostEqual(34 * math.cos(math.pi / 8), 31.4119, places=4)
        self.assertIn('radial-31.4119', jieyi.bank)
        supports = (ROOT / 'Source/JinCi/Jiechu.h').read_text()
        self.assertIn('Axis=1000., Offset=98.', supports)
        self.assertIn('First=570., Middle=1450., Last=2330.', supports)
        self.assertIn('P.x<1000. ? 902. : 1098.', jieyi.domain)
        self.assertIn('P.y<1010. ? 570. : P.y<1890. ? 1450. : 2330.', jieyi.domain)
        # Each foot's support is strictly smaller than the distance to
        # the nearest branch seam, including the top of the wet lip.
        for x in (902, 1098):
            for y in (570, 1450, 2330):
                for distance in (abs(x - 1000), abs(y - 1010), abs(y - 1890)):
                    self.assertGreater(distance * distance, 9216)
        self.assertIn('jyDist2<9216.', jieyi.bank)
        self.assertIn('jyDist2<9216.', jieyi.glint)

    def test_material_must_match(self):
        good = 'JC_JIEYI bed=M_JieyiBed\nJC_ZEMAI bed=M_JieyiBed top=-700.0 walkable=1 bound=1\n'
        check_playtest.inspect_zemai('stair', good, arch=True, tracks=True)
        for bad in (good.replace('bound=1', 'bound=0'), 'JC_CHIHEN bed=M_ChihenBed\n' + good,
                    '-JinCiOldJieyi\n' + good, good.replace('M_JieyiBed', 'M_ChihenBed'),
                    good.replace('JC_JIEYI bed=M_JieyiBed', 'JC_JIEYI bed=None')):
            with self.assertRaises(ValueError):
                check_playtest.inspect_zemai('stair', bad, arch=True, tracks=True)

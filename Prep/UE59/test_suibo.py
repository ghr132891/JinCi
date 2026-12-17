"""Guard the material handoff and measured stem geometry without launching UE."""
from pathlib import Path
import math
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"Tools"))
import check_playtest as qa
import suibo_rays as rays


class SuiboTest(unittest.TestCase):
    def test_reflection_coverage(self):
        # The early-out sphere must contain both endpoints including wind
        # displacement, cap width and the material's maximum feather radius.
        self.assertEqual(len(rays.STALKS),9)
        self.assertEqual(sum(side for _,_,side in rays.STALKS),3)
        for root,tip,side in rays.STALKS:
            # A vertical stem and sideways wind are not collinear. Bound XY
            # and Z independently before combining their lengths. The moving
            # centreline is affine in f, so its farthest point is an endpoint.
            xy=math.dist(root[:2],tip[:2])
            z=tip[2]-root[2]
            gust=.92*(1.45*1.32+.51)*math.hypot(1.,.63)
            cap=math.hypot(.59*xy+1.19*gust,.59*z+1.19*.193)
            reach=max(.6*math.dist(root,tip),cap)+1.83+1.62
            self.assertLess(reach,46.)
            self.assertLess(root[2],3603.2)
            self.assertGreater(tip[2],3603.2)
            for x,y,z in (root,tip):
                self.assertLess(abs(x+12650),1805-21.5)
                self.assertLess(abs(y-3970),785-21.5)

    def test_drift(self):
        def point(p):
            return ','.join(f'{v:.4f}' for v in p)
        lines=[f'JC_SEED_STALK root={point(a)} collar={point(b)} side={side}\n'
               for a,b,side in rays.STALKS]
        log=''.join(lines)
        rays.verify_stalks(log)
        for bad in (log+lines[0],log[len(lines[0]):],log.replace('side=1','side=0'),
                    log.replace('3598.5000','3599.0000')):
            with self.assertRaises(ValueError):
                rays.verify_stalks(bad)

    def test_north_water(self):
        log="JC_TEMPLE_WALK pieces=4419\nJC_XINGYING pond=1 material=M_SuiboWater\n"
        qa.inspect_xingying("north",log,suibo=True)
        for bad in (log.replace('Suibo','Lianmai'),log.replace('pond=1','pond=2'),
                    log.splitlines()[0]):
            with self.assertRaises(ValueError):
                qa.inspect_xingying("north",bad,suibo=True)
        self.assertTrue((ROOT/'Content/Xingying/M_SuiboWater.uasset').is_file())

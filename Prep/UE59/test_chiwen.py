import ast
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'Tools'))
from check_playtest import inspect_chiwen, inspect_shixia


class LongPools(unittest.TestCase):
    def test_west_roots_and_cook(self):
        root = Path(__file__).resolve().parents[2]
        graph = ast.parse((root/'Tools/puze_water.py').read_text())
        beds, = [ast.literal_eval(n.value) for n in graph.body if isinstance(n, ast.Assign)
                 and isinstance(n.targets[0], ast.Name) and n.targets[0].id == 'ROOTS']
        self.assertEqual(set(beds), {(s,b) for s in (-1,1) for b in (-1,1)})
        for (side,bank), group in beds.items():
            self.assertEqual(len(group), 7 if side < 0 else 4)
            for x,y,height in group:
                self.assertTrue(21.5 < x < 810 and 68 < bank*y < 305-21.5)
                self.assertTrue(0 < height < 150)
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Puze")',
                      (root/'Config/DefaultGame.ini').read_text().splitlines())
        self.assertTrue((root/'Content/Puze/M_PuzeWater.uasset').is_file())
        self.assertIn('/Game/Puze/M_PuzeWater.M_PuzeWater',
                      (root/'Source/JinCi/TempleWalk.cpp').read_text())

    def fixtures(self):
        baseline = ('JC_TEMPLE_WALK pieces=4291 supports=136 ready=1\n'
                    'JC_XINGYING pond=1 material=M_YeyingWater\n'
                    'JC_QUANYI gauges=3 others=6 material=M_LianyaoWater\n'
                    'JC_QIUYING pools=9 profile=1281x3 material=M_QiuyingWater\n')
        pools = ''.join(f'JC_CHIWEN x={x} y={y*s} size={size} material=M_ChiwenWater collision=0\n'
                        for x, y, size in ((-12650,1110,'4410x845'),(-22600,1020,'2780x610'))
                        for s in (-1,1))
        return baseline, pools

    def test_profile_binding(self):
        baseline, pools = self.fixtures()
        ok = baseline+pools
        inspect_chiwen('control', '-JinCiOldChiwen '+baseline, False)
        inspect_chiwen('return', ok*2)
        for bad in (baseline, ok+pools, ok.replace('y=-1020', 'y=1020'), ok.replace('1110','3970'),
                    ok.replace('1281x3', '1281x2'), ok.replace('M_YeyingWater', 'M_ChiwenWater'),
                    ok.replace('collision=0', 'collision=3'), ok+'-JinCiOldChiwen'):
            with self.assertRaises(ValueError):
                inspect_chiwen('bad', ok+bad)

    def test_coping_binding(self):
        summary = self.fixtures()[0]+'JC_XILI pools=9 stones=714 triangles=39984 bank=M_XiliBank\n'
        east = ''.join(f'JC_SHIXIA y={y} stones=100 vertices=3300 triangles=5600 material=M_ShixiaBank\n'
                       for y in (-1110, 1110))
        inspect_shixia('control', '-JinCiOldShixia '+summary, active=False)
        inspect_shixia('reloaded', (east+summary)*2)
        for bad in ('', east*2, east.replace('-1110', '1110'), east.replace('3300', '3299'),
                    east.replace('5600', '5610'), east.replace('M_ShixiaBank', 'M_XiliBank'),
                    east+'-JinCiOldShixia'):
            with self.assertRaises(ValueError):
                inspect_shixia('bad', summary+bad)

    def test_east_shallows(self):
        summary, pools = self.fixtures()
        summary += 'JC_QUANTING_LILIES count=45 mesh=SM_QuantingLily collision=0\n'
        offsets = (-913., -655., -55., 204., 911.)
        summary += ''.join(f'JC_LIANQU x={x} y={y*s} id={i} dx={offset} dy=48.0 scale=0.96 match=1\n'
                           for x, y in ((-12650,1110),(-22600,1020)) for s in (-1,1)
                           for i, offset in enumerate(offsets))
        old = summary+pools.replace('M_ChiwenWater', 'M_LianquWater')
        new = old.replace('4410x845 material=M_LianquWater', '4410x845 material=M_HananWater')
        inspect_chiwen('control', old, grouped=True)
        inspect_chiwen('both', new*2, grouped=True, shelf=True)
        wet = new.replace('M_HananWater', 'M_TanwenWater')
        inspect_chiwen('waterline', wet*2, grouped=True, shelf=True, tanwen=True)
        west = wet.replace('M_LianquWater', 'M_PuzeWater')
        opts = dict(grouped=True, shelf=True, tanwen=True, puze=True)
        inspect_chiwen('west', west*2, **opts)
        for bad in (wet, west.replace('M_PuzeWater','M_LianquWater',1),
                    west.replace('M_TanwenWater','M_PuzeWater'), west+'-JinCiOldPuze'):
            with self.assertRaises(ValueError):
                inspect_chiwen('bad west',bad,**opts)
        for bad in (new, wet.replace('M_TanwenWater', 'M_HananWater', 1),
                    wet.replace('M_LianquWater', 'M_TanwenWater'), wet+'-JinCiOldTanwen'):
            with self.assertRaises(ValueError):
                inspect_chiwen('mismatch', bad, grouped=True, shelf=True, tanwen=True)
        for bad in (old, new.replace('M_LianquWater', 'M_HananWater'),
                    new.replace('M_HananWater', 'M_LianquWater', 1),
                    new+'-JinCiOldHanan', new.replace('match=1', 'match=0', 1)):
            with self.assertRaises(ValueError):
                inspect_chiwen('bad', bad, grouped=True, shelf=True)

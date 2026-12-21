"""Match both authored shader blocks to the asset and the lesson's actual geometry."""
import ast
from pathlib import Path
import unittest


ROOT=Path(__file__).resolve().parents[2]


class GuanquanTest(unittest.TestCase):
    def test_material(self):
        graph=ast.parse((ROOT/'Tools/guanquan_water.py').read_text())
        asset=(ROOT/'Content/Liangquan/M_LiangquanWater_Guanquan.uasset').read_bytes()
        for name in ('inside','colour'):
            code,=[ast.literal_eval(n.value) for n in graph.body if isinstance(n,ast.Assign)
                   and isinstance(n.targets[0],ast.Name) and n.targets[0].id==name]
            self.assertEqual(asset.count(code.encode()),1)
        self.assertIn(b'T_Limestone_C',asset)
        self.assertIn(b'T_Court',asset)

    def test_bowls(self):
        shader=(ROOT/'Tools/guanquan_water.py').read_text()
        flow=(ROOT/'Source/JinCi/MeasureFlow.cpp').read_text()
        for geometry in ('Table(-16100,-5934,3697)','Pool(-97.,57.,1.447','Pool(97.,0.,1.22'):
            self.assertIn(geometry,flow)
        for part in ('-16100.,-5934.,3697.','1.22 : 1.447','97. : -97.','0. : 57.',
                     '16.+min(24.,probe.z-29.)','probe.z-53.','Jet>.5'):
            self.assertIn(part,shader)
        self.assertIn('JinCiOldGuanquan',flow)
        self.assertIn('Shaped ? 0.f : 1.f',flow)
        self.assertIn('/Game/Liangquan/M_LiangquanWater.M_LiangquanWater',flow)


if __name__=='__main__':
    unittest.main()

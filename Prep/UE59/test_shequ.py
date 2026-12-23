"""Check the actual shader variants and ensure all are included in cook."""
import ast
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]


class FordMaterial(unittest.TestCase):
    def test_cooked_pair(self):
        graph=ast.parse((ROOT/'Tools/shequ_import.py').read_text())
        wake,=[ast.literal_eval(n.value) for n in graph.body if isinstance(n,ast.Assign)
               and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='wake']
        config=(ROOT/'Config/DefaultGame.ini').read_text().splitlines()
        runtime=(ROOT/'Source/JinCi/TempleWalk.cpp').read_text()
        for folder,name in [('Piaoxing','M_ShequFanWater'),('Chengli','M_ShequWater'),('Mohui','M_MohuiWater'),
                            ('Quchi','M_QuchiWater'),('Yingqu','M_YingquWater'),
                            ('Huiguang','M_HuiguangWater')]:
            package=(ROOT/'Content'/folder/(name+'.uasset')).read_bytes()
            for item in (wake,'slope+=Ford.xy','Ford.z+reflected','StepA','StepB','StepC','BootL','BootR'):
                self.assertIn(item.encode(),package)
            if folder=='Huiguang':
                for marker in ('float visibleFord=', 'deepColour', 'glints+shine', 'float fork=', 'Ink*.86'):
                    self.assertIn(marker.encode(),package)
            if folder=='Yingqu':
                for marker in ('float returnSlope=','float plume=','glints+glimmer','float contact=.56'):
                    self.assertIn(marker.encode(),package)
            if folder=='Quchi':
                for marker in ('slope+=central','float plume=','glints+glimmer','float contact=.56'):
                    self.assertIn(marker.encode(),package)
            self.assertIn(f'/Game/{folder}/{name}.{name}',runtime)
            self.assertIn(f'+DirectoriesToAlwaysCook=(Path="/Game/{folder}")',config)

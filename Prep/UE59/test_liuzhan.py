"""Keep the cup shader, source profile and cooked content in sync."""
import ast
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]


class Liuzhan(unittest.TestCase):
    def test_bowl_material(self):
        source=ast.parse((ROOT/'Tools/liuzhan_import.py').read_text())
        material=(ROOT/'Content/Pujing/M_Liuzhan.uasset').read_bytes()
        for name in ('move','colour'):
            node,=[line for line in source.body if isinstance(line,ast.Assign)
                   and line.targets[0].id==name]
            self.assertEqual(material.count(ast.literal_eval(node.value).encode()),1)
        self.assertIn('Path="/Game/Pujing"',(ROOT/'Config/DefaultGame.ini').read_text())
        self.assertNotIn(b'M_Liuzhan',(ROOT/'Content/Grotto/SM_Cup.uasset').read_bytes())

    def test_authored_profile(self):
        # Ingredients assumed by the WPO offset and the two volume frusta.
        mesh=(ROOT/'Tools/grotto.py').read_text().split("joint('Cup',(0,0,0))")[1].split('# Lantern')[0]
        self.assertIn('(69,40,40),(53,36,36),(29,16,16)',mesh)
        self.assertIn("band(0,0,66,40.3,40.3,1.5,jade,'Lacquer'",mesh)
        self.assertEqual(mesh.count('wire(67,'),3)
        self.assertIn('petal(39,50)',mesh)


if __name__=='__main__':
    unittest.main()

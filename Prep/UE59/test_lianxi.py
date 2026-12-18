"""Check the waterline against the Blender source without importing bpy."""
import ast
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'Tools'))
import lianxi_water as surface


class Lianxi(unittest.TestCase):
    def test_leaf_frames(self):
        tree=ast.parse((ROOT/'Tools/quanting_lily.py').read_text())
        def value(block,name):
            expr,=[n.value for n in block.body if isinstance(n,ast.Assign)
                   and isinstance(n.targets[0],ast.Name) and n.targets[0].id==name]
            return ast.literal_eval(expr.value if isinstance(expr,ast.Subscript) else expr)
        pad,=[f for f in tree.body if isinstance(f,ast.FunctionDef) and f.name=='pad']
        expected=tuple((*p,a,g) for p,a,g in zip(value(tree,'PADS'),value(pad,'turn'),value(pad,'gap')))
        self.assertEqual(expected,surface.PADS)
        self.assertEqual(value(tree,'BUD'),(5,20))

    def test_saved_material(self):
        new=(ROOT/'Content/Lianxi/M_LianxiWater.uasset').read_bytes()
        source=(ROOT/'Content/Quanyi/M_QuanyiWater.uasset').read_bytes()
        for piece in (surface.outline,surface.meniscus,surface.rim,surface.stalk):
            self.assertEqual(new.count(piece.strip().encode()),1)
            self.assertNotIn(piece.strip().encode(),source)
        self.assertEqual(new.count(surface.contact.encode()),2)
        self.assertNotIn(b'float shelter=',new)
        self.assertNotIn(b'float lily=min(length(plant)-9.',new)
        self.assertIn(b'float lily=min(length(plant)-9.',source)

"""Check the packaged fish pond material against its authoring graph."""
import ast
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]


class FishPondEdge(unittest.TestCase):
    def test_film(self):
        package=(ROOT/'Content/Yingbo/M_FenshuiEdge.uasset').read_bytes()
        graph=ast.parse((ROOT/'Tools/fenshui_import.py').read_text())
        code=next(ast.literal_eval(node.value) for node in graph.body
                  if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name)
                  and node.targets[0].id=='source')
        self.assertIn(code.encode(),package)
        runtime=(ROOT/'Source/JinCi/Feimo.cpp').read_text()
        for name in ('Keel','Flow',*(f'Trace{i}' for i in range(5))):
            self.assertIn(name.encode(),package)
            self.assertIn(f'TEXT("{name}")',runtime)
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Yingbo")',
                      (ROOT/'Config/DefaultGame.ini').read_text().splitlines())
        self.assertIn('/Game/Yingbo/M_FenshuiEdge.M_FenshuiEdge',runtime)

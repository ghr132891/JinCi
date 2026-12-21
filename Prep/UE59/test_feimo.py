"""Check that the cook includes the isolated spray graph and its exact source."""
import ast
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]


class FeimoMaterial(unittest.TestCase):
    def test_saved_graph(self):
        graph=ast.parse((ROOT/'Tools/feimo_import.py').read_text())
        source,=[ast.literal_eval(node.value) for node in graph.body if isinstance(node,ast.Assign)
                 and isinstance(node.targets[0],ast.Name) and node.targets[0].id=='source']
        self.assertIn(source.encode(),(ROOT/'Content/Yingbo/M_FeimoSplash.uasset').read_bytes())
        for label in ('Pool','Wake'):
            self.assertNotIn(source.encode(),(ROOT/f'Content/Yingbo/M_Yingbo{label}.uasset').read_bytes())

    def test_runtime_path(self):
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Yingbo")',
                      (ROOT/'Config/DefaultGame.ini').read_text().splitlines())
        self.assertIn('/Game/Yingbo/M_FeimoSplash.M_FeimoSplash',
                      (ROOT/'Source/JinCi/Feimo.cpp').read_text())

"""Check that the cooked deck matches its graph and keeps Yurun independent."""
import ast
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]


class DeckFilm(unittest.TestCase):
    def test_separate_graphs(self):
        module = ast.parse((ROOT / "Tools/yurun_import.py").read_text())
        blocks = {node.targets[0].id: ast.literal_eval(node.value)
                  for node in module.body if isinstance(node, ast.Assign)
                  and isinstance(node.targets[0], ast.Name) and isinstance(node.value, ast.Constant)}
        new = (ROOT / "Content/Jilu/M_JiluStone.uasset").read_bytes()
        old = (ROOT / "Content/Yurun/M_YurunStone.uasset").read_bytes()
        for name in ("reservoir", "reflection"):
            self.assertIn(blocks[name].encode(), new)
            self.assertNotIn(blocks[name].encode(), old)
        # The custom node receives RGB. Alpha requires a separate pin.
        self.assertNotRegex(blocks["reservoir"], r"(?:Grain|Macro)\.[rgba]*a")
        for mat in (new, old):
            self.assertIn(b"Waterline", mat)
            self.assertIn(b"float2 size=float2(150.,100.);", mat)

    def test_cook_and_binding(self):
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Jilu")',
                      (ROOT / "Config/DefaultGame.ini").read_text().splitlines())
        self.assertIn("/Game/Jilu/M_JiluStone.M_JiluStone",
                      (ROOT / "Source/JinCi/Court.cpp").read_text())

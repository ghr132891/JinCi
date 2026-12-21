"""Offline cross-checks for the separately cooked south court canopy."""
import ast
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]


class QuanbaiMaterial(unittest.TestCase):
    def test_rind_mask_is_shared_without_changing_either_original(self):
        tree = ast.parse((ROOT / "Tools/toulin_bark.py").read_text())
        code, = [ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == "mask" for t in n.targets)]
        self.assertIn("#if SHADOW_DEPTH_SHADER", code)
        for folder, old, new in (("Baiyin", "BaiyinRind", "RangbaiRind"),
                                 ("Baigu", "BaiguBark", "ToulinBark")):
            root = ROOT / "Content" / folder
            for marker in (code.encode(), b"SightTarget"):
                self.assertIn(marker, (root / f"M_{new}.uasset").read_bytes())
                self.assertNotIn(marker, (root / f"M_{old}.uasset").read_bytes())
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Baiyin")',
                      (ROOT / "Config/DefaultGame.ini").read_text().splitlines())

    def test_sight_mask_is_in_installed_material_only(self):
        tree = ast.parse((ROOT / "Tools/quanbai_grove.py").read_text())
        code, = [ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == "sight" for t in n.targets)]
        base = (ROOT / "Content/Linting/M_LintingGrove.uasset").read_bytes()
        south = (ROOT / "Content/Linting/M_QuanbaiGrove.uasset").read_bytes()
        self.assertIn("#if SHADOW_DEPTH_SHADER", code)
        for marker in (b"SightTarget", code.encode()):
            self.assertIn(marker, south)
            self.assertNotIn(marker, base)

    def test_runtime_path_is_cooked(self):
        settings = (ROOT / "Config/DefaultGame.ini").read_text()
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Linting")', settings.splitlines())
        runtime = (ROOT / "Source/JinCi/GardenLife.cpp").read_text()
        self.assertIn('/Game/Linting/M_QuanbaiGrove.M_QuanbaiGrove', runtime)
        self.assertIn('SetVectorParameterValue(TEXT("SightTarget")', runtime)

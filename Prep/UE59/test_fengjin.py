"""Check the extension of the original wind-eye material and its cook path."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]


class WindFinish(unittest.TestCase):
    def test_separate_asset(self):
        folder = ROOT / 'Content/Fengsui'
        original = (folder / 'M_Fengsui.uasset').read_bytes()
        current = (folder / 'M_Fengjin.uasset').read_bytes()
        for key in (b'LiftReady', b'(UV.y*2.-1.)*Delta.x', b'Ready*signal', b'trim*knot*coverage'):
            self.assertIn(key, current)
            self.assertNotIn(key, original)
        for graph in (original, current):
            self.assertIn(b'wave=sin(phase)', graph)
            self.assertIn(b'float cycle=frac(Data.x', graph)

    def test_west_silk(self):
        folder = ROOT / 'Content/Fengsui'
        source = (folder / 'M_Fengjin.uasset').read_bytes()
        sibling = (folder / 'M_Rangfeng.uasset').read_bytes()
        for key in (b'WindTarget',b'Kind<.53 || Kind>.69',b'SHADOW_DEPTH_SHADER',b'float shoulder='):
            self.assertTrue(key in sibling and key not in source,key)
        for key in (b'LiftReady',b'(UV.y*2.-1.)*Delta.x',b'Ready*signal',b'trim*knot*coverage',
                    b'wave=sin(phase)',b'float cycle=frac(Data.x'):
            self.assertTrue(key in sibling and key in source,key)
        bindings = (ROOT / 'Source/JinCi/Fengsui.cpp').read_text()
        self.assertIn('/Game/Fengsui/M_Rangfeng.M_Rangfeng',bindings)
        self.assertIn('Socket && JinCiGarden::Variant().Rangfeng',bindings)

    def test_binding(self):
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Fengsui")',
                      (ROOT / 'Config/DefaultGame.ini').read_text().splitlines())
        bindings = (ROOT / 'Source/JinCi/Fengsui.cpp').read_text()
        self.assertIn('/Game/Fengsui/M_Fengjin.M_Fengjin', bindings)
        self.assertIn('/Game/Fengsui/M_Fengsui.M_Fengsui', bindings)

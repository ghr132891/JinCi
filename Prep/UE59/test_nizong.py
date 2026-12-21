"""Wet stone and exposed silt share foot contacts but dry at different rates."""
import ast
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'Tools'))
import gongying
import nizong


class NizongTest(unittest.TestCase):
    def test_new_graph_and_legacy_fallback(self):
        old=(ROOT/'Content/Gongying/M_GongyingBed.uasset').read_bytes()
        bed=(ROOT/'Content/Gongying/M_NizongBed.uasset').read_bytes()
        for packed in (old, bed):
            self.assertIn(gongying.reflection.encode(),packed)
            self.assertIn(b'T_Qianhen',packed)
            self.assertIn(b'Waterline',packed)
        self.assertIn(nizong.contact.encode(),bed)
        self.assertNotIn(nizong.contact.encode(),old)
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Gongying")',
                      (ROOT/'Config/DefaultGame.ini').read_text().splitlines())

    def test_stamp_count_and_runtime_parameters(self):
        runtime=(ROOT/'Source/JinCi/Court.cpp').read_text()
        header=(ROOT/'Source/JinCi/SiltTrail.h').read_text()
        bed=(ROOT/'Content/Gongying/M_NizongBed.uasset').read_bytes()
        self.assertIn(f'Count={len(nizong.names)};',header)
        self.assertIn(f'marks[{len(nizong.names)}]',nizong.contact)
        for name in (*nizong.names,'SiltWindow'):
            self.assertIn(f'TEXT("{name}")',runtime)
            self.assertIn(name.encode(),bed)
        self.assertIn('smoothstep(.44,1.48,age)',nizong.contact)
        self.assertIn('float Lifetime=1.48f',header)
        self.assertIn('(M.Age+=Dt)>=Lifetime',header)
        self.assertIn('Trail.Tick(Dt);',runtime)

    def test_wet_stone_material(self):
        script=ast.parse((ROOT/'Tools/shiyin_import.py').read_text())
        film=next(ast.literal_eval(n.value) for n in script.body if isinstance(n,ast.Assign)
                  and getattr(n.targets[0],'id',None)=='film')
        self.assertIn(film.encode(),(ROOT/'Content/Yingbo/M_ShiyinStep.uasset').read_bytes())
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Yingbo")',
                      (ROOT/'Config/DefaultGame.ini').read_text().splitlines())
        self.assertIn('/Game/Yingbo/M_ShiyinStep.M_ShiyinStep',
                      (ROOT/'Source/JinCi/Shiyin.cpp').read_text())

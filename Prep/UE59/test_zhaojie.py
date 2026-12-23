"""Verify authoring, cooked directory and the stand-alone stair graphs."""
import ast
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]


def code(module,name):
    tree=ast.parse((ROOT/f'Tools/{module}_import.py').read_text())
    return next(ast.literal_eval(n.value).encode() for n in tree.body
                if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id==name)


class StairLight(unittest.TestCase):
    def test_jielan(self):
        old=(ROOT/'Content/Jierong/M_HuitanSteps_Jierong.uasset').read_bytes()
        mat=(ROOT/'Content/Jielan/M_HuitanSteps_Jielan.uasset').read_bytes()
        for key in (b'ceil(P.z/30.)', b'float meniscus=', b'min(tread,1.-tread)',
                    b'float relief=lerp(.47', b'float bevel=facet*', b'float3 detail=beam*pool', b'float3 fleck='):
            self.assertIn(key,mat)
            self.assertNotIn(key,old)
        for key in (b'float join=smoothstep(.5,span,edge);', b'PixelDepth', b'DepthFade',
                    code('qianjie','bend'), b'frac((abs(bed.x)-3000.)/50.)'):
            self.assertIn(key,mat)
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Jielan")',
                      (ROOT/'Config/DefaultGame.ini').read_text().splitlines())
        self.assertIn('/Game/Jielan/M_HuitanSteps_Jielan.M_HuitanSteps_Jielan',
                      (ROOT/'Source/JinCi/Court.cpp').read_text())

    def test_mouth_transition(self):
        old=(ROOT/'Content/Yingbo/M_HuitanSteps_Zhaojie.uasset').read_bytes()
        mat=(ROOT/'Content/Jierong/M_HuitanSteps_Jierong.uasset').read_bytes()
        span=b'float span=36.+86.*smoothstep(30.,123.,P.z);'
        self.assertIn(span,mat)
        self.assertNotIn(span,old)
        self.assertIn(b'float join=smoothstep(.5,span,edge);',mat)
        self.assertNotIn(code('zhaojie','opacity'),mat)
        for part in (code('zhaojie','scatter'),code('qianjie','bend'),b'DepthFade',b'PixelDepth'):
            self.assertIn(part,mat)
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Jierong")',
                      (ROOT/'Config/DefaultGame.ini').read_text().splitlines())
        self.assertIn('/Game/Jierong/M_HuitanSteps_Jierong.M_HuitanSteps_Jierong',
                      (ROOT/'Source/JinCi/Court.cpp').read_text())

    def test_depth_material(self):
        old=(ROOT/'Content/Huitan/M_HuitanSteps.uasset').read_bytes()
        mat=(ROOT/'Content/Yingbo/M_HuitanSteps_Zhaojie.uasset').read_bytes()
        for tag in ('opacity','scatter'):
            self.assertIn(code('qianjie',tag),old)
            self.assertNotIn(code('zhaojie',tag),old)
            self.assertIn(code('zhaojie',tag),mat)
        for tag in (b'CameraPositionWS',b'PixelDepth',b'DepthFade',code('qianjie','bend')):
            self.assertIn(tag,mat)
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Yingbo")',
                      (ROOT/'Config/DefaultGame.ini').read_text().splitlines())
        self.assertIn('/Game/Yingbo/M_HuitanSteps_Zhaojie.M_HuitanSteps_Zhaojie',
                      (ROOT/'Source/JinCi/Court.cpp').read_text())

"""Check the B2 material and the geometric assumptions behind its local reflection."""
import ast
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]


class Yinqu(unittest.TestCase):
    def test_material_matches_source(self):
        source=ast.parse((ROOT/'Tools/yinqu_water.py').read_text())
        asset=(ROOT/'Content/Pujing/M_YinquWater.uasset').read_bytes()
        for name in ('normal','bed','reflection'):
            node,=[line for line in source.body if isinstance(line,ast.Assign)
                   and line.targets[0].id==name]
            self.assertEqual(asset.count(ast.literal_eval(node.value).encode()),1,name)
        self.assertIn(b'/Game/Courtyard/Textures/T_Spring_N',asset)
        self.assertNotIn(b'/Game/Detail/Textures/T_Court',asset)
        self.assertIn('Path="/Game/Pujing"',(ROOT/'Config/DefaultGame.ini').read_text())

    def test_footsteps_share_the_existing_normal(self):
        source=ast.parse((ROOT/'Tools/yinqu_water.py').read_text())
        nodes={line.targets[0].id:line.value for line in source.body if isinstance(line,ast.Assign)}
        asset=(ROOT/'Content/Pujing/M_XinglanWater.uasset').read_bytes()
        cpp=(ROOT/'Source/JinCi/WaterPalace.cpp').read_text()
        normal=ast.literal_eval(nodes['normal'])
        response=ast.literal_eval(nodes['response'])
        for code in (response,ast.literal_eval(nodes['bed']),
                     normal.replace('return normalize(',ast.literal_eval(nodes['slope_code'])+'return normalize('),
                     ast.literal_eval(nodes['reflection']).replace(
                         'return (.11','return '+ast.literal_eval(nodes['crest_code'])+'(.11')):
            self.assertEqual(asset.count(code.encode()),1)
        for slot in ast.literal_eval(nodes['strikes']):
            self.assertIn(slot.encode(),asset)
            self.assertIn('TEXT("'+slot+'")',cpp)
        self.assertIn('age<1.16',response)
        self.assertIn('Wave.B+Dt>=1.16f',cpp)

    def test_surges_and_submerged_lamps(self):
        source=ast.parse((ROOT/'Tools/yinqu_water.py').read_text())
        nodes={line.targets[0].id:line.value for line in source.body if isinstance(line,ast.Assign)}
        asset=(ROOT/'Content/Pujing/M_JingyiWater.uasset').read_bytes()
        cpp=(ROOT/'Source/JinCi/WaterPalace.cpp').read_text()
        for name in ('compression','pedestal','water_lamps'):
            self.assertEqual(asset.count(ast.literal_eval(nodes[name]).encode()),1,name)
        for name in ('strikes','surges'):
            for slot in ast.literal_eval(nodes[name]):
                self.assertIn(slot.encode(),asset)
                self.assertIn('TEXT("'+slot+'")',cpp)
        self.assertIn('Decor(Seal,O+FVector(540*S,0,0),90,.86)',cpp)
        self.assertIn('Decor(Lantern,O+FVector(540*S,0,80),90,.68)',cpp)
        self.assertIn('Sounds.GallerySurge(2+I,Flow)',cpp)
        self.assertIn('JinCiOldJingyi',cpp)

    def test_gallery_alignment(self):
        # Revisit the reflection proxy if the room or lantern positions change.
        cpp=(ROOT/'Source/JinCi/WaterPalace.cpp').read_text()
        header=(ROOT/'Source/JinCi/WaterPalace.h').read_text()
        shader=(ROOT/'Tools/yinqu_water.py').read_text()
        self.assertIn('Second(0,-5030,-2000)',header)
        self.assertIn('float3(0.,5030.,2000.)',shader)
        self.assertIn('Room(2,1500,1600)',cpp)
        self.assertIn('float2(1500.,1600.)',shader)
        self.assertIn('Lamp(O+FVector(S*720,K*878,20),.82)',cpp)
        self.assertIn('120*Scale',cpp)
        self.assertIn(f'{20+.82*120:.1f}',shader)
        self.assertIn('6-35*Flow',cpp)
        self.assertEqual(cpp.count('Flood->SetMaterial(0,LocalWater)'),1)
        self.assertIn('JinCiOldYinqu',cpp)


if __name__=='__main__':
    unittest.main()

"""West reflection, wake alignment and packaging of the paired pool graphs."""
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'Tools'))
import tingzhao
from xiyin_check import shore_event


class Tingzhao(unittest.TestCase):
    def test_strip_station_and_occlusion(self):
        # A blade near the north end of the west bank, above the wall.
        tri = np.array([[[-2990, 2100, 159, 52, 112, 32],
                         [-2990, 2140, 181, 52, 112, 32],
                         [-2990, 2070, 187, 52, 112, 32]]], dtype=np.float32)
        original = np.zeros((1024, 2048, 4), np.uint8)
        visible = tingzhao.project(tri, original)
        y, x = np.where(visible[:, :, 3] > 0)
        self.assertGreater(len(x), 10)
        self.assertTrue(x.min() >= 290 and x.max() < 325 and y.min() >= 555 and y.max() < 568)
        self.assertTrue((visible[y, x, 1] > visible[y, x, 0]).all())
        # The same blade inside the wall should leave the old atlas intact.
        tri[:, :, 2] -= 45
        self.assertTrue(np.array_equal(tingzhao.project(tri, original), original))
        tri[:, :, 0] += 50
        self.assertTrue(tingzhao.project(tri, original).any())
        self.assertFalse(original.any())

    def test_southern_strip(self):
        tri = np.array([[[-2990, -1850, 161, 52, 112, 32],
                         [-2990, -1800, 189, 52, 112, 32],
                         [-2990, -1890, 182, 52, 112, 32]]], dtype='<f4')
        original = np.zeros((1024, 2048, 4), np.uint8)
        result = tingzhao.project(tri, original, south=True)
        y, x = np.where(result[:, :, 3])
        self.assertTrue(len(x) > 10 and 1630 < x.min() < x.max() < 1680)
        self.assertTrue(550 < y.min() < y.max() < 570)
        tri[:, :, 2] -= 47
        self.assertTrue(np.array_equal(tingzhao.project(tri, original, south=True), original))
        with self.assertRaises(ValueError):
            tingzhao.triangles(bytes(11700*72), south=True)

    def test_anbo_and_fallback_assets(self):
        import anbo, xiyi
        config = (ROOT/'Config/DefaultGame.ini').read_text().splitlines()
        bind = (ROOT/'Source/JinCi/Court.cpp').read_text()
        for folder in ('Anbo', 'Xiyi'):
            self.assertEqual(config.count(f'+DirectoriesToAlwaysCook=(Path="/Game/{folder}")'), 1)
            for kind in ('Pool', 'Wake'):
                name = 'M_Yingbo'+kind
                fallback = 'Xiyi' if folder == 'Anbo' else 'Nanlan'
                self.assertLess(bind.index(f'/Game/{folder}/{name}.{name}'),
                                bind.index(f'/Game/{fallback}/{name}.{name}'))
                mat = (ROOT/'Content'/folder/(name+'.uasset')).read_bytes()
                for ref in (b'T_PuzhaoShore', b'T_XilanAshlar', b'T_Spring_N', b'T_YiheContact',
                            b'T_Court', xiyi.diffuse.encode(), xiyi.rim.encode()):
                    self.assertTrue(ref in mat, (folder, kind, ref[:32]))
                for node in (anbo.slope, anbo.rim):
                    self.assertEqual(mat.count(node.encode()), int(folder == 'Anbo'))
                for event in (b'Landing', b'StrideA', b'StrideB', b'StrideC'):
                    self.assertEqual(b'float4 strike='+event+b';' in mat, kind == 'Wake')

    def test_west_stair_reflection(self):
        import biwen
        bind=(ROOT/'Source/JinCi/Court.cpp').read_text()
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Biwen")',
                      (ROOT/'Config/DefaultGame.ini').read_text().splitlines())
        for kind in ('Pool','Wake'):
            name='M_Yingbo'+kind
            self.assertLess(bind.index(f'/Game/Biwen/{name}.{name}'),
                            bind.index(f'/Game/Anbo/{name}.{name}'))
            mat=(ROOT/'Content/Biwen'/(name+'.uasset')).read_bytes()
            for text in (biwen.extent,biwen.ashlar,biwen.slope,biwen.rim):
                self.assertEqual(mat.count(text.encode()),1)
            for token in (b'T_PuzhaoShore',b'T_XilanAshlar',b'T_Spring_N',b'T_YiheContact',b'T_Court'):
                self.assertIn(token,mat)
            for event in (b'Landing',b'StrideA',b'StrideB',b'StrideC'):
                self.assertEqual(b'float4 strike='+event+b';' in mat,kind=='Wake')

    def test_lianying_assets(self):
        import biwen, lianying, yingbo
        from types import SimpleNamespace
        base=SimpleNamespace(arcade=yingbo.arcade,rim=biwen.rim)
        updated=lianying.finish(base)
        self.assertEqual(base.arcade,yingbo.arcade)
        self.assertEqual(base.rim,biwen.rim)
        self.assertEqual(updated.arcade.count('Texture2DSampleLevel('),1)
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Lianying")',
                      (ROOT/'Config/DefaultGame.ini').read_text().splitlines())
        bind=(ROOT/'Source/JinCi/Court.cpp').read_text()
        for kind in ('Pool','Wake'):
            name='M_Yingbo'+kind
            self.assertLess(bind.index(f'/Game/Lianying/{name}.{name}'),
                            bind.index(f'/Game/Biwen/{name}.{name}'))
            mat=(ROOT/'Content/Lianying'/(name+'.uasset')).read_bytes()
            for source in (updated.arcade,updated.rim,biwen.extent,biwen.ashlar,biwen.slope):
                self.assertEqual(mat.count(source.encode()),1)
            for event in (b'Landing',b'StrideA',b'StrideB',b'StrideC'):
                self.assertEqual(b'float4 strike='+event+b';' in mat,kind=='Wake')
            for ref in (b'T_PuzhaoShore',b'T_XilanAshlar',b'T_Spring_N',b'T_YiheContact',b'T_Court'):
                self.assertIn(ref,mat)

    def test_nanlan_assets(self):
        import langyi, nanlan
        config = (ROOT/'Config/DefaultGame.ini').read_text().splitlines()
        bind = (ROOT/'Source/JinCi/Court.cpp').read_text()
        folder = "Nanlan"
        self.assertEqual(config.count(f'+DirectoriesToAlwaysCook=(Path="/Game/{folder}")'), 1)
        for kind in ('Pool', 'Wake'):
            name = 'M_Yingbo'+kind
            path = f'/Game/Nanlan/{name}.{name}'
            self.assertIn(path, bind)
            self.assertLess(bind.index(path), bind.index(f'/Game/Langyi/{name}.{name}'))
            mat = (ROOT/'Content/Nanlan'/(name+'.uasset')).read_bytes()
            for ref in (b'/Game/Puzhao/T_PuzhaoShore', b'T_XilanAshlar', b'T_Spring_N',
                        b'T_YiheContact', b'T_Court', b'float coverRush', b'float westGain',
                        langyi.slope.encode(), langyi.rim.encode(),
                        nanlan.slope.encode(), nanlan.rim.encode()):
                self.assertTrue(ref in mat, (kind, ref[:32]))
            self.assertEqual(b'StrideC' in mat, kind == 'Wake')

    def test_langyi_assets(self):
        import langyi
        config = (ROOT/'Config/DefaultGame.ini').read_text().splitlines()
        bind = (ROOT/'Source/JinCi/Court.cpp').read_text()
        for folder in ('Langyi', 'Shushao'):
            self.assertEqual(config.count(f'+DirectoriesToAlwaysCook=(Path="/Game/{folder}")'), 1)
        for kind in ('Pool', 'Wake'):
            name = 'M_Yingbo'+kind
            path = f'/Game/Langyi/{name}.{name}'
            self.assertIn(path, bind)
            self.assertLess(bind.index(path), bind.index(f'/Game/Puzhao/{name}.{name}'))
            mat = (ROOT/'Content/Langyi'/(name+'.uasset')).read_bytes()
            for ref in (b'/Game/Puzhao/T_PuzhaoShore', b'T_XilanAshlar', b'T_Spring_N',
                        b'T_YiheContact', b'T_Court', b'float coverRush', b'float westGain',
                        langyi.slope.encode(), langyi.rim.encode()):
                self.assertTrue(ref in mat, (kind, ref[:32]))
            self.assertEqual(b'StrideC' in mat, kind == 'Wake')

    def test_puzhao_assets(self):
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Puzhao")',
                      (ROOT/'Config/DefaultGame.ini').read_text().splitlines())
        for kind in ('Pool', 'Wake'):
            material = (ROOT/'Content/Puzhao'/('M_Yingbo'+kind+'.uasset')).read_bytes()
            for ref in (b'/Game/Puzhao/T_PuzhaoShore', b'T_XilanAshlar', b'T_Spring_N', b'T_YiheContact',
                        b'T_Court', b'float westSpan', b'float westGain', b'float coverRush'):
                self.assertIn(ref, material)
            self.assertNotIn(b'T_TingzhaoShore', material)
            self.assertEqual(b'StrideC' in material, kind == 'Wake')

    def test_reject_bad_mesh(self):
        for data in (b'bad', bytes(11388*72), b'\xff'*(11388*72)):
            with self.assertRaises(ValueError):
                tingzhao.triangles(data)

    def test_qibo_assets(self):
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Tingzhao")',
                      (ROOT/'Config/DefaultGame.ini').read_text().splitlines())
        bind = (ROOT/'Source/JinCi/Court.cpp').read_text()
        for kind in ('Pool', 'Wake'):
            name = 'M_Yingbo'+kind
            self.assertIn('/Game/Tingzhao/Qibo/'+name+'.'+name, bind)
            original = (ROOT/'Content/Tingzhao'/(name+'.uasset')).read_bytes()
            revised = (ROOT/'Content/Tingzhao/Qibo'/(name+'.uasset')).read_bytes()
            for key in (b'float westSpan', b'float westGain', b'float3 mineral'):
                self.assertIn(key, revised)
                self.assertNotIn(key, original)
            for key in (b'T_TingzhaoShore', b'T_XilanAshlar', b'T_Spring_N', b'T_YiheContact', b'T_Court'):
                self.assertIn(key, revised)
            for key in (b'Landing', b'StrideA', b'StrideB', b'StrideC'):
                self.assertEqual(key in revised, kind == 'Wake')

    def test_cooked_pair(self):
        for kind in ('Pool', 'Wake'):
            name = 'M_Yingbo'+kind+'.uasset'
            new = (ROOT/'Content/Tingzhao'/name).read_bytes()
            old = (ROOT/'Content/Yingbo'/name).read_bytes()
            self.assertIn(b'/Game/Tingzhao/T_TingzhaoShore', new)
            self.assertNotIn(b'T_TaitingShore', new)
            self.assertIn(b'/Game/Taiting/T_TaitingShore', old)
            for ref in (b'T_Court', b'T_Spring_N', b'T_XilanAshlar', b'T_YiheContact'):
                self.assertIn(ref, new)
        self.assertIn('+DirectoriesToAlwaysCook=(Path="/Game/Tingzhao")',
                      (ROOT/'Config/DefaultGame.ini').read_text())

    def test_ripple_close_to_lip(self):
        mark = ('JC_TINGZHAO_RING player=-3138.08,1850.00 centre=-2888.00,1850.00\n'
                'JC_YINPU_POOL rings=1\nJC_YINPU_POOL rings=0')
        shore_event(mark, True)
        for bad in (mark+mark, mark.replace('3138', '3340'), mark.replace('2888.00,1850', '2888.00,1600'),
                    mark.replace('rings=0', 'rings=1')):
            with self.assertRaises(ValueError):
                shore_event(bad, True)

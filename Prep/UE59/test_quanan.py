"""South table must follow the cup component through each approach rebuild."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'Tools'))
from check_playtest import inspect_chixi, inspect_quanan, inspect_tingyu, inspect_xingwan, inspect_xinggen, inspect_mendao, inspect_mencai, inspect_dengsha, inspect_xianfang, inspect_shicong, inspect_chijiao, inspect_liyuan, inspect_yehu


class SpringTable(unittest.TestCase):
    cups = 'JC_LIANGQUAN cups=SM_Liangquan water=M_LiangquanWater_Guanquan\n'
    seat = 'JC_QUANAN trays=2 tris=21312 invalid=0 collision=0\n'

    def test_curved_leaves(self):
        zone=('JC_GARDEN_ZONE zone=walk batches=40 triangles=2384832 ready=1\n'
              'JC_QUANTING_ZONE zone=walk workers=1 material=M_QuantingLeaf\n')
        north='JC_YEHU bank=1 leaves=300 long=153 rows=1653 added=8424 invalid=0\n'
        south='JC_YEHU bank=-1 leaves=250 long=138 rows=1388 added=7104 invalid=0\n'
        full=north+south+zone
        self.assertEqual(inspect_yehu('new',full*2,active=True),15528)
        self.assertEqual(inspect_yehu('old',zone+'-JinCiOldYehu',active=False),0)
        self.assertEqual(inspect_yehu('archive',zone),0)
        for bad in (zone,full+north,full+zone,full+'-JinCiOldYehu',
                    full.replace('bank=-1','bank=1'),full.replace('153','152'),
                    full.replace('1653','1654'),full.replace('8424','8422'),
                    full.replace('M_QuantingLeaf','M_Leaf'),full.replace('invalid=0','invalid=1')):
            with self.assertRaises(ValueError):
                inspect_yehu('bad',bad,active=True)

    def test_bed_edges(self):
        zone='JC_GARDEN_ZONE zone=walk batches=40 triangles=2369304 ready=1\n'
        north='JC_LIYUAN bank=1 arcs=68 tris=9643 gap=430.5 axis=863.8 high=22.6 invalid=0\n'
        south='JC_LIYUAN bank=-1 arcs=62 tris=8575 gap=437.4 axis=932.4 high=22.4 invalid=0\n'
        full=north+south+zone
        self.assertEqual(inspect_liyuan('new',full*2,active=True),18218)
        self.assertEqual(inspect_liyuan('old',zone+'-JinCiOldLiyuan',active=False),0)
        self.assertEqual(inspect_liyuan('archive',zone),0)
        for bad in (zone,full+north,full+zone,full+'-JinCiOldLiyuan',
                    full.replace('bank=-1','bank=1'),full.replace('9643','7934'),
                    full.replace('62 tris','55 tris'),full.replace('430.5','341.0'),
                    full.replace('932.4','755.0'),full.replace('22.6','52.0'),
                    full.replace('invalid=0','invalid=1')):
            with self.assertRaises(ValueError):
                inspect_liyuan('bad',bad,active=True)

    def test_pond_ends(self):
        zone='JC_GARDEN_ZONE zone=walk batches=40 triangles=2351086 ready=1\n'
        north='JC_CHIJIAO bank=1 tris=7040 submerged=544 low=-3.6 high=92.9 front=-10439.7 invalid=0\n'
        south='JC_CHIJIAO bank=-1 tris=7040 submerged=561 low=-3.6 high=95.6 front=-10439.8 invalid=0\n'
        full=north+south+zone
        self.assertEqual(inspect_chijiao('new',full*2,active=True),14080)
        self.assertEqual(inspect_chijiao('old',zone+'-JinCiOldChijiao',active=False),0)
        self.assertEqual(inspect_chijiao('archive',zone),0)
        wet=full.replace('7040','8376').replace('544','626').replace('561','634')
        wet+='JC_TINGLI bank=1 groups=8 tris=1336\nJC_TINGLI bank=-1 groups=8 tris=1336\n'
        self.assertEqual(inspect_chijiao('wet',wet*2,active=True,clustered=True),16752)
        for bad in (full,wet+'-JinCiOldTingli',wet.replace('groups=8','groups=7',1),
                    wet.replace('bank=-1 groups','bank=1 groups'),wet.replace('626','544')):
            with self.assertRaises(ValueError):
                inspect_chijiao('bad',bad,active=True,clustered=True)
        for bad in (zone,full+north,full+zone,full+'-JinCiOldChijiao',
                    full.replace('bank=-1','bank=1'),full.replace('7040','7043'),
                    full.replace('544','0'),full.replace('-3.6','4.0'),full.replace('95.6','132'),
                    full.replace('-10439.8','-10300'),full.replace('invalid=0','invalid=1')):
            with self.assertRaises(ValueError):
                inspect_chijiao('bad',bad,active=True)

    def test_stone_planting(self):
        zone = 'JC_GARDEN_ZONE zone=walk batches=40 triangles=2337006 ready=1\n'
        north = 'JC_SHICONG bank=1 tris=22286 gap=434.0 axis=845.9 height=146.3 invalid=0\n'
        south = 'JC_SHICONG bank=-1 tris=22486 gap=440.7 axis=924.7 height=143.7 invalid=0\n'
        full = north+south+zone
        self.assertEqual(inspect_shicong('new',full*2,active=True),44772)
        self.assertEqual(inspect_shicong('old',zone+'-JinCiOldShicong',active=False),0)
        self.assertEqual(inspect_shicong('archive',zone),0)
        for bad in (zone,full+north,full+zone,full+'-JinCiOldShicong',
                    full.replace('bank=-1','bank=1'),full.replace('434.0','332.0'),
                    full.replace('845.9','490.0'),full.replace('invalid=0','invalid=1')):
            with self.assertRaises(ValueError):
                inspect_shicong('bad',bad,active=True)

    def test_door_friezes(self):
        walk = 'JC_TEMPLE_WALK pieces=4291 supports=136 ready=1\n'
        panel = ('JC_XIANFANG x=-6530 beams=4 flowers=212 faces=2626 invalid=0 '
                 'material=M_Scroll collision=0 shadow=0 cores=4\n')
        full = walk+panel
        inspect_xianfang('new',full*2)
        inspect_xianfang('old',walk+'-JinCiOldXianfang',active=False)
        for bad in (walk,full+walk,full+panel,full+'-JinCiOldXianfang',
                    full.replace('cores=4','cores=0'),full.replace('flowers=212','flowers=4'),
                    full.replace('M_Scroll','M_Silk'),full.replace('collision=0','collision=1')):
            with self.assertRaises(ValueError):
                inspect_xianfang('bad',bad)

    def test_lantern_silk(self):
        walk = 'JC_TEMPLE_WALK pieces=4291 supports=136 ready=1\n'
        silk = 'JC_DENGSHA groups=8 slot=2 material=M_DengshaSilk ready=1\n'
        full = walk+silk
        inspect_dengsha('new',full*2)
        inspect_dengsha('old',walk+'-JinCiOldDengsha',active=False)
        for bad in (walk,full+walk,full+silk,full+'-JinCiOldDengsha',
                    full.replace('slot=2','slot=3'),full.replace('groups=8','groups=4'),
                    full.replace('M_DengshaSilk','M_Grotto_Radiance'),full.replace('ready=1','ready=0')):
            with self.assertRaises(ValueError):
                inspect_dengsha('bad',bad)

    def test_gate_beams(self):
        walk = 'JC_TEMPLE_WALK pieces=4291 supports=136 ready=1\n'
        detail = ' beams=2 flowers=66 faces=908 invalid=0 material=M_Scroll collision=0 shadow=0 cores=2\n'
        beams = ''.join(f'JC_MENCAI x={x} y={y}'+detail for x in (-16100,-9200) for y in (-2500,2500))
        full = walk+beams
        inspect_mencai('new',full*2)
        inspect_mencai('old',walk+'-JinCiOldMencai',active=False)
        for bad in (walk,full+walk,full+beams,full+'-JinCiOldMencai',
                    full.replace('-2500','2500'),full.replace('flowers=66','flowers=2'),
                    full.replace('invalid=0','invalid=1'),full.replace('collision=0','collision=1'),
                    full.replace('cores=2','cores=0')):
            with self.assertRaises(ValueError):
                inspect_mencai('bad',bad)

    def test_gate_distances(self):
        walk = 'JC_TEMPLE_WALK pieces=4291 supports=136 ready=1\n'
        parts = [('Roof',8,.66),('Lights',8,.25),('North',3,.75),('South',7,.75)]
        meshes = ''.join(f'JC_MENDAO mesh=SM_Guihuan{k} pieces={n} scale={s:.2f} lods=3 ready=1\n'
                         for k,n,s in parts)
        full = walk+meshes
        inspect_mendao('new',full*2)
        inspect_mendao('old',walk+'-JinCiOldMendao',active=False)
        for bad in (walk,full+walk,full+meshes,full+'-JinCiOldMendao',
                    full.replace('ready=1','ready=0'),full.replace('scale=0.25','scale=1.00'),
                    full.replace('lods=3','lods=1'),
                    full.replace('Lights','Roof')):
            with self.assertRaises(ValueError):
                inspect_mendao('bad',bad)

    def test_ginkgo_root_guards(self):
        root = ' tris=1630 radius=141.2 peak=74.0 invalid=0\n'
        a = 'JC_XINGGEN x=-9945 y=-4650'+root
        b = 'JC_XINGGEN x=-8520 y=-7120'+root
        zone = 'JC_GARDEN_ZONE zone=walk batches=40 triangles=2292234 ready=1\n'
        old = 'JC_QUANBAI trees=2 guards=8 camera=0\n'
        new = 'JC_GINKGO trees=2 guards=8 camera=0\n'
        entry = a+b+zone+new+old
        self.assertEqual(inspect_xinggen('old',zone+old,active=False),0)
        # A return trip can rebuild the walk without regenerating the garden.
        self.assertEqual(inspect_xinggen('return',entry+new+old,active=True),3260)
        for wrong in (old+zone,a+a+zone+new+old,entry+old,entry+new,entry+'-JinCiOldXinggen',
                      entry.replace('1630','1629'),entry.replace('141.2','150.2'),
                      entry.replace('74.0','110.0'),entry.replace('invalid=0','invalid=1'),
                      entry.replace('camera=0','camera=1'),entry.replace('guards=8','guards=4')):
            with self.assertRaises(ValueError):
                inspect_xinggen('bad',wrong,active=True)
        with self.assertRaises(ValueError):
            inspect_xinggen('old',entry,active=False)

    def test_south_ginkgos(self):
        crown = ' bark=17226 grove=26540 sprays=6720 low=297.7 high=907.3 axes=0 invalid=0\n'
        a = 'JC_XINGWAN x=-9945 y=-4650'+crown
        b = 'JC_XINGWAN x=-8520 y=-7120'+crown
        zone = 'JC_GARDEN_ZONE zone=walk batches=40 triangles=2288974 ready=1\n'
        pair = a+b+zone
        self.assertEqual(inspect_xingwan('old',zone,active=False),0)
        self.assertEqual(inspect_xingwan('repeat',pair+b+a+zone,active=True),50708)
        for wrong in (zone,a+zone,a+a+zone,pair+'-JinCiOldXingwan',
                      pair.replace('297.7','180'),pair.replace('axes=0','axes=1'),
                      pair.replace('invalid=0','invalid=1'),pair.replace('26540','9950')):
            with self.assertRaises(ValueError):
                inspect_xingwan('bad',wrong,active=True)

    def test_arch_shallows(self):
        bed = 'JC_TINGYU sites=8 tris=5060 low=-2.00 high=102.45 front=-6014.15 invalid=0\n'
        zone = 'JC_GARDEN_ZONE zone=walk batches=40 triangles=2238266 ready=1\n'
        self.assertEqual(inspect_tingyu('old',zone,active=False),0)
        self.assertEqual(inspect_tingyu('loaded',(bed+zone)*2,active=True),5060)
        for wrong in (zone,bed,bed+bed+zone,bed+zone+'-JinCiOldTingyu',
                      (bed+zone).replace('5060','5000'),(bed+zone).replace('-2.00','4.00'),
                      (bed+zone).replace('102.45','118'),(bed+zone).replace('-6014.15','-5870'),
                      (bed+zone).replace('invalid=0','invalid=1')):
            with self.assertRaises(ValueError):
                inspect_tingyu('bad',wrong,active=True)

    def test_gauge_joints(self):
        line = 'JC_CHIXI joints=12 stems=48 tris=8460 low=11.45 invalid=0\n'
        self.assertEqual(inspect_chixi('old', '-JinCiOldChixi'), 0)
        self.assertEqual(inspect_chixi('new', line), 8460)
        for bad in (line.replace('8460', '0'), line.replace('invalid=0', 'invalid=1'),
                    line.replace('11.45', '3.2'), line+'-JinCiOldChixi'):
            with self.assertRaises(ValueError):
                inspect_chixi('bad', bad)

    def test_placement(self):
        inspect_quanan('control', '-JinCiOldQuanan\n'+self.cups, False)
        inspect_quanan('repeat', (self.seat+self.cups)*3)

    def test_incomplete_or_unsafe(self):
        for part in ('', self.seat*2, self.seat.replace('21312', '0'), self.seat.replace('invalid=0', 'invalid=1'),
                     self.seat.replace('collision=0', 'collision=2'), self.seat+'-JinCiOldQuanan\n'):
            with self.assertRaises(ValueError):
                inspect_quanan('bad', part+self.cups)
        with self.assertRaises(ValueError):
            inspect_quanan('wrong water', self.seat+self.cups.replace('_Guanquan', ''))

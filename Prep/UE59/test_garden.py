"""Offline fixtures for first-use vegetation and playtest freshness."""
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Tools"))
import check_playtest as check


def line(frame, body):
    return f"[2026.12.14-09.29.38:760][{frame:3d}]LogTemp: Display: {body}\n"


APPROACH = line(1, "JC_LIGHT region=approach sun=9.05")
COURT = line(824, "JC_LIGHT region=court sun=9.05")
INTERIOR = line(981, "JC_LIGHT region=original sun=6.78")
RANGE = line(0, "JC_LANXIU ridges=3 triangles=53760 cloud=M_LanxiuVeil ready=1")
WALK = line(1, "JC_GARDEN_ZONE zone=walk batches=40 triangles=1173524 ready=1 build_ms=23.017")
BEDS = line(824, "JC_GARDEN_ZONE zone=court batches=8 triangles=75156 ready=1 build_ms=2.256")
CYPRESS = line(0, "JC_QINIAN ready=1 meshes=3 collision=0 original=0")
COLUMNS = line(0, "JC_CHILONG meshes=8 collision=0 original=0 preserved=1")
TREES = (line(0, "JC_QINGBO_TREES model=SM_BaiyinCypress")
         + line(0, "JC_BAIYIN_TREES count=20 nonblocking=20")
         + line(1, "JC_BAIYIN_GROVE material=M_LintingGrove"))
PREPARED = (line(1, "JC_LINTING_BARK material=M_BaiguBark")
            + line(1, "JC_LINTING_WALK jobs=10 ready_at_entry=7 lead_ms=17.441 workers_ms=23.191 wall_ms=50.912"))
SPRINGS = (TREES + PREPARED + line(1, "JC_QUANTING_POOLS count=9 material=M_HanfangWater")
           + line(1, "JC_QUANTING_LILIES count=45 mesh=SM_QuantingLily collision=0")
           + line(1, "JC_QUANTING_ZONE zone=walk workers=1 material=M_QuantingLeaf"))
SHOAL = SPRINGS.replace("M_HanfangWater", "M_XiliWater") + line(1, "JC_XILI pools=9 stones=714 triangles=39984 bank=M_XiliBank")
WALLS = line(1, "JC_YUYUAN walls=14 modules=344 lime=M_YuyuanLime collision=0 shadow=0")
ROOFS = line(1, "JC_YANYING groups=2 instances=9")
LAMPS = line(1, "JC_QUANDENG lamps=51 mesh=SM_Quandeng shadow=51 collision=0")
APRON = line(1, "JC_JIANBO material=M_YinglingWater size=796x1008 collision=0")
JINGLAN = APRON.replace("M_YinglingWater", "M_JinglanWater")
PLINTH = (APRON.replace("M_YinglingWater", "M_WenjinWater") +
          line(1, "JC_WENJIN part=rim count=2 material=M_WenjinBrass collision=0") +
          line(1, "JC_WENJIN part=tablet count=1 material=M_WenjinStone collision=0"))
WENJIN = PLINTH + line(1, "JC_WENJIN part=glyph count=7 material=M_WenjinBrass collision=0")
YISHI = PLINTH.replace("M_WenjinWater", "M_YishiWater")
SUIYING = YISHI.replace("M_YishiWater", "M_SuiyingWater")
LIANGUANG = SUIYING.replace("M_SuiyingWater", "M_LianguangWater")
CAST_GUI = line(1, "JC_ZHUZI faces=456 vertices=264 material=M_ZhuziBrass collision=0")
LITTER = line(1, "JC_QIYE leaves=1148 seams=36")
GRASS = LITTER + line(1, 'JC_QINGLU beds=41 blades=2870 batches=10 material=M_QiyeLeaf')
ROOTS = line(1, "JC_TAIGEN trees=20 faces=29760 invalid=0") + line(1,"JC_TAIGEN_ANCHORS materials=3")
STREAMS = line(1, "JC_SUHEN channels=3 traces=16 material=M_SuhenWater")
QUYING = line(1, "JC_SUHEN channels=3 traces=16 material=M_QuyingWater")
PIAOXING = line(1, "JC_PIAOXING channel=-27900 vertices=468 triangles=600 water=M_PiaoxingWater leaf=M_PiaoxingLeaf collision=0")
HUILAN = PIAOXING.replace("M_PiaoxingWater", "M_HuilanWater")
CHENGLI = line(1, "JC_SUHEN channels=3 traces=16 material=M_ChengliWater")
SHEQU_FAN = HUILAN.replace("M_HuilanWater","M_ShequFanWater")
SHEQU = CHENGLI.replace("M_ChengliWater","M_ShequWater")
GAUGE = line(1, "JC_QUMING mesh=SM_Quming slots=2 collision=0 shadow=1")
CHENTONG = line(1, "JC_CHENTONG sections=4 edges=6 pieces=318 triangles=17808 material=M_WenjinBrass invalid=0")
LUOXING = line(1, "JC_LUOXING leaves=480 bank=80 vertices=18720 triangles=24000")
YUANXING = line(1, "JC_YUANXING patch=1 full=100800 reduced=33600")
QUSHI = line(1, "JC_QUSHI sections=4 stones=228 triangles=19152 material=M_XiliBank invalid=0")
RUNPO = line(1, "JC_RUNPO slopes=228 triangles=5472 material=M_XiliBank invalid=0")
PAVING = (line(1, "JC_QINGJIE strips=10 slabs=1834 triangles=73360")
          + line(1, "JC_TEMPLE_WALK pieces=3791 supports=136 ready=1"))
ROUTE = APPROACH + WALK + COURT + BEDS


class PondArtTest(unittest.TestCase):
    def test_pad_interiors_and_uv(self):
        import yihe_lilies as lilies

        stages = []
        def verify(verts, faces, colors, uv):
            self.assertEqual(len(verts), len(uv))
            self.assertEqual(len(colors), len(uv))
            tile = int(min(u for u, v in uv))
            self.assertIn(tile, (2, 4, 6, 8))
            self.assertTrue(all(0 <= v <= 1 and tile <= u <= tile+1 for u, v in uv))
            if tile == 2:
                return
            # The curled lip can dip into the pond. Interior clipping looks
            # like a black triangular hole when seen from directly above.
            stages.append((verts[0][:2],tile))
            for (_,_,z),(u,v) in zip(verts,uv):
                if (u-tile-.5)**2+(v-.5)**2 < .48**2:
                    self.assertGreater(z, .11)

        class Probe:
            leaf_uv = staticmethod(verify)
            def tube(self,*args,**kwargs):
                pass
            ell = tube

        lilies.build(Probe())
        self.assertEqual(stages, [((x,y), 4 if r>=17 else 6 if r>=12 else 8)
                                  for x,y,r in lilies.PADS])

    def test_pond_ranges_preserve_the_planting(self):
        from chengting import Range
        import yihe_lilies
        import yihe_shore

        class Survey:
            def __init__(self):
                self.plants = []
                self.stems = []
                self.triangles = 0

            def leaf_uv(self, verts, faces, dye, uv):
                tile = int(min(u for u,v in uv))
                # Compare the exact root vertex, pigment and texture coordinate.
                # Both wing tips and the shared rib remain on every blade.
                self.plants.append((tile,verts[0],dye[0],uv[0],verts[-1] if tile==0 else None))
                self.triangles += sum(len(face)-2 for face in faces)

            def tube(self, points, radii, *args, **kwargs):
                self.stems.append((points,radii))

            def add(self, *args, **kwargs):
                pass
            ell = add

        for part, module, count in (("Bank",yihe_shore,4319),("Lilies",yihe_lilies,433)):
            near,far = Survey(),Survey()
            module.build(near)
            module.build(Range(far,part))
            self.assertEqual(len(far.plants),count)
            self.assertEqual(near.plants,far.plants)
            self.assertEqual(near.stems,far.stems)
            self.assertLess(far.triangles,near.triangles)

    def test_pond_mask_follows_the_mesh(self):
        from zlib import decompress
        import yihe_water as water
        from yihe_lilies import PADS, FLOWERS, BUDS
        png = water._contact()
        # The generator emits one unfiltered RGBA block.
        size = water.SIZE
        stride = 1+4*size
        self.assertEqual(png[37:41], b"IDAT")
        rows = decompress(png[41:-16])
        self.assertEqual(len(rows), stride*size)
        self.assertFalse(any(rows[::stride]))
        def sample(x,y):
            i,j = (int((a/6000+.5)*size) for a in (x,y))
            offset = j*stride+1+4*i
            return tuple(rows[offset+2:offset+4])
        self.assertEqual(sample(0,0), (0,0))
        for group, pigment in ((PADS,0), (FLOWERS,255), (BUDS,0)):
            for x,y,r in group:
                colour, coverage = sample(x,y)
                self.assertEqual(colour, pigment)
                self.assertGreater(coverage, 180)


class LoftTest(unittest.TestCase):
    def test_each_visit_loads_the_expected_puppet(self):
        old=check.XIANYIN.replace("XIANYIN", "QIANSI").replace("Xianyin", "Qiansi")
        for model, deck in ((old, check.OLD_DECK), (check.XIANYIN, check.OLD_DECK),
                            (check.XIANYIN, check.LANGYING)):
            with self.subTest(puppet=model, floor=deck):
                args=dict(puppet=model,old_deck=deck==check.OLD_DECK)
                extra=() if args['old_deck'] else (check.JIETAI,check.XISUO)
                loft=check.LINGGUANG.replace('solid=65 ','solid=40 ') if args['old_deck'] else check.LINGGUANG
                good="".join(line(1,msg) for msg in
                             (*extra, model, deck, loft, check.WELL, "JC_RAFTERS ready=1"))
                check.inspect_loft("resume", good*2, **args)
                wrong=old if model==check.XIANYIN else check.XIANYIN
                for bad in (good.replace(model, wrong), good.replace(model, ""), good.replace(deck,""),
                            good.replace("Mask", "Pin"), good.replace("camera=42", "camera=41")):
                    with self.assertRaises(ValueError):
                        check.inspect_loft("resume", good+bad, **args)

    def test_each_visit_checks_the_walkway(self):
        good="".join(line(1,msg) for msg in
                     (check.JIETAI,check.XISUO,check.XIANYIN,check.LANGYING,check.LINGGUANG,check.WELL,"JC_RAFTERS ready=1"))
        check.inspect_loft("resume",good,puppet=check.XIANYIN)
        for bad in (good.replace(check.XISUO,""),good.replace("shelves=2","shelves=1"),
                    good.replace("solid=65","solid=40"),good.replace("gap=320","gap=32"),
                    good.replace("edges=28","edges=27"), good.replace("short=2","short=1"),
                    good.replace("long=2","long=3"),good.replace("posts=22","posts=21"),
                    good.replace(check.LANGYING,check.OLD_DECK)):
            with self.assertRaises(ValueError):
                check.inspect_loft("resume",good+bad,puppet=check.XIANYIN)


class AltarTest(unittest.TestCase):
    def hall(self, edition, old=False, previous=False, prior=False):
        msg = ["JC_ALTAR original=1 niche=0 corbels=0 grilles=0" if old else
               "JC_ALTAR original=0 niche=1 corbels=32 grilles=16",
               "JC_SANCTUM_HALL pieces=965 batches=23 supports=24 ready=1",
               f"JC_REGALIA ready=1 meshes=8 radius=205 source=/Game/{edition}/"]
        if old:
            msg[1] = "JC_SANCTUM_HALL pieces=2975 batches=25 supports=24 ready=1"
        else:
            if not previous:
                msg[1] = "JC_SANCTUM_HALL pieces=962 batches=24 supports=24 ready=1"
                msg.insert(0, "JC_ZHAOYING beams=28 lamps=14 collision=0")
                if not prior:
                    msg[2] = "JC_SANCTUM_HALL pieces=834 batches=28 supports=24 ready=1"
                    msg.insert(0, "JC_QIGUANG steps=80 landings=20 bases=18 dado=18 collision=0")
                    msg.insert(0, "JC_ALTAR_POST lacquer=18")
            room = "Altar" if previous else "Zhaoying" if prior else "Qiguang"
            msg.append(f"JC_SILL spill=2 collision=0 tide=/Game/{room}/M_InkPool.M_InkPool")
        msg.append("JC_LIGHT region=sanctuary sun=1.66")
        return "".join(line(index, item) for index, item in enumerate(msg))

    def test_figure_in_current_and_historical_halls(self):
        # Old figures can be inspected independently of the room.
        for edition, options in (("Chengyi", {}), ("Xuanbo", {"old_xuanbo": True}),
                                 ("Lotus", {"old_lotus": True}),
                                 ("Regalia", {"old_regalia": True})):
            for old, previous, prior in ((False, False, False), (False, False, True),
                                         (False, True, False), (True, False, False)):
                with self.subTest(edition=edition, old_altar=old, previous=previous, prior=prior):
                    args = dict(old_altar=old, old_zhaoying=previous, old_qiguang=prior, **options)
                    good = self.hall(edition, old, previous, prior)
                    check.inspect_altar("retry", good * 2, **args)
                    for bad in (good.replace("radius=205", "radius=250"),
                                good.replace("meshes=8", "meshes=7"),
                                good.replace("supports=24", "supports=23"),
                                self.hall("Lotus" if edition == "Xuanbo" else "Xuanbo", old, previous, prior),
                                self.hall(edition, not old)):
                        with self.assertRaises(ValueError):
                            check.inspect_altar("retry", good + bad, **args)

    def test_qiguang_assembly(self):
        good = self.hall("Chengyi")
        check.inspect_altar("current", good)
        for a, b in (("lacquer=18", "lacquer=17"), ("steps=80", "steps=60"),
                     ("landings=20", "landings=19"), ("bases=18", "bases=16"),
                     ("dado=18", "dado=16"), ("collision=0", "collision=1"),
                     ("pieces=834", "pieces=962"), ("batches=28", "batches=27"),
                     ("/Qiguang/", "/Zhaoying/"), ("JC_ALTAR_POST ", "JC_MISSING "),
                     ("JC_QIGUANG ", "JC_MISSING ")):
            with self.subTest(case=a), self.assertRaises(ValueError):
                check.inspect_altar("retry", good + good.replace(a, b, 1))
        with self.assertRaises(ValueError):
            check.inspect_altar("previous", good, old_qiguang=True)

    def test_zhaoying_assembly(self):
        good = self.hall("Chengyi", prior=True)
        check.inspect_altar("old", good, old_qiguang=True)
        for a, b in (("beams=28", "beams=27"), ("lamps=14", "lamps=15"),
                     ("collision=0", "collision=1"), ("pieces=962", "pieces=965"),
                     ("batches=24", "batches=23"), ("/Zhaoying/", "/Altar/"),
                     ("JC_ZHAOYING ", "JC_MISSING ")):
            with self.subTest(case=a), self.assertRaises(ValueError):
                check.inspect_altar("retry", good + good.replace(a, b, 1), old_qiguang=True)
        with self.assertRaises(ValueError):
            check.inspect_altar("previous", good, old_zhaoying=True)


class GardenTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        paths = patch.multiple(check, PROOF=root, DETAIL=root / "detail.umap", BINARY=root / "module")
        paths.start()
        self.addCleanup(paths.stop)
        check.DETAIL.touch()
        check.BINARY.touch()

    def log(self, body, rig="JC_PILGRIM mesh=SK_ShenTingMingche collision=0", columns=COLUMNS, *, qucao=True, yeshao=True, quanbai=True):
        path = check.PROOF / "route.txt"
        body = body.replace("1173524", "1931890").replace("75156", "126108")
        reeds = line(1,"JC_QUTAI beds=96 tufts=132 grains=144 triangles=75936") + line(1,"JC_SUIFENG grains=150 tufts=14") + line(1,"JC_YANJIE pockets=12") + line(1, "JC_TAIHEN joints=12") + line(1, "JC_JIANSHI_BEDS active=1") + line(1, "JC_YEJU stems=118 flowers=118 buds=118") + GRASS.replace("M_QiyeLeaf", "M_YejuLeaf").replace("2870","3010") + line(1, "JC_PUYING tufts=225 blades=2475 sheaths=900 heads=174")
        if qucao:
            body = body.replace("1931890", "2056260" if yeshao else "2004466")
            reeds = reeds.replace("75936", "130176" if yeshao else "148512")
            if yeshao and quanbai:
                body = body.replace("2056260", "2106156")
                reeds += line(1,"JC_QUANBAI trees=2 guards=8 camera=0")
                reeds += line(1,"JC_MENBAI trees=4 guards=16 camera=0")
                reeds += line(1,"JC_TINGBAI trees=2 guards=8 camera=0")
                reeds += line(1,"JC_RANGBAI trees=2 guards=8 camera=0")
                reeds += line(1,"JC_RANGBAI_RIND bound=1 slot=0")
                reeds += line(1,"JC_TOULIN beds=5 base=M_ToulinBark")
        reflection = SHOAL.replace("M_XiliWater", "M_QiuyingWater") + line(1, "JC_QIUYING pools=9 profile=1281x3 material=M_QiuyingWater")
        reflection+=line(1, "JC_JIANYE active=1 beds=10")
        path.write_text("LoadMap(/Game/Maps/L_JinCi_Detail)\n" + line(0, rig) + CYPRESS + RANGE + columns + (reflection + PAVING + CHENTONG + QUSHI + RUNPO + YUANXING + LUOXING + SHEQU_FAN + SHEQU + GAUGE + ROOTS + reeds + LIANGUANG + CAST_GUI + ROOFS + LAMPS + WALLS if "zone=walk" in body else "") + body + "LogExit: Exiting.\n")
        return path

    def test_fan_range(self):
        near = line(1, "JC_YUANXING_LOD far=0 reset=1 x=-27734 y=-1460 fov=43.0")
        far = line(2, "JC_YUANXING_LOD far=1 reset=0 x=-29500 y=-1300 fov=90.0")
        check.inspect_fan_range("gate", YUANXING + near + far + near, travel=True)
        check.inspect_fan_range("old", "", enabled=False)
        start = far.replace("reset=0", "reset=1")
        check.inspect_fan_range("bypass", YUANXING + start, travel=True, distant_only=True)
        with self.assertRaises(ValueError):
            check.inspect_fan_range("bypass", YUANXING + start + near, travel=True, distant_only=True)
        for bad in ("", YUANXING*2, YUANXING.replace("33600","33400"), YUANXING.replace("patch=1","patch=3")):
            with self.assertRaises(ValueError):
                check.inspect_fan_range("gate", bad)
        for bad in (near, far + near, near + far*2, near + far.replace("far=1", "far=2")):
            with self.assertRaises(ValueError):
                check.inspect_fan_range("gate", YUANXING + bad, travel=True)

    def test_quanbai_walk(self):
        log=self.log(ROUTE)
        valid=log.read_text()
        check.inspect_log("route",zones=("walk","court"))
        for old,new in (("2106156","2093682"),("guards=8","guards=7"),
                        ("guards=16","guards=15"),("JC_MENBAI","missing"),
                        ("JC_TINGBAI","missing"),("JC_TINGBAI trees=2","JC_TINGBAI trees=1"),
                        ("JC_RANGBAI trees=2","JC_RANGBAI trees=1"),("JC_RANGBAI_RIND","missing"),
                        ("JC_RANGBAI_RIND bound=1 slot=0","JC_RANGBAI_RIND bound=1 slot=1"),
                        ("JC_TOULIN beds=5","JC_TOULIN beds=4"),("M_ToulinBark","M_BaiguBark"),
                        ("guards=8 camera=0","guards=8 camera=1"),("JC_QUANBAI","missing")):
            log.write_text(valid.replace(old,new))
            with self.assertRaises(ValueError):
                check.inspect_log("route",zones=("walk","court"))
        totals=check.canopy_totals(jiebai=True,xingye=True,quanbai=True)
        previous=check.canopy_totals(jiebai=True,xingye=True)
        self.assertEqual(max(totals)[1]-max(previous)[1],2240)
        gate=check.canopy_totals(jiebai=True,xingye=True,quanbai=True,menbai=True)
        self.assertEqual(max(gate)[1]-max(totals)[1],4480)
        north=check.canopy_totals(jiebai=True,xingye=True,quanbai=True,menbai=True,tingbai=True)
        self.assertEqual(max(north)[1]-max(gate)[1],2240)

    def test_bank_tips(self):
        pads = self.log(ROUTE,quanbai=False).read_text()
        current = pads.replace("2056260","2013420")
        args = dict(jianshi=True, taihen=True, yanjie=True, suifeng=True, qutai=True, taijing=True,
                    shuxing=True, xingye=True, luoxing=True, qucao=True, yeshao=True)
        wood = current.replace("2013420", "1994124")
        previous = wood.replace("1994124", "1986130")
        check.inspect_garden("blade", previous, ("walk", "court"), **args)
        args["baimai"] = True
        check.inspect_garden("blade", wood, ("walk", "court"), **args)
        args["puwen"] = True
        check.inspect_garden("blade", current, ("walk", "court"), **args)
        check.inspect_garden("pads", pads, ("walk", "court"), lianpan=True, **args)
        with self.assertRaises(ValueError):
            check.inspect_garden("pads", current, ("walk", "court"), lianpan=True, **args)
        for old in (current.replace("130176", "148512"), previous, wood, current.replace("2013420", "2004466")):
            with self.assertRaises(ValueError):
                check.inspect_garden("blade", old, ("walk", "court"), **args)
        for key in ("qucao", "yeshao", "baimai"):
            with self.assertRaises(ValueError):
                check.inspect_garden("blade", current, ("walk", "court"), **{**args, key: False})

    def test_channel_blades(self):
        current = self.log(ROUTE, yeshao=False).read_text()
        args = dict(jianshi=True, taihen=True, yanjie=True, suifeng=True, qutai=True, taijing=True,
                    shuxing=True, xingye=True, luoxing=True, qucao=True)
        check.inspect_garden("bank", current, ("walk", "court"), **args)
        for old in (current.replace("148512", "75936"), current.replace("2004466", "1931890"),
                    current.replace("tufts=132", "tufts=131")):
            with self.assertRaises(ValueError):
                check.inspect_garden("bank", old, ("walk", "court"), **args)
        for wrong in (dict(qucao=False), dict(yuantai=True), dict(luoxing=False)):
            with self.assertRaises(ValueError):
                check.inspect_garden("bank", current, ("walk", "court"), **{**args, **wrong})

    def test_gate_ginkgo_drift(self):
        current = self.log(ROUTE, qucao=False).read_text()
        args = dict(jianshi=True, taihen=True, yanjie=True, suifeng=True, qutai=True, taijing=True,
                    shuxing=True, xingye=True, luoxing=True)
        check.inspect_garden("gate", current, ("walk", "court"), **args)
        for sample in (current.replace(LUOXING, ""), current.replace(LUOXING, LUOXING*2),
                       current.replace("bank=80", "bank=79"), current.replace("vertices=18720", "vertices=18500"),
                       current.replace("1931890", "1907890")):
            with self.assertRaises(ValueError):
                check.inspect_garden("gate", sample, ("walk", "court"), **args)

    def test_gate_fan_shoots(self):
        current = self.log(ROUTE, qucao=False).read_text().replace(LUOXING, "").replace("1931890", "1907890")
        args = dict(jianshi=True, taihen=True, yanjie=True, suifeng=True, qutai=True, taijing=True, shuxing=True)
        shoots = 14*5*4*3
        faces = 1803730 + shoots*(2*3*2 + 10*(10+2) - 8)
        self.assertIn(f"triangles={faces} ", current)
        previous = current.replace(str(faces), "1803730")
        for text, active in ((current, True), (previous, False)):
            check.inspect_garden("canal", text, ("walk", "court"), xingye=active, **args)
            with self.assertRaises(ValueError):
                check.inspect_garden("canal", text, ("walk", "court"), xingye=not active, **args)
        totals = check.canopy_totals(jiebai=True, xingye=True)
        self.assertIn((10, 90720-4*shoots), totals)
        self.assertNotIn((10, 90720), totals)

    def test_gate_ginkgo(self):
        current = self.log(ROUTE, qucao=False).read_text().replace(LUOXING, "").replace("1931890", "1803730")
        args = dict(jianshi=True, taihen=True, yanjie=True, suifeng=True, qutai=True, taijing=True)
        delta = 14*5*(4*6 + (4*6-8)*14)
        previous = current.replace("1803730", str(1803730-delta))
        for text, active in ((current, True), (previous, False)):
            check.inspect_garden("gate", text, ("walk", "court"), shuxing=active, **args)
            with self.assertRaises(ValueError):
                check.inspect_garden("gate", text, ("walk", "court"), shuxing=not active, **args)
        with self.assertRaises(ValueError):
            check.inspect_garden("gate", current, ("walk", "court"), shuxing=True, qutai=False)

    def test_lianguang_water(self):
        args = dict(wenjin=True, zhuzi=True, yishi=True, suiying=True, lianguang=True)
        old = PAVING + SUIYING + CAST_GUI
        new = PAVING + LIANGUANG + CAST_GUI
        check.inspect_apron("water", new*2, **args)
        for bad in (old, new+old, new.replace("collision=0", "collision=1"), new.replace("796x1008", "796x1090")):
            with self.assertRaises(ValueError):
                check.inspect_apron("water", bad, **args)
        with self.assertRaises(ValueError):
            check.inspect_apron("water", new, **dict(args, suiying=False))

    def test_reflected_grass(self):
        args = dict(wenjin=True, zhuzi=True, yishi=True, suiying=True)
        scene = PAVING + SUIYING + CAST_GUI
        check.inspect_apron("grass",scene*2,**args)
        for bad in (PAVING + YISHI + CAST_GUI,scene + SUIYING,scene.replace("collision=0","collision=1"),
                    scene.replace("796x1008", "796x1000"),scene.replace("count=2", "count=1")):
            with self.assertRaises(ValueError):
                check.inspect_apron("grass",bad,**args)
        with self.assertRaises(ValueError):
            check.inspect_apron("grass",scene,wenjin=True,zhuzi=True,suiying=True)

    def test_yishi_water_requires_worn_rim_and_cast_glyph(self):
        args = dict(wenjin=True, zhuzi=True, yishi=True)
        scene = PAVING + YISHI + CAST_GUI
        check.inspect_apron("shallow",scene*2,**args)
        for bad in (PAVING + PLINTH + CAST_GUI, PAVING + YISHI,
                    scene.replace("796x1008", "796x1000"),
                    scene.replace("M_YishiWater", "M_JinglanWater"),
                    scene.replace("collision=0","collision=1"),scene + YISHI):
            with self.assertRaises(ValueError):
                check.inspect_apron("shallow",bad,**args)
        with self.assertRaises(ValueError):
            check.inspect_apron("shallow",PAVING + WENJIN,wenjin=True,yishi=True)

    def test_previous_trunk(self):
        old = (CYPRESS + ROUTE).replace("1173524", "1153244")
        check.inspect_garden("old", old, ("walk", "court"), old_bark=True)
        with self.assertRaises(ValueError):
            check.inspect_garden("mixed", old, ("walk", "court"))

    def test_previous_fans(self):
        previous = (CYPRESS + ROUTE).replace("1173524", "1080444")
        check.inspect_garden("old", previous, ("walk", "court"), old_fans=True)
        with self.assertRaises(ValueError):
            check.inspect_garden("old", previous, ("walk", "court"))
        with self.assertRaises(ValueError):
            check.inspect_garden("mixed", previous, ("walk", "court"), old_boughs=True)

    def test_previous_boughs(self):
        previous = (CYPRESS + ROUTE).replace("1173524", "1041522")
        check.inspect_garden("old", previous, ("walk", "court"), old_boughs=True)
        with self.assertRaises(ValueError):
            check.inspect_garden("old", previous, ("walk", "court"))

    def test_reed_footprints(self):
        from math import hypot, sin
        import xili_stems
        # Exhaustive reference uses the layout from GardenLife::PlantBed.
        # Probe either side of all 33 half-step boundaries, plus both ends.
        for centre, sign in ((-14220, -1), (-12650, 1), (-11080, -1)):
            row = [(centre+sign*(612.-i/11.*396.), -6110.+37.*sin(i*2.4)) for i in range(12)]
            points = [centre+sign*d for d in range(170,658,4)]
            for a,b in zip(row,row[1:]):
                points.extend((a[0]+b[0])*.5+offset for offset in (-.001,0.,.001))
            for x in points:
                for y in range(-6190,-6029,3):
                    nearest = min(hypot(x-px,y-py) for px,py in row)
                    self.assertAlmostEqual(xili_stems.footprint(centre,x,y), min(38.,nearest), places=6)

    def test_segmented_pool_edges(self):
        log = SHOAL + PAVING
        check.inspect_springs("pond", log, edition="Xili")
        for field in ("pools=9", "stones=714", "triangles=39984", "bank=M_XiliBank", "M_XiliWater",
                      "count=45", "JC_TEMPLE_WALK", "collision=0"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                check.inspect_springs("pond", log.replace(field,"missing"), edition="Xili")
        with self.assertRaises(ValueError):
            check.inspect_springs("old", log.replace("M_XiliWater","M_HanfangWater"))
        with self.assertRaises(ValueError):
            check.inspect_springs("reload", log + PAVING, edition="Xili")

    def test_autumn_geometry(self):
        for faces, current in ((1359704, False), (1453256, True)):
            fixture = (CYPRESS + ROUTE).replace("1173524", str(faces))
            check.inspect_garden("trees", fixture, ("walk", "court"), puying=True, qiuzhi=current)
            with self.assertRaises(ValueError):
                check.inspect_garden("trees", fixture, ("walk", "court"), puying=True, qiuzhi=not current)

    def test_flower_border(self):
        previous = GRASS.replace("M_QiyeLeaf", "M_PuyingLeaf") + line(1, "JC_PUYING tufts=225 blades=2475 sheaths=900 heads=165")
        heads = line(1, "JC_YEJU stems=118 flowers=118 buds=118")
        current = previous.replace("M_PuyingLeaf", "M_YejuLeaf") + heads
        check.inspect_grass("flowers", current, puying=True, yeju=True)
        for bad in (previous, previous+heads, current+heads, current.replace("buds=118","buds=117")):
            with self.assertRaises(ValueError):
                check.inspect_grass("mixed", bad, puying=True, yeju=True)
        with self.assertRaises(ValueError):
            check.inspect_garden("old", (CYPRESS+ROUTE).replace("1173524","1453256"),
                                 ("walk","court"), puying=True, qiuzhi=True, yeju=True)

    def test_reflected_autumn_trees(self):
        pools = SHOAL.replace("M_XiliWater", "M_QiuyingWater") + PAVING
        table = line(1, "JC_QIUYING pools=9 profile=1281x3 material=M_QiuyingWater")
        check.inspect_springs("trees", pools+table, edition="Qiuying")
        for bad in (pools, pools + table.replace("QIUYING", "YANBO"), pools + table*2,
                    pools.replace("M_QiuyingWater", "M_YanboWater") + table):
            with self.assertRaises(ValueError):
                check.inspect_springs("mixed", bad, edition="Qiuying")

    def test_reflected_gates(self):
        pools = SHOAL.replace("M_XiliWater", "M_YanboWater") + PAVING
        table = line(1, "JC_YANBO pools=9 profile=1281x3 material=M_YanboWater")
        check.inspect_springs("new", pools + table, edition="Yanbo")
        for bad in (pools, pools + table.replace("YANBO", "YUNBO"), pools + table*2,
                    pools.replace("M_YanboWater", "M_YunboWater") + table):
            with self.assertRaises(ValueError):
                check.inspect_springs("mixed", bad, edition="Yanbo")
        with self.assertRaises(ValueError):
            check.inspect_springs("old", pools + table, edition="Yunbo")

    def test_reflected_hills(self):
        pools = SHOAL.replace("M_XiliWater", "M_YunboWater") + PAVING
        table = line(1, "JC_YUNBO pools=9 profile=1281x3 material=M_YunboWater")
        check.inspect_springs("new", pools + table, edition="Yunbo")
        for bad in (pools, pools + table*2, pools + table.replace("1281", "1280"),
                    pools + table.replace("pools=9", "pools=8"), SHOAL + PAVING + table):
            with self.assertRaises(ValueError):
                check.inspect_springs("mixed", bad, edition="Yunbo")
        with self.assertRaises(ValueError):
            check.inspect_springs("old", SHOAL + PAVING + table, edition="Xili")

    def test_walk_preparation(self):
        for bad in (SPRINGS + PREPARED, SPRINGS.replace(PREPARED, ""),
                    SPRINGS.replace("jobs=10", "jobs=9"), SPRINGS.replace("M_BaiguBark", "M_Bark"),
                    SPRINGS.replace("entry=7", "entry=11"), SPRINGS.replace("50.912", "5.91")):
            with self.subTest(log=bad), self.assertRaises(ValueError):
                check.inspect_springs("walk", bad)

    def test_crossing(self):
        note=line(10,"JC_RUBBING id=0 count=1 new=1")
        start=line(10,"JC_WALK stage=0 p=X=-28205.7 Y=-484.1 Z=3692.15")
        end=line(20,"JC_WALK stage=1 p=X=-20193.2 Y=-1.9 Z=3692.15")
        check.inspect_crossing("run",note+start+end)
        check.inspect_crossing("sneak",start+end)
        for bad in (start+end,note+note+start+end,start+note+end,note+end+start,
                    note+start+end.replace("-20193.2","-25100"),note+start+end.replace("3692","3650")):
            with self.assertRaises(ValueError):
                check.inspect_crossing("run",bad)
        with self.assertRaises(ValueError):
            check.inspect_crossing("sneak",note+start+end)

    def test_paper_motion(self):
        poses = (line(1, "JC_YINGLING x=-19800.0 y=0.0 z=3611.47 nx=-1.0000 ny=-0.0045 roll=-0.0027")
                 + line(31, "JC_YINGLING x=-19800.0 y=0.0 z=3614.97 nx=-0.9962 ny=-0.0871 roll=-0.0231"))
        check.inspect_paper_motion("moving", poses)
        for old, new in (("-19800.0","-19850.0"), ("-0.9962","0.9962"), ("3614.97","3620"),
                         ("-0.0231","0.0231"), ("-0.0045","-0.0871")):
            with self.assertRaises(ValueError):
                check.inspect_paper_motion("bad", poses.replace(old,new))
        old = PAVING + APRON.replace("M_YinglingWater","M_JianboWater")
        check.inspect_apron("legacy", old, legacy=True)
        with self.assertRaises(ValueError):
            check.inspect_apron("wrong", old)

    def test_wall_tiles(self):
        check.inspect_walls("walk", PAVING + WALLS)
        check.inspect_walls("old", PAVING, legacy=True)
        for bad in ("", WALLS*2, WALLS.replace("walls=14","walls=13"), WALLS.replace("344","343"),
                    WALLS.replace("collision=0","collision=1"), WALLS.replace("shadow=0","shadow=1"),
                    WALLS + "missing usage flag InstancedStaticMeshes", WALLS.replace("M_YuyuanLime","M_Plaster")):
            with self.assertRaises(ValueError):
                check.inspect_walls("walk", PAVING + bad)
        with self.assertRaises(ValueError):
            check.inspect_walls("old", PAVING + WALLS, legacy=True)

    def test_outdoor_lamps(self):
        check.inspect_lamps("legacy", PAVING, legacy=True)
        check.inspect_lamps("road", PAVING + LAMPS)
        for bad in ("", LAMPS*2, LAMPS.replace("shadow=51","shadow=0"),
                    LAMPS.replace("lamps=51","lamps=50"), LAMPS.replace("collision=0","collision=1")):
            with self.assertRaises(ValueError):
                check.inspect_lamps("road", PAVING + bad)

    def test_roof_shadows(self):
        check.inspect_roofs("walk", PAVING + ROOFS)
        for bad in ("", ROOFS*2, ROOFS.replace("groups=2","groups=1"), ROOFS.replace("instances=9","instances=8")):
            with self.assertRaises(ValueError):
                check.inspect_roofs("walk", PAVING + bad)

    def test_cast_brass(self):
        cast, plinth = CAST_GUI, PLINTH
        for rounds in (1, 2):
            check.inspect_apron("cast", (PAVING + plinth + cast) * rounds, wenjin=True, zhuzi=True)
        for bad in (WENJIN, WENJIN + cast, plinth, plinth + cast * 2,
                    plinth + cast.replace("456", "455"), plinth + cast.replace("264", "256"),
                    plinth + cast.replace("M_ZhuziBrass", "M_WenjinBrass"),
                    plinth + cast.replace("collision=0", "collision=1")):
            with self.assertRaises(ValueError):
                check.inspect_apron("cast", PAVING + bad, wenjin=True, zhuzi=True)
        with self.assertRaises(ValueError):
            check.inspect_apron("old", PAVING + WENJIN + cast, wenjin=True)

    def test_apron(self):
        first = line(2, "JC_JIANBO_STEP slot=0 x=-388.1 y=-48.1")
        second = line(3, "JC_JIANBO_STEP slot=1 x=-293.4 y=-48.1")
        check.inspect_apron("still", PAVING + APRON)
        check.inspect_apron("play", PAVING + APRON + first + second, crossing=True)
        check.inspect_apron("stage", PAVING + JINGLAN + first + second, crossing=True, jinglan=True)
        check.inspect_apron("stage", PAVING + WENJIN + first + second, crossing=True, wenjin=True)
        for wrong in (JINGLAN, WENJIN*2, WENJIN.replace("M_WenjinBrass","MI_Gold"),
                      WENJIN.replace("M_WenjinStone","MI_Ink"),
                      WENJIN.replace("count=2","count=0"), WENJIN.replace("count=7","count=6"),
                      WENJIN.replace("collision=0","collision=1"), WENJIN.replace("M_WenjinWater","M_JinglanWater")):
            with self.assertRaises(ValueError):
                check.inspect_apron("stage", PAVING + wrong, wenjin=True)
        for wrong in (APRON, JINGLAN*2, JINGLAN.replace("collision=0","collision=1"),
                      JINGLAN.replace("796x1008","798x1008")):
            with self.assertRaises(ValueError):
                check.inspect_apron("stage", PAVING + wrong, jinglan=True)
        with self.assertRaises(ValueError):
            check.inspect_apron("stage", PAVING + JINGLAN + first, crossing=True, jinglan=True)
        for bad in ("", APRON*2, APRON.replace("collision=0","collision=1"), APRON.replace("M_YinglingWater","M_Spring")):
            with self.assertRaises(ValueError):
                check.inspect_apron("still", PAVING + bad)
        for bad in ("", first, second + first, first + first, first + second.replace("-48.1", "501.2")):
            with self.assertRaises(ValueError):
                check.inspect_apron("play", PAVING + APRON + bad, crossing=True)

    def test_missed_echo_timeline(self):
        from jinglan_check import timeline
        trace = line(65, "JC_MOTION 3 aim=23") + line(187, "JC_MOTION 2 aim=-1")
        for frame in range(180):
            bits = sum(bit for start, bit in ((1,1),(9,2),(129,4)) if frame >= start)
            warning = ((69-frame) if frame<69 else (129-frame))/30 if 9<=frame<129 else 0.
            trace += line(frame+61, f"JC_JINGLAN_VIEW frame={frame} lessons={bits} life=100 warning={warning:.4f} lock=23")
        trace += line(241, "JC_JINGLAN_END frames=180")
        pulses = "".join(line(tick, f"JC_JINGLAN_PULSE x=-105.0 y=0.0 time={(tick-129)/30:.4f}")
                         for tick in range(130,160))
        reset = line(160, "JC_JINGLAN_PULSE x=-105.0 y=0.0 time=-1.0000")
        good = trace + pulses + reset
        self.assertEqual(timeline(trace, False), timeline(good, True))
        for bad in (trace, trace+pulses, good+reset, good.replace("life=100","life=99",1),
                    good.replace("x=-105","x=-104",1),good.replace("time=0.0333","time=0.0000"),
                    good.replace("frame=69 lessons=3","frame=69 lessons=7")):
            with self.assertRaises(ValueError):
                timeline(bad, True)

    def test_litter(self):
        old = GRASS.replace(LITTER, "").replace("M_QiyeLeaf", "M_QingluGrass")
        check.inspect_grass("old", old, old_litter=True)
        check.inspect_roots("old", PAVING+ROOTS.replace("29760", "23280"), old_litter=True)
        for bad in (old, GRASS.replace(LITTER, ""), GRASS+LITTER,
                    GRASS.replace("1148", "1147"), GRASS.replace("36", "35")):
            with self.assertRaises(ValueError):
                check.inspect_grass("mixed", bad)
        previous = (CYPRESS + ROUTE).replace("1173524", "1012130")
        check.inspect_garden("old", previous, ("walk","court"), old_litter=True)
        with self.assertRaises(ValueError):
            check.inspect_garden("mixed", previous, ("walk","court"))

    def test_distant_range(self):
        check.inspect_range("current", RANGE)
        check.inspect_range("old", "", active=False)
        for bad in ("", RANGE*2, RANGE.replace("ready=1","ready=0"), RANGE.replace("53760", "0")):
            with self.assertRaises(ValueError):
                check.inspect_range("mixed", bad)
        with self.assertRaises(ValueError):
            check.inspect_range("old", RANGE, active=False)

    def test_wet_reeds(self):
        current = GRASS.replace("M_QiyeLeaf", "M_PuyingLeaf") + line(1, "JC_PUYING tufts=225 blades=2475 sheaths=900 heads=165")
        check.inspect_grass("current", current, puying=True)
        for bad in (GRASS, current.replace("165", "164"), current.replace("M_PuyingLeaf", "M_QiyeLeaf")):
            with self.assertRaises(ValueError):
                check.inspect_grass("mixed", bad, puying=True)

    def test_grass(self):
        check.inspect_grass("walk", ROOTS + GRASS)
        for bad in ("", GRASS*2, GRASS.replace("41 ", "40 "), GRASS.replace("2870", "2800"),
                    GRASS.replace("10 ", "9 "), GRASS.replace("M_QiyeLeaf", "M_QuantingLeaf")):
            with self.assertRaises(ValueError):
                check.inspect_grass("walk", ROOTS + bad)
        previous = (CYPRESS + ROUTE).replace("1173524", "938658")
        check.inspect_garden("old", previous, ("walk","court"), old_grass=True)
        with self.assertRaises(ValueError):
            check.inspect_garden("mixed", previous, ("walk","court"))

    def test_root_beds(self):
        check.inspect_roots("walk",PAVING+ROOTS)
        for bad in ("",ROOTS*2,ROOTS.replace("20 ","19 "),ROOTS.replace("materials=3","materials=2"),ROOTS.replace("invalid=0","invalid=1")):
            with self.assertRaises(ValueError):
                check.inspect_roots("walk",PAVING+bad)
        previous=(CYPRESS+ROUTE).replace("1173524","915378")
        check.inspect_garden("old",previous,("walk","court"),old_roots=True)
        with self.assertRaises(ValueError):
            check.inspect_garden("mixed",previous,("walk","court"))

    def test_wet_ginkgo_cook(self):
        root = Path(__file__).resolve().parents[2]
        cook = (root / "Config/DefaultGame.ini").read_text().splitlines()
        self.assertEqual(cook.count('+DirectoriesToAlwaysCook=(Path="/Game/Piaoxing")'), 1)
        source = (root / "Source/JinCi/TempleWalk.cpp").read_text()
        for asset in ("M_PiaoxingWater", "M_PiaoxingLeaf", "M_HuilanWater"):
            with self.subTest(asset=asset):
                self.assertIn(f'"/Game/Piaoxing/{asset}.{asset}"', source)
                self.assertTrue((root / "Content/Piaoxing" / (asset + ".uasset")).is_file())

    def test_shequ(self):
        first,upper=SHEQU_FAN,SHEQU
        flags=dict(chengli=True,piaoxing=True,huilan=True,shequ=True)
        check.inspect_channels("walk",upper+PAVING+first,**flags)
        for bad in (upper+HUILAN,CHENGLI+first,CHENGLI+HUILAN):
            with self.assertRaises(ValueError):
                check.inspect_channels("walk",bad+PAVING,**flags)

    def test_cross_waves(self):
        base = CHENGLI + PAVING
        check.inspect_channels("gate", base + HUILAN, chengli=True, piaoxing=True, huilan=True)
        for bad in (PIAOXING, HUILAN*2, HUILAN.replace("-27900", "-26400"), ""):
            with self.assertRaises(ValueError):
                check.inspect_channels("gate", base + bad, chengli=True, piaoxing=True, huilan=True)
        with self.assertRaises(ValueError):
            check.inspect_channels("old", base + HUILAN, chengli=True, piaoxing=True)
        with self.assertRaises(ValueError):
            check.inspect_channels("old", base, chengli=True, huilan=True)

    def test_wet_ginkgo(self):
        base = CHENGLI + PAVING
        check.inspect_channels("gate", (base + PIAOXING)*2, chengli=True, piaoxing=True)
        for bad in ("", PIAOXING*2, PIAOXING.replace("-27900", "-26400"),
                    PIAOXING.replace("collision=0", "collision=1"), PIAOXING.replace("468", "469"),
                    PIAOXING.replace("M_PiaoxingWater", "M_ChengliWater")):
            with self.assertRaises(ValueError):
                check.inspect_channels("gate", base + bad, chengli=True, piaoxing=True)
        with self.assertRaises(ValueError):
            check.inspect_channels("old", base + PIAOXING, chengli=True)

    def test_channel_refraction(self):
        check.inspect_channels("gate", (CHENGLI + PAVING) * 2, chengli=True)
        for bad in (QUYING, STREAMS, CHENGLI*2, CHENGLI.replace("traces=16", "traces=15"),
                    CHENGLI.replace("channels=3", "channels=2")):
            with self.assertRaises(ValueError):
                check.inspect_channels("gate", bad + PAVING, chengli=True)
        with self.assertRaises(ValueError):
            check.inspect_channels("prior", CHENGLI + PAVING, quying=True)

    def test_near_bank_reflections(self):
        check.inspect_channels("today", (QUYING + PAVING) * 2, quying=True)
        for bad in (STREAMS, QUYING + STREAMS, QUYING.replace("traces=16", "traces=14"),
                    QUYING.replace("channels=3", "channels=2"), QUYING + QUYING):
            with self.assertRaises(ValueError):
                check.inspect_channels("today", bad + PAVING, quying=True)
        with self.assertRaises(ValueError):
            check.inspect_channels("prior", QUYING + PAVING)

    def test_channels(self):
        check.inspect_channels("walk", STREAMS + PAVING)
        for field in ("channels=3", "traces=16", "M_SuhenWater"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                check.inspect_channels("walk", STREAMS.replace(field, "missing") + PAVING)
        for bad in ("", STREAMS, PAVING, STREAMS + PAVING * 2):
            with self.assertRaises(ValueError):
                check.inspect_channels("walk", bad)

    def test_channel_edging(self):
        lengths = [3680, 1260, 1260, 18560]
        lengths_along_road = 2*sum(round(length/184) for length in lengths)
        pieces = lengths_along_road + 6*8
        faces = pieces*(8*5 + 2*8)
        self.assertIn(f"pieces={pieces} triangles={faces}", CHENTONG)
        check.inspect_paving("gate", (PAVING + CHENTONG)*2, chentong=True)
        for field in ("sections=4", "edges=6", "pieces=318", "triangles=17808", "M_WenjinBrass", "invalid=0"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                check.inspect_paving("gate", PAVING + CHENTONG.replace(field, "wrong"), chentong=True)
        for bad in ("", CHENTONG*2):
            with self.assertRaises(ValueError):
                check.inspect_paving("gate", PAVING + bad, chentong=True)
        with self.assertRaises(ValueError):
            check.inspect_paving("legacy", PAVING + CHENTONG)

    def test_channel_coping(self):
        stones = 6*(8+2*15)
        faces = stones*12*(2*3+1)
        self.assertIn(f"stones={stones} triangles={faces}", QUSHI)
        path = PAVING + CHENTONG
        check.inspect_paving("gate", (path + QUSHI)*2, chentong=True, qushi=True)
        for field in ("sections=4", "stones=228", "triangles=19152", "M_XiliBank", "invalid=0"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                check.inspect_paving("gate", path + QUSHI.replace(field, "wrong"), chentong=True, qushi=True)
        for bad in ("", QUSHI*2):
            with self.assertRaises(ValueError):
                check.inspect_paving("gate", path + bad, chentong=True, qushi=True)
        with self.assertRaises(ValueError):
            check.inspect_paving("legacy", path + QUSHI, chentong=True)
        with self.assertRaises(ValueError):
            check.inspect_paving("missing trim", PAVING + QUSHI, qushi=True)

    def test_wet_ramp(self):
        count = 6*(8+2*15)
        self.assertIn(f"slopes={count} triangles={count*(5-1)*(4-1)*2}", RUNPO)
        path = PAVING + CHENTONG + QUSHI
        def verify(log):
            check.inspect_paving("bank", log, chentong=True, qushi=True, runpo=True)
        verify((path + RUNPO)*2)
        for field in ("slopes=228", "triangles=5472", "M_XiliBank", "invalid=0"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                verify(path + RUNPO.replace(field, "wrong"))
        for bad in (path, path + RUNPO*2, path*2 + RUNPO):
            with self.assertRaises(ValueError):
                verify(bad)
        with self.assertRaises(ValueError):
            check.inspect_paving("legacy", path + RUNPO, chentong=True, qushi=True)
        with self.assertRaises(ValueError):
            check.inspect_paving("no coping", PAVING + CHENTONG + RUNPO, chentong=True, runpo=True)

    def test_paving(self):
        check.inspect_paving("walk", PAVING)
        for field in ("strips=10", "slabs=1834", "triangles=73360", "supports=136", "ready=1"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                check.inspect_paving("walk", PAVING.replace(field, "missing"))
        for missing in ("", *PAVING.splitlines()):
            with self.assertRaises(ValueError):
                check.inspect_paving("walk", missing)

    def test_canopy_array_is_opt_in(self):
        layers=SPRINGS.replace("M_LintingGrove","M_XingmuGrove")
        check.inspect_springs("layers",layers,xingmu=True)
        with self.assertRaisesRegex(ValueError,"树冠材质"):
            check.inspect_springs("original",layers)
        with self.assertRaisesRegex(ValueError,"树冠材质"):
            check.inspect_springs("layers",SPRINGS,xingmu=True)

    def test_springs(self):
        check.inspect_springs("walk", SPRINGS)
        for field in ("count=9", "count=45", "SM_QuantingLily", "collision=0", "workers=1",
                      "M_HanfangWater", "M_QuantingLeaf", "nonblocking=20", "count=20",
                      "SM_BaiyinCypress", "M_LintingGrove"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                check.inspect_springs("walk", SPRINGS.replace(field, "missing"))
        historic = SPRINGS.replace("M_BaiguBark", "M_LintingBark")
        check.inspect_springs("old bark", historic, edition="Hanfang")
        with self.assertRaises(ValueError):
            check.inspect_springs("wrong bark", historic)
        linting = historic.replace("M_HanfangWater","M_LintingWater")
        check.inspect_springs("linting", linting, edition="Linting")
        with self.assertRaises(ValueError):
            check.inspect_springs("unexpected fallback", linting)
        baiyin = linting.replace(PREPARED.replace("M_BaiguBark", "M_LintingBark"), "").replace("M_Linting", "M_Baiyin")
        check.inspect_springs("baiyin", baiyin, edition="Baiyin")
        with self.assertRaises(ValueError):
            check.inspect_springs("wrong edition", baiyin)
        previous = TREES.replace("SM_BaiyinCypress", "SM_QingboCypress").replace("M_LintingGrove", "M_Spray")
        quanting = SPRINGS.replace(TREES + PREPARED, previous).replace("M_HanfangWater", "M_QuantingWater")
        check.inspect_springs("previous", quanting, edition="Quanting")
        with self.assertRaises(ValueError):
            check.inspect_springs("mixed", SPRINGS.replace(TREES, previous))
        legacy = (previous + line(1, "JC_QUANTING_POOLS count=9 material=M_Spring")
                  + line(1, "JC_QUANTING_ZONE zone=walk workers=0 material=M_QingboLeaf"))
        check.inspect_springs("baseline", legacy, edition="Qingbo")
        with self.assertRaises(ValueError):
            check.inspect_springs("walk", SPRINGS + legacy)

    def test_column_display_and_collision(self):
        for bad in ("", line(0, "JC_CHILONG baseline original=1"),
                    COLUMNS.replace("meshes=8", "meshes=7"), COLUMNS.replace("collision=0", "collision=1"),
                    COLUMNS.replace("original=0", "original=1"), COLUMNS.replace("preserved=1", "preserved=0")):
            with self.subTest(columns=bad), self.assertRaisesRegex(ValueError, "盘龙柱"):
                self.log(ROUTE, columns=bad)
                check.inspect_log("route")

    def test_cypress_pair(self):
        baseline = line(0, "JC_QINIAN baseline original=1")
        for bad in ("", baseline, CYPRESS.replace("collision=0","collision=1"),
                    CYPRESS.replace("original=0","original=1"), CYPRESS.replace("meshes=3","meshes=2")):
            with self.subTest(tree=bad), self.assertRaisesRegex(ValueError, "古柏"):
                check.inspect_garden("route", bad+ROUTE, ("walk","court"))
        check.inspect_garden("oldtree",baseline+COURT+BEDS,("court",),old_tree=True)
        with self.assertRaisesRegex(ValueError, "古柏"):
            check.inspect_garden("oldtree",CYPRESS+COURT+BEDS,("court",),old_tree=True)

    def test_cistern_waterline(self):
        room = line(5, "JC_TARN original=0 piers=20 screens=16 supports=51 wet=5 water=M_HanguangWater")
        tarn = room.replace("M_HanguangWater","M_TarnWater")
        old = line(6, "JC_TARN original=1 piers=0 screens=0 supports=0 wet=0 water=M_AbyssWater")
        levels = "".join(line(i+10, f"JC_TARN_LINE level={z}") for i,z in enumerate((240,110,-30)))
        check.inspect_tarn("portraits", room+room+levels, levels=True)
        check.inspect_tarn("oldhanguang", tarn+levels, water="M_TarnWater", levels=True)
        check.inspect_tarn("oldtarn", old, water="M_AbyssWater")
        for invalid in ("", old, room+old, room.replace("wet=5","wet=4"), room.replace("51","50"),
                        tarn, room+tarn, room.replace("M_HanguangWater","M_AbyssWater")):
            with self.subTest(invalid=invalid), self.assertRaisesRegex(ValueError, "听水潭"):
                check.inspect_tarn("portraits", invalid+levels, levels=True)
        with self.assertRaisesRegex(ValueError, "三档水位"):
            check.inspect_tarn("portraits", room+levels.replace("-30","30"), levels=True)

    def test_cistern_creature(self):
        current = line(5, check.MIRE)
        chenyuan = line(8, check.CHENYUAN)
        deep = line(10, check.DEEP)
        old = line(15, "JC_MIRE mesh=SK_Abyss bones=25 limbs=4 collision=0 faces=309158")
        check.inspect_newt("cistern", current+current)
        check.inspect_newt("oldchenyuan", chenyuan, "SK_Chenyuan")
        check.inspect_newt("olddeep", deep, "SK_Deep")
        check.inspect_newt("oldabyss", old, "SK_Abyss")
        for invalid in ("", chenyuan, current+chenyuan, deep, old, current+old, current+deep, current.replace("limbs=4", "limbs=3"),
                        current.replace("collision=0","collision=1"), current.replace("faces=","faces=9")):
            with self.subTest(invalid=invalid), self.assertRaisesRegex(ValueError, "巨鲵"):
                check.inspect_newt("cistern", invalid)

    def test_stair_arch(self):
        flight=line(0,"JC_GONGJI mesh=SM_GongjiFlight flights=4 aligned=100 collision=0")
        check.inspect_gongji("current",flight)
        route=(flight+line(1,"JC_DRAINED")+line(2,"JC_RUBBING id=3 count=4 new=1")+
               line(2,"JC_RUBBING id=3 count=4 new=0")+line(2,"JC_STEP 28 X=1625.0 Y=-1900.0 Z=-607.85"))
        check.inspect_gongji("run",route,revisit=True)
        for a,b in (("JC_DRAINED",""),("new=0","new=1"),("count=4","count=5"),
                    ("1625.0","1545.0"),("-607.85","-589.1")):
            with self.assertRaises(ValueError):
                check.inspect_gongji("run",route.replace(a,b),revisit=True)
        check.inspect_gongji("original","",enabled=False)
        for invalid in ("",flight+flight,flight.replace("Gongji","Baijie"),flight.replace("=4","=3"),
                        flight.replace("100","99"),flight.replace("collision=0","collision=1")):
            with self.assertRaisesRegex(ValueError,"拱基"):
                check.inspect_gongji("broken",invalid)
        with self.assertRaises(ValueError):
            check.inspect_gongji("original",flight,enabled=False)

    def test_gate_water(self):
        layer=line(0,"JC_LIANBO sheet=M_Shoulan x=1450.0 y=1925.0 lift=0.75 collision=0")
        start=line(10,"JC_LIANBO_SHOW active=1 tide=-225.5")
        end=line(16,"JC_LIANBO_SHOW active=0 tide=-709.1")
        log=layer+start+end
        check.inspect_lianbo("new",log,travel=True)
        original=log.replace("M_Shoulan","M_Lianbo")
        check.inspect_lianbo("original",original,travel=True,deferred=False)
        with self.assertRaises(ValueError):
            check.inspect_lianbo("unexpected fallback",original,travel=True)
        with self.assertRaises(ValueError):
            check.inspect_lianbo("wrong baseline",log,deferred=False)
        check.inspect_lianbo("old","",enabled=False)
        for broken in ("",layer,layer+start,layer+end+start,log.replace("-225.5","-212.5"),
                       log.replace("-709.1","-690.0"),log.replace("0.75","0.15"),log.replace("collision=0","collision=1")):
            with self.assertRaises(ValueError):
                check.inspect_lianbo("broken",broken,travel=True)
        with self.assertRaises(ValueError):
            check.inspect_lianbo("old",log,enabled=False)

    def test_canal_crest(self):
        cap=line(0,"JC_CHULAN roof=SM_Chulan top=-214.13 collision=0")
        check.inspect_chulan("new",cap)
        check.inspect_chulan("old","",enabled=False)
        for broken in ("",cap*2,cap.replace("-214.13","-298.00"),cap.replace("collision=0","collision=1")):
            with self.assertRaises(ValueError):
                check.inspect_chulan("broken",broken)
        with self.assertRaises(ValueError):
            check.inspect_chulan("old",cap,enabled=False)

    def test_bank_pockets(self):
        pockets = "".join(line(0,f"JC_SHIXI mesh=SM_Shixi{i} top=-64{i}.10 collision=0") for i in range(8))
        self.assertEqual(len(check.inspect_shixi("new",pockets)),8)
        self.assertEqual(check.inspect_shixi("old","",enabled=False),[])
        for broken in ("",pockets*2,pockets.replace("Shixi6","Shixi1"),
                       pockets.replace("640.10","710.00"),pockets.replace("collision=0","collision=1")):
            with self.assertRaises(ValueError):
                check.inspect_shixi("broken",broken)
        with self.assertRaises(ValueError):
            check.inspect_shixi("old",pockets,enabled=False)

    def test_side_door_layout(self):
        door = line(0,"JC_YINGUI entry=X=1450.000 Y=2130.000 Z=-700.000 "
                      "exit=X=1450.000 Y=1890.000 Z=-700.000 range=174 "
                      "arch=X=1450.000 Y=2225.000 Z=-700.000 lamps=2")
        check.inspect_yingui("new",door)
        check.inspect_yingui("old","",enabled=False)
        for broken in ("",door*2,door.replace("1890","2130"),door.replace("174","250"),
                       door.replace("lamps=2","lamps=1"),door.replace("2225","1900")):
            with self.assertRaises(ValueError):
                check.inspect_yingui("broken",broken)
        with self.assertRaises(ValueError):
            check.inspect_yingui("old",door,enabled=False)

    def test_ebb_plants(self):
        plants = "".join(line(0, f"JC_TINGPU mesh=SM_Tingpu{i} top=-64{i}.40 collision=0") for i in range(4))
        self.assertEqual(check.inspect_tingpu("new", plants), [-640.4,-641.4,-642.4,-643.4])
        self.assertEqual(check.inspect_tingpu("old", "", enabled=False), [])
        flowering=plants.replace("SM_Tingpu","SM_Zesui")
        ranged=plants.replace("SM_Tingpu","SM_Suijing")
        self.assertEqual(check.inspect_tingpu("ranged",ranged,ranges=True),[-640.4,-641.4,-642.4,-643.4])
        curved=ranged.replace("SM_Suijing","SM_Shuye")
        self.assertEqual(check.inspect_tingpu("curved",curved,shuye=True),[-640.4,-641.4,-642.4,-643.4])
        for broken in (ranged,curved.replace("Shuye2","Suijing2"),curved.replace("collision=0","collision=1")):
            with self.assertRaises(ValueError):
                check.inspect_tingpu("broken",broken,shuye=True)
        for broken in (flowering,ranged.replace("Suijing3","Zesui3"),ranged.replace("collision=0","collision=1")):
            with self.assertRaises(ValueError):
                check.inspect_tingpu("broken",broken,ranges=True)
        self.assertEqual(check.inspect_tingpu("new",flowering,flowers=True),[-640.4,-641.4,-642.4,-643.4])
        for broken in (plants,flowering.replace("Zesui2","Tingpu2"),flowering.replace("collision=0","collision=1")):
            with self.assertRaises(ValueError):
                check.inspect_tingpu("broken",broken,flowers=True)
        with self.assertRaises(ValueError):
            check.inspect_tingpu("baseline",flowering)
        for broken in ("", plants.replace("pu2", "pu1"), plants.replace("-643", "-800"),
                       plants.replace("collision=0", "collision=1"), plants+plants):
            with self.assertRaises(ValueError):
                check.inspect_tingpu("broken", broken)
        with self.assertRaises(ValueError):
            check.inspect_tingpu("old", plants, enabled=False)

    def test_west_joint_stems(self):
        sites=(623,758,795,929,1118,1164,1307,1483,1524,1646)
        rows=[line(1,f"JC_XIWEI i={i} x={-3061.25 if i<4 else -3074.7} y={y} size=17.1 "
                     f"vertices={264 if i%3==1 else 132} dx=0.41 low=153.75 high=167.2 invalid=0")
              for i,y in enumerate(sites)]
        good="".join(rows)
        check.inspect_west_grass(good,False)
        check.inspect_west_grass("",True)
        for bad in (good+rows[0],good[len(rows[0]):],good.replace("-3061.25","-3077.0",1),
                    good.replace("dx=0.41","dx=0.92",1),good.replace("low=153.75","low=152.3",1),
                    good.replace("invalid=0","invalid=1",1),good.replace("vertices=264","vertices=132",1)):
            with self.assertRaises(ValueError):
                check.inspect_west_grass(bad,False)
        with self.assertRaises(ValueError):
            check.inspect_west_grass(good,True)

    def test_cap_grass_clearance(self):
        base='-JinCiLanxiStudy\n'+line(0,'JC_YINPU material=M_YejuLeaf tris=27424 roots=375 tips=360 invalid=0 collision=0')
        old=base+'-JinCiOldLanxi\n'
        rows=[line(0,f'JC_LANXI x={x} y={y} roots={n} tips={n} rim={r} stem=0.27 spread={z} half=21.2')
              for x,y,n,r,z in ((-2998,662,30,.88,152.25),(-3037,662,20,.84,152.25),(-3061.25,526,20,.66,153.75))]
        good=base+''.join(rows)
        check.inspect_cap_grass(good,False)
        check.inspect_cap_grass(old,True)
        for bad in (base,good+rows[0],good.replace('0.66','0.75'),good.replace('0.88','1.0'),
                    good.replace('0.27','nan'),good.replace('153.75','152.85'),good.replace('526','525'),
                    good.replace('tips=20','tips=19'),good.replace('collision=0','collision=1'),
                    good.replace('half=21.2','half=33.54',1),good.replace('half=21.2','half=32.00',1),
                    good.replace('0.27','0.9'),good.replace('21.2','inf'),good+'-JinCiOldLanxi'):
            with self.assertRaises(ValueError):
                check.inspect_cap_grass(bad,False)
        with self.assertRaises(ValueError):
            check.inspect_cap_grass(old+rows[0],True)

    def test_south_grass_clearance(self):
        base='-JinCiLanxiStudy -JinCiNanxiStudy\n'+line(0,'JC_YINPU material=M_YejuLeaf tris=27424 roots=375 tips=360 invalid=0 collision=0')
        for x,y,n,r,z in ((-2998,662,30,.88,152.25),(-3037,662,20,.84,152.25),(-3061.25,526,20,.66,153.75)):
            base+=line(0,f'JC_LANXI x={x} y={y} roots={n} tips={n} rim={r} stem=0.27 spread={z} half=21.2')
        sites=((-2977.75,-452,40),(-2991.5,-662,30),(-3046,-478.6,20),(-3017,-478.6,20),
               (-2977.75,-578,30),(-3046,-785.5,20),(-3017,-785.5,20),(-2969.25,-1019.5,30),
               (-2991.5,-993,20),(-2969.25,-1211.26,30),(-3032,-1092.5,20))
        rows=[line(0,f'JC_NANXI i={i} x={x} y={y} roots={n} tips={n} low=131.72 high=175 gap=192 rim=0.81 bad=0')
              for i,(x,y,n) in enumerate(sites)]
        good=base+''.join(rows)
        check.inspect_south_grass(base+'-JinCiOldNanxi',True)
        check.inspect_south_grass(good,False)
        for bad in (base,good+rows[3],good.replace('-2977.75','-3010'),good.replace('low=131.72','low=129'),
                    good.replace('gap=192','gap=129'),good.replace('tips=40','tips=39'),
                    good.replace('rim=0.81','rim=1.01'),good.replace('high=175','high=nan'),
                    good.replace('bad=0','bad=1',1),good+'JC_NANXI_BLOCK',good+'-JinCiOldNanxi'):
            with self.assertRaises(ValueError):
                check.inspect_south_grass(bad,False)

    def test_return_stairs(self):
        stairs = line(0, "JC_BAIJIE flights=4 aligned=100")
        check.inspect_baijie("new", stairs)
        stone=line(1,"JC_JIAOPU stone=SM_JiaopuStone collision=0")
        walk=line(2,"JC_JIAOPU walk=SM_JiaopuWalkways collision=0 aligned=100")
        pair=stairs+stone+walk
        check.inspect_baijie("paired",pair,jiaopu=True)
        apron=pair.replace("SM_JiaopuWalkways","SM_XiguangWalkways")
        check.inspect_baijie("landing",apron,xiguang=True)
        end=apron.replace("SM_JiaopuStone","SM_ShouyanStone")
        check.inspect_baijie("return stones",end,xiguang=True)
        for bad in (end+"-JinCiOldShouyan",end.replace("SM_XiguangWalkways","SM_JiaopuWalkways")):
            with self.assertRaisesRegex(ValueError,"收沿"):
                check.inspect_baijie("wrong stone",bad)
        for bad in (pair,apron+"-JinCiOldXiguang",apron+walk,apron.replace("aligned=100","aligned=99")):
            with self.assertRaises(ValueError):
                check.inspect_baijie("wrong landing",bad,xiguang=True)
        for bad in (stairs,stairs+walk,stairs+stone,pair+"-JinCiOldJiaopu",
                    pair.replace("collision=0","collision=1"),pair.replace("SM_JiaopuStone","SM_ChengfangStone")):
            with self.assertRaisesRegex(ValueError,"角铺"):
                check.inspect_baijie("mixed",bad,jiaopu=True)
        check.inspect_baijie("old", "", enabled=False)
        for broken in ("", stairs.replace("=4", "=3"), stairs + stairs, stairs.replace("100", "99")):
            with self.assertRaises(ValueError):
                check.inspect_baijie("broken", broken)
        with self.assertRaises(ValueError):
            check.inspect_baijie("old", stairs, enabled=False)

    def test_gate_gauge(self):
        walk = line(0, "JC_TEMPLE_WALK pieces=1 supports=136 ready=1")
        asset = GAUGE
        check.inspect_quming("gate", (walk + asset) * 2)
        check.inspect_quming("old", walk, enabled=False)
        for bad in ("", walk, asset, walk + asset * 2, walk * 2 + asset,
                    *(walk + asset.replace(tag, "bad") for tag in ("SM_Quming", "slots=2", "collision=0", "shadow=1"))):
            with self.assertRaises(ValueError):
                check.inspect_quming("gate", bad)
        with self.assertRaises(ValueError):
            check.inspect_quming("old", walk + asset, enabled=False)

    def test_ink_plates(self):
        assets=line(0,"JC_LIUMO atlas=1 plates=6 silk=3")
        trail=assets+"".join(line(i,f"JC_RUBBING id={i} count={i+1} new=1")+
                              line(i,f"JC_LIUMO_PAPER id={i} ink=1 visible=1") for i in range(6))
        check.inspect_liumo("ready",assets)
        check.inspect_liumo("complete",trail,collect=True)
        for broken in (trail.replace("atlas=1","atlas=0"),trail.replace("plates=6","plates=5"),
                       trail.replace("silk=3","silk=-1"),trail.replace("id=4 ink=1","id=4 ink=0"),
                       trail.replace("visible=1","visible=0"),trail.replace("new=1","new=0"),
                       assets+line(0,"JC_LIUMO_PAPER id=0 ink=1 visible=1")+trail[len(assets):]):
            with self.assertRaises(ValueError):
                check.inspect_liumo("broken",broken,collect=True)

    def test_ink_follows_manual_and_auto(self):
        archive=line(0,"JC_LIUMO atlas=1 plates=6 silk=3")
        first=line(61,"JC_LIUMO_PAPER id=0 ink=1 visible=1")
        second=line(61,"JC_LIUMO_PAPER id=1 ink=1 visible=1")
        manual=line(181,"JC_LIUMO_PAPER id=1 ink=0 visible=1")
        resume=line(241,"JC_LIUMO_PAPER id=1 ink=1 visible=1")
        check.inspect_liumo_restore(archive+first+second+manual+resume)
        for tail in (resume,manual,manual+manual,manual+first,resume+manual):
            with self.assertRaises(ValueError):
                check.inspect_liumo_restore(archive+first+second+tail)

    def test_pond_bed(self):
        bed = line(0, "JC_ZEMAI bed=M_ZemaiBed top=-700.0 walkable=1 bound=1")
        check.inspect_zemai("new", bed)
        contact = bed.replace("M_ZemaiBed","M_QianhenBed")
        check.inspect_zemai("contact",contact,contact=True)
        arch=contact.replace("M_QianhenBed","M_GongyingBed")
        check.inspect_zemai("arch",arch,arch=True)
        tracks=arch.replace("M_GongyingBed","M_NizongBed")
        check.inspect_zemai("tracks",tracks,arch=True,tracks=True)
        with self.assertRaises(ValueError):
            check.inspect_zemai("fallback",arch,arch=True,tracks=True)
        for broken in (bed, contact, arch.replace("bound=1","bound=0"),arch.replace("walkable=1","walkable=0")):
            with self.assertRaises(ValueError):
                check.inspect_zemai("broken",broken,arch=True)
        for broken in (bed, contact.replace("bound=1","bound=0"), contact.replace("walkable=1","walkable=0")):
            with self.assertRaises(ValueError):
                check.inspect_zemai("broken",broken,contact=True)
        check.inspect_zemai("old", "", enabled=False)
        for broken in ("", bed.replace("-700", "-710"), bed + bed, bed.replace("=1", "=0"),
                       bed.replace("M_ZemaiBed", "M_Silt")):
            with self.assertRaises(ValueError):
                check.inspect_zemai("broken", broken)
        with self.assertRaises(ValueError):
            check.inspect_zemai("old", bed, enabled=False)

    def test_bridge_tide(self):
        stone = line(0, "JC_YURUN surfaces=3 material=M_YurunStone")
        check.inspect_yurun("new", stone)
        check.inspect_yurun("old", "", enabled=False)
        for broken in ("", stone.replace("=3", "=2"), stone + stone, stone.replace("Yurun", "YuZhao")):
            with self.assertRaises(ValueError):
                check.inspect_yurun("broken", broken)
        with self.assertRaises(ValueError):
            check.inspect_yurun("old", stone, enabled=False)

    def test_bridge_guide(self):
        seals = line(0, "JC_ZHIJIN seals=3 triangles=2728 collision=0")
        show = line(2, "JC_ZHIJIN_SHOW visible=1 open=1")
        panel = line(3, "JC_ZHIJIN_HUD mask=0")
        trip = seals + line(1, "JC_DRAINED") + show + panel + line(4, "JC_ZHIJIN_SHOW visible=0 open=1")
        trip += line(5, "JC_ZHIJIN_SHOW visible=1 open=1") + line(6, "JC_ZHIJIN_HUD mask=1")
        check.inspect_zhijin("new", trip, travel=True, hud=[0,1])
        check.inspect_zhijin("old", "", enabled=False, hud=[])
        bench = seals + line(0, "JC_BENCH point=fork open=1 input=0 save=0") + line(0, "JC_ZHIJIN_HUD mask=0")
        check.inspect_zhijin("direct", bench + line(1, "JC_ZHIJIN_SHOW visible=1 open=1"), hud=[0])
        with self.assertRaises(ValueError):
            check.inspect_zhijin("late", bench + show, hud=[0])
        with self.assertRaises(ValueError):
            check.inspect_zhijin("early", seals + panel + show, hud=[0])
        for bad in (trip.replace("collision=0","collision=1"), trip.replace("open=1","open=0",1),
                    trip.replace(show,""), trip.replace(panel,""), trip.replace("mask=1","mask=2"),
                    trip.replace("JC_DRAINED",""), trip+show):
            with self.assertRaises(ValueError):
                check.inspect_zhijin("bad", bad, travel=True, hud=[0,1])

    def test_outer_crowns(self):
        tiles=[line(1,f"JC_YUNBAI mesh=SM_Yunbai_West_{i} tips=M_BaixiTips shadow=1 collision=0") for i in range(2)]
        log=''.join(tiles)
        check.inspect_outer_crowns("west",log,True)
        check.inspect_outer_crowns("before","",False)
        for bad in (log.replace('shadow=1','shadow=0',1),log.replace('collision=0','collision=1'),
                    log.replace('M_BaixiTips','M_Spray'),tiles[0],tiles[1]*2):
            with self.assertRaises(ValueError):
                check.inspect_outer_crowns("bad",bad,True)
        with self.assertRaises(ValueError):
            check.inspect_outer_crowns("before",log,False)

    def test_hall_outer_crowns(self):
        west=''.join(line(1,f"JC_YUNBAI mesh=SM_Yunbai_West_{i} tips=M_BaixiTips shadow=1 collision=0") for i in range(2))
        tiles=[line(1,f"JC_DONGBAI mesh=SM_Dongbai_Ridge_E{i} tips=M_BaixiTips shadow=0 collision=0") for i in range(2)]
        east=''.join(tiles)
        check.inspect_outer_crowns("both",west+east,True,east=True)
        layered=east.replace("SM_Dongbai_", "SM_Cengbai_")
        check.inspect_outer_crowns("ridge",west+layered,True,east=True,cengbai=True)
        front=layered.replace("SM_Cengbai_Ridge_E1","SM_Lingcui_Ridge_E1")
        check.inspect_outer_crowns("front",west+front,True,east=True,cengbai=True)
        for bad in (front+"-JinCiOldLingcui",front.replace("SM_Cengbai_","SM_Lingcui_"),front+front):
            with self.assertRaises(ValueError):
                check.inspect_outer_crowns("front",west+bad,True,east=True,cengbai=True)
        for bad in (east,layered.replace("SM_Cengbai_", "SM_Dongbai_",1),
                    layered.replace("shadow=0","shadow=1",1),layered.replace("collision=0","collision=1",1),
                    layered.replace("M_BaixiTips","M_Bark",1)):
            with self.assertRaises(ValueError):
                check.inspect_outer_crowns("ridge",west+bad,True,east=True,cengbai=True)
        with self.assertRaises(ValueError):
            check.inspect_outer_crowns("ridge",west+layered,True,east=True,cengbai=True,yinlin=True)
        for bad in (east.replace('shadow=0','shadow=1',1),east.replace('collision=0','collision=1'),
                    east.replace('M_BaixiTips','M_Spray'),tiles[0],tiles[1]*2,''):
            with self.assertRaises(ValueError):
                check.inspect_outer_crowns("bad",west+bad,True,east=True)
        with self.assertRaises(ValueError):
            check.inspect_outer_crowns("legacy",west+east,True)

    def test_hidden_boughs(self):
        west=''.join(line(1,f"JC_YUNBAI mesh=SM_Yunbai_West_{i} tips=M_BaixiTips shadow=1 collision=0") for i in range(2))
        east=''.join(line(1,f"JC_DONGBAI mesh=SM_Yinlin_Ridge_E{i} tips=M_BaixiTips shadow=0 collision=0") for i in range(2))
        low=[line(1,f"JC_YINLIN low=SM_Yinlin_Ridge_E{i}_Low shadow=0 collision=0") for i in range(2)]
        log=west+east+''.join(low)
        check.inspect_outer_crowns("both",log,True,east=True,yinlin=True)
        route=log+''.join(line(1,f"JC_YINLIN_RANGE visible={v} hide={h} low={l}")
                          for v,h,l in [(0,0,0),(1,1,0),(1,0,1)])
        check.inspect_outer_crowns("route",route,True,east=True,yinlin=True,travel=True)
        with self.assertRaises(ValueError):
            check.inspect_outer_crowns("route",route.replace('hide=1 low=0','hide=1 low=1'),
                                       True,east=True,yinlin=True,travel=True)
        for bad in (log.replace('_Low shadow=0','_Low shadow=1',1),log.replace('_Low shadow=0 collision=0','_Low shadow=0 collision=1',1),
                    log.replace('SM_Yinlin_','SM_Dongbai_',1),west+east+low[0],log+low[1]):
            with self.assertRaises(ValueError):
                check.inspect_outer_crowns("bad",bad,True,east=True,yinlin=True)
        with self.assertRaises(ValueError):
            check.inspect_outer_crowns("legacy",log,True,east=True)

    def test_west_shrub_stems(self):
        ready=line(1,"JC_FENTING tiles=8 collision=0 originals=0")
        beds=[line(1,f"JC_GENPAN mesh=SM_Zhiya_{i} cast=0 collision=0") for i in range(3)]
        log=ready+''.join(beds)
        check.inspect_fenting("west",log,zhiya=True)
        east=log+line(1,"JC_GENZUO mesh=SM_Genzuo_8 slots=5 collision=0 cast=0")
        check.inspect_fenting("east",east,zhiya=True,genzuo=True)
        soil=east.replace("SM_Genzuo_8","SM_Tairang_8")
        check.inspect_fenting("soil",soil,zhiya=True,genzuo=True,tairang=True)
        moved=soil+line(1,"JC_LINGLAN_GROVE visible=SM_Taibai shade=SM_LinglanShade")
        rooted=moved+line(1,"JC_DONGGEN mesh=SM_Donggen_6 slots=5 collision=0 cast=0")
        check.inspect_fenting("north",rooted,zhiya=True,genzuo=True,tairang=True,donggen=True)
        for bad in (moved,rooted+"-JinCiOldDonggen",rooted.replace("Taibai","Linglan"),
                    rooted.replace("SM_Donggen_6","SM_Fenting_6"),rooted.replace("cast=0","cast=1")):
            with self.assertRaisesRegex(ValueError,"东北柏根"):
                check.inspect_fenting("north",bad,zhiya=True,genzuo=True,tairang=True,donggen=True)
        for bad in (east,soil+"-JinCiOldTairang",soil.replace("slots=5","slots=4")):
            with self.assertRaises(ValueError):
                check.inspect_fenting("soil",bad,zhiya=True,genzuo=True,tairang=True)
        for bad in (log,east+"-JinCiOldGenzuo",east.replace("SM_Genzuo_8","SM_Fenting_8"),
                    east.replace("slots=5","slots=3"),east.replace("slots=5 collision=0","slots=5 collision=1")):
            with self.assertRaisesRegex(ValueError,"东南根床"):
                check.inspect_fenting("east",bad,zhiya=True,genzuo=True)
        for bad in (log.replace("Zhiya","Xiye",1),log.replace("collision=0","collision=1"),
                    log.replace(beds[1],''),log+beds[0]):
            with self.assertRaises(ValueError):
                check.inspect_fenting("west",bad,zhiya=True)
        with self.assertRaises(ValueError):
            check.inspect_fenting("old",log,xiye=True)

    def test_west_shrub_leaves(self):
        ready=line(1,"JC_FENTING tiles=8 collision=0 originals=0")
        beds=[line(1,f"JC_GENPAN mesh=SM_Xiye_{i} cast=0 collision=0") for i in range(3)]
        return_log=ready+''.join(beds)
        check.inspect_fenting("west",return_log,xiye=True)
        for bad in [return_log.replace("Xiye","Genpan",1),return_log.replace("cast=0","cast=1"),
                    return_log.replace(beds[0],''),return_log+beds[2]]:
            with self.assertRaisesRegex(ValueError,"根盘"):
                check.inspect_fenting("west",bad,xiye=True)
        with self.assertRaises(ValueError):
            check.inspect_fenting("old",return_log,genpan=True)

    def test_west_root_beds(self):
        beds=[line(1,f"JC_GENPAN mesh=SM_Genpan_{i} cast=0 collision=0") for i in range(3)]
        ready=line(1,"JC_FENTING tiles=8 collision=0 originals=0")
        good=''.join(beds)+ready
        check.inspect_fenting("west",good,genpan=True)
        for bad in [ready,good+beds[0],good.replace(beds[1],""),good.replace("cast=0","cast=1"),
                    good.replace("collision=0","collision=1",1),good.replace("Genpan_0","Genpan_1")]:
            with self.assertRaisesRegex(ValueError,"根盘"):
                check.inspect_fenting("west",bad,genpan=True)
        with self.assertRaisesRegex(ValueError,"根盘"):
            check.inspect_fenting("old",good)

    def test_court_bed_partition(self):
        ready = line(1, "JC_FENTING tiles=8 collision=0 originals=0")
        check.inspect_fenting("legacy", "", enabled=False)
        check.inspect_fenting("new", ready + line(2, "JC_FENTING_VIEW frame=0"))
        with self.assertRaisesRegex(ValueError, "庭院地被"):
            check.inspect_fenting("legacy", ready, enabled=False)
        for bad in ("", ready * 2, ready.replace("tiles=8", "tiles=7"),
                    ready.replace("collision=0", "collision=1"), ready.replace("originals=0", "originals=1")):
            with self.assertRaisesRegex(ValueError, "庭院地被"):
                check.inspect_fenting("broken", bad)

    def test_descent_lighting(self):
        lights = line(1, "JC_YINDENG lamps=2 arches=2 mouth=39.0 passage=178.0")
        check.inspect_yindeng("old", "", enabled=False)
        check.inspect_yindeng("new", lights + line(2, "JC_YINDENG_VIEW frame=0"))
        with self.assertRaisesRegex(ValueError, "水宫入口"):
            check.inspect_yindeng("old", lights, enabled=False)
        for bad in ("", lights * 2, lights.replace("39.0", "650.0"), lights.replace("arches=2", "arches=1"),
                    lights + line(2, "JC_YINDENG_SKIP original lights not found")):
            with self.assertRaisesRegex(ValueError, "水宫入口"):
                check.inspect_yindeng("invalid", bad)

    def test_rongtai(self):
        old=(CYPRESS + ROUTE).replace("1173524","1559688")
        check.inspect_garden("pine",old,("walk","court"),baishao=True)
        check.inspect_garden("moss",old.replace("1559688","1572298"),("walk","court"),rongtai=True)
        with self.assertRaises(ValueError):
            check.inspect_garden("missing",old,("walk","court"),rongtai=True)
        check.inspect_grass("moss",GRASS.replace("2870","3010"),rongtai=True)
        with self.assertRaises(ValueError):
            check.inspect_grass("old",GRASS,rongtai=True)

    def test_xingying(self):
        walk=line(2,"JC_TEMPLE_WALK pieces=4419 supports=136 ready=1")
        asset=line(1,"JC_XINGYING pond=1 material=M_XingyingWater")
        check.inspect_xingying("old",walk,enabled=False)
        check.inspect_xingying("new",(asset+walk)*2)
        for bad in (walk,walk*2+asset,asset.replace("pond=1","pond=2")+walk,
                    asset.replace("M_XingyingWater","M_QiuyingWater")+walk):
            with self.assertRaisesRegex(ValueError,"北池银杏"):
                check.inspect_xingying("invalid",bad)

    def test_gate_transition_timing(self):
        import yuyin_check
        log=(CYPRESS+COURT+BEDS.replace("75156","126108")+APPROACH+
             WALK.replace("1173524","1635706")+GRASS.replace("2870","3010").replace("QiyeLeaf","YejuLeaf")+
             line(1,"JC_YEJU stems=118 flowers=118 buds=118")+
             line(1,"JC_PUYING tufts=225 blades=2475 sheaths=900 heads=165")+
             line(1,"JC_TEMPLE_WALK pieces=1")+
             line(1,"JC_XINGYING pond=1 material=M_LianmaiWater")+
             line(1,"JC_BENCH point=court pitch=-10 yaw=0 input=0 save=0")+
             line(1,"JC_APPROACH ready=1 visit=0")+
             line(1,"JC_GARDEN_COST zone=walk generate_ms=2.000 copy_ms=1.000 register_ms=20.000 other_ms=0.017")+
             line(1,"JC_YUYIN staged=1 casts=8 deferred=26")+
             line(1,"JC_LIANJING trim=1 casts=8 total=40 changed=0 reset=1 x=-30400 y=0")+
             line(1,"JC_ENTRY pose_ms=101.000 ready=1 x=-30400 y=0"))
        samples={0:120,2:754,6:320}
        log+="".join(line(122+i,f"JC_ENTRY tick={i} interval_ms={samples.get(i,20)}.000") for i in range(-10,21))
        log+="LogExit: Exiting."
        self.assertEqual(yuyin_check.entry(log,True)[-4:],(20,120,754,1554))
        bank=log.replace("M_LianmaiWater","M_YeyingWater").replace("heads=165","heads=174")
        for stairs,faces in ((False,1637794),(True,1646822)):
            measured=bank.replace("1635706",str(faces))
            self.assertEqual(yuyin_check.entry(measured,True,stairs=stairs)[-4:],(20,120,754,1554))
            with self.assertRaises(ValueError):
                yuyin_check.entry(measured,True,stairs=not stairs)
        for changed in (log.replace("tick=2 ","tick=1 "),log.replace("save=0","save=1"),
                        log.replace("pose_ms=101","pose_ms=151"),log.replace("other_ms=0","other_ms=2"),
                        log.replace("deferred=26","deferred=0"),log.replace("visit=0","visit=1")):
            with self.assertRaises(ValueError):
                yuyin_check.entry(changed,True)

    def test_gate_visibility(self):
        log=(line(1,"JC_YUYIN staged=1 casts=8 deferred=26")
             + line(1,"JC_LIANJING trim=1 casts=8 total=40 changed=0 reset=1")
             + line(45,"JC_YUYIN_WAKE count=2 x=-29001 y=0")
             + line(320,"JC_YUYIN_WAKE count=24 x=-21230 y=300")
             + line(802,"JC_WALK_COMPLETE"))
        check.inspect_gate_visibility("gate",log)
        for bad in (log.replace("deferred=26","deferred=33"),log.replace("changed=0","changed=32"),
                    log.replace("casts=8 deferred","casts=9 deferred"),log.replace("count=24","count=25"),
                    log.replace("count=24","count=23"),
                    log.replace("JC_YUYIN_WAKE","missing"),log.replace("staged=1","staged=0")):
            with self.assertRaises(ValueError):
                check.inspect_gate_visibility("bad",bad)

    def test_shuihen_waterline(self):
        from shuihen_check import verify_levels

        levels = []
        for tick in range(106):
            t = tick / 105
            z = 125 - 955 * (3*t**2 - 2*t**3)
            levels.append(line(301 + tick, f"JC_SHUIHEN_LEVEL tick={tick} tide={z:.3f} bank={z:.3f} bridge={z:.3f}"))
        log = "".join(levels)
        verify_levels(log)
        for bad in (log.replace(levels[35], ""), log + levels[-1], log.replace("tick=54 ", "tick=55 "),
                    log.replace("tide=125.000", "tide=0.000"), log.replace("bridge=-830.000", "bridge=-825.000"),
                    log.replace(levels[54], levels[54].replace("bank=-", "bank=-1"))):
            with self.assertRaises(ValueError):
                verify_levels(bad)

    def test_gate_batches(self):
        from jianshi_check import bed_hashes

        def row(slot):
            return f"JC_BED_CHECK walk {slot} verts=715 indices=2100 hash=fedc1234 centre=X=0 collision=0\n"

        beds = "".join(row(i) for i in range(40))
        self.assertEqual(bed_hashes(beds)[12], ("715", "2100", "fedc1234"))
        for bad in (beds + row(12), beds.replace(row(12), row(13)), beds.replace(row(12), ""),
                    beds.replace("collision=0", "collision=1", 1)):
            with self.assertRaises(ValueError):
                bed_hashes(bad)

    def test_taihen(self):
        zones = ("walk", "court")
        old = (CYPRESS + ROUTE).replace("1173524", "1673150") + line(1, "JC_JIANSHI_BEDS active=1")
        new = old.replace("1673150", "1683866")
        marker = line(1, "JC_TAIHEN joints=12")
        check.inspect_garden("gate", old, zones, jiebai=True, jianshi=True, taihen=False)
        check.inspect_garden("auto", new + marker, zones, jiebai=True)
        for wrong in (old, old + marker, new, new + marker * 2, new + marker.replace("12", "11")):
            with self.assertRaises(ValueError):
                check.inspect_garden("gate", wrong, zones, jiebai=True, jianshi=True, taihen=True)

    def test_jianshi(self):
        marker = line(1, "JC_JIANSHI_BEDS active=1")
        old = (CYPRESS + ROUTE).replace("1173524", "1646822")
        new = old.replace("1646822", "1673150")
        zones = ("walk", "court")
        check.inspect_garden("old", old, zones, jiebai=True)
        check.inspect_garden("gate", new + marker, zones, jiebai=True, jianshi=True)
        for wrong in (old, old + marker, new, new + marker * 2):
            with self.assertRaises(ValueError):
                check.inspect_garden("gate", wrong, zones, jiebai=True, jianshi=True)

    def test_apron_clearance(self):
        from yanjie_check import margins,compare
        log = ("JC_YANJIE_SIDE sign=1 verts=10890 faces=12744 min=X=-20112 Y=519 Z=-0.63 max=X=-19611 Y=565 Z=46\n"
               "JC_YANJIE_SIDE sign=-1 verts=10458 faces=12344 min=X=-20111 Y=-562 Z=-0.63 max=X=-19575 Y=-518 Z=43\n"
               "JC_QINGLU_CHECK moving=665702 moss=36820 invalid=0\n"
               "JC_YANJIE_WIND pinned=50 vertices=2160\n"
               "JC_YEJU_CHECK roots=708 petals=107380\n")
        margins(log,True)
        for key,value in (("Y=519","Y=500"),("Y=-562","Y=-588"),("X=-19611","X=-19495"),
                          ("Z=46","Z=78"),("pinned=50","pinned=49"),("invalid=0","invalid=1"),
                          ("sign=-1","sign=1"),("faces=12744","faces=12745")):
            with self.assertRaises(ValueError):
                margins(log.replace(key,value),True)
        old = {i:(10,30,"a") for i in range(40)}
        new = {**old,4:(10468,37062,"b"),16:(10900,38262,"c")}
        compare(old,new)
        with self.assertRaises(ValueError):
            compare(old,{**new,2:(10,30,"d")})

    def test_suifeng_beds(self):
        from yanjie_check import margins, compare
        log = ("JC_YANJIE_SIDE sign=1 verts=17272 faces=21892 min=X=-20112 Y=519 Z=-0.63 max=X=-19611 Y=565 Z=46\n"
               "JC_YANJIE_SIDE sign=-1 verts=16498 faces=20736 min=X=-20111 Y=-562 Z=-0.63 max=X=-19575 Y=-518 Z=43\n"
               "JC_QINGLU_CHECK moving=675576 moss=37520 invalid=0\n"
               "JC_YANJIE_WIND pinned=50 vertices=3870\n"
               "JC_YEJU_CHECK roots=708 petals=107380\n")
        margins(log,True,True)
        for key,value in (("Y=519","Y=500"),("Z=-0.63","Z=-1.40"),("pinned=50","pinned=49"),
                          ("3870","2160"),("675576","665702"),("21892","21893"),("37520","36820")):
            with self.assertRaises(ValueError):
                margins(log.replace(key,value),True,True)
        old = {i:(10,30,"a") for i in range(40)}
        new = {**old,4:(5126,22896,"b"),16:(5468,25164,"c")}
        compare(old,new,True)
        for wrong in ({**new,4:new[16]},{**new,7:(10,30,"d")},{**new,16:(5468,25164,"a")}):
            with self.assertRaises(ValueError):
                compare(old,wrong,True)

    def test_stage_margin(self):
        prior = (CYPRESS + ROUTE).replace("1173524", "1683866")
        prior += line(1,"JC_JIANSHI_BEDS active=1") + line(1,"JC_TAIHEN joints=12")
        marker = line(1, "JC_YANJIE pockets=12")
        current = prior.replace("1683866","1708954") + marker
        args = dict(jianshi=True, taihen=True, yanjie=True)
        check.inspect_garden("stage",current,("walk","court"),**args)
        for bad in (prior, prior + marker, current + marker, current.replace("pockets=12","pockets=6"),
                    current.replace("1708954","1708953"), current.replace("batches=40","batches=42")):
            with self.assertRaises(ValueError):
                check.inspect_garden("stage",bad,("walk","court"),**args)

    def test_qutai_route(self):
        # Twelve channel edges, each has eight pockets, three with paired tufts.
        beds = 12*8
        tufts = 12*11
        spikes = 12*2
        faces = tufts*4*(3*4+2*6+6*8) + beds*(12*16+12*6+3*18)
        faces += spikes*(8*8+2*32+6*30)
        total = 1724954 - tufts*11*10 + faces
        args = dict(jianshi=True, taihen=True, yanjie=True, suifeng=True, qutai=True)
        scene = (CYPRESS + ROUTE).replace("1173524", str(total))
        scene += line(1,"JC_JIANSHI_BEDS active=1") + line(1,"JC_TAIHEN joints=12")
        scene += line(1,"JC_YANJIE pockets=12") + line(1,"JC_SUIFENG grains=150 tufts=14")
        label = line(1,f"JC_QUTAI beds={beds} tufts={tufts} grains={spikes*6} triangles={faces}")
        check.inspect_garden("gate",scene+label,("walk","court"),**args)
        for bad in (scene, scene+label*2, scene+label.replace("96","95"),
                    scene+label.replace("132","130"), scene+label.replace("75936","75935"),
                    scene+label.replace("144","143"),
                    scene.replace(str(total),"1724954")+label, scene.replace("batches=40","batches=41")+label):
            with self.assertRaises(ValueError):
                check.inspect_garden("gate",bad,("walk","court"),**args)

        reduced = tufts*(3*4+8*6) + beds*(12*4+6*4) + spikes*(8*8+2*32+6*30)
        ranges = line(1,f"JC_YUANTAI pairs=6 full={faces} reduced={reduced}")
        check.inspect_garden("gate",scene+label+ranges,("walk","court"),yuantai=True,**args)
        with self.assertRaises(ValueError):
            check.inspect_garden("gate",scene+label+ranges,("walk","court"),yuantai=False,**args)
        for wrong in ("",ranges*2,ranges.replace("pairs=6","pairs=5"),
                      ranges.replace(str(reduced),"22223"),ranges.replace(str(faces),"75935")):
            with self.assertRaises(ValueError):
                check.inspect_garden("gate",scene+label+wrong,("walk","court"),yuantai=True,**args)

    def test_suifeng_route(self):
        args = dict(jianshi=True, taihen=True, yanjie=True, suifeng=True)
        live = (CYPRESS + ROUTE).replace("1173524", "1724954")
        live += line(1,"JC_JIANSHI_BEDS active=1") + line(1,"JC_TAIHEN joints=12") + line(1,"JC_YANJIE pockets=12")
        stamp = line(1,"JC_SUIFENG grains=150 tufts=14")
        check.inspect_garden("pool",live + stamp,("walk","court"),**args)
        for wrong in (live,live + stamp*2,live + stamp.replace("150","149"),live + stamp.replace("14","13"),
                      live.replace("1724954","1708954") + stamp, live.replace("pockets=12","pockets=11") + stamp):
            with self.assertRaises(ValueError):
                check.inspect_garden("pool",wrong,("walk","court"),**args)

    def test_jiebai(self):
        # Four scaffold limbs and 28 lateral branches include their closed tips.
        forks=4*7*5
        fans=forks*6
        wood=4*(9*9*2+9)+28*(3*4*2+4)+forks*6
        triangles=1637794+wood+fans*8
        walk=(CYPRESS+ROUTE).replace("1173524",str(triangles))
        check.inspect_garden("stairs",walk,("walk","court"),jiebai=True)
        for missing in (wood,fans*8,wood+fans*8):
            with self.assertRaises(ValueError):
                check.inspect_garden("missing",walk.replace(str(triangles),str(triangles-missing)),
                                     ("walk","court"),jiebai=True)
        totals=check.canopy_totals(jiebai=True)
        self.assertIn((10,87360+fans*4),totals)
        self.assertNotIn((10,87360),totals)
        self.assertIn((1,12320+fans*4),totals)
        self.assertIn((1,14560),totals)

    def test_pusui(self):
        walk=(CYPRESS+ROUTE).replace("1173524","1637794")
        grass=GRASS.replace("M_QiyeLeaf","M_PuyingLeaf")+line(1,"JC_PUYING tufts=225 blades=2475 sheaths=900 heads=174")
        check.inspect_garden("seed heads",walk,("walk","court"),pusui=True)
        check.inspect_grass("seed heads",grass,puying=True,pusui=True)
        for count in ("165","173","175"):
            with self.assertRaises(ValueError):
                check.inspect_grass("missing or duplicate",grass.replace("174",count),puying=True,pusui=True)
        with self.assertRaises(ValueError):
            check.inspect_garden("missing seed heads",walk.replace("1637794","1635706"),("walk","court"),pusui=True)

    def test_puji(self):
        walk=(CYPRESS + ROUTE).replace("1173524","1635706")
        check.inspect_garden("north bank",walk,("walk","court"),puji=True)
        for incomplete in ("1619578","1629946","1625338"):
            with self.assertRaises(ValueError):
                check.inspect_garden("missing bank detail",walk.replace("1635706",incomplete),
                                     ("walk","court"),puji=True)

    def test_lianmai(self):
        walk=line(2,"JC_TEMPLE_WALK pieces=1")
        north=line(1,"JC_XINGYING pond=1 material=M_LianmaiWater")+walk
        check.inspect_xingying("pads",north,lianmai=True)
        for wrong in (north.replace("Lianmai","Anpu"),north.replace("pond=1","pond=2"),walk):
            with self.assertRaises(ValueError):
                check.inspect_xingying("pads",wrong,lianmai=True)
        old=(CYPRESS + ROUTE).replace("1173524","1608346")
        check.inspect_garden("pads",old.replace("1608346","1619578"),("walk","court"),lianmai=True)
        with self.assertRaises(ValueError):
            check.inspect_garden("missing",old,("walk","court"),lianmai=True)

    def test_anpu(self):
        walk=line(2,"JC_TEMPLE_WALK pieces=1")
        north=line(1,"JC_XINGYING pond=1 material=M_AnpuWater")+walk
        check.inspect_xingying("bank",north,anpu=True)
        for wrong in (north.replace("Anpu","Xingying"),north.replace("pond=1","pond=2"),walk):
            with self.assertRaises(ValueError):
                check.inspect_xingying("bank",wrong,anpu=True)
        old=(CYPRESS + ROUTE).replace("1173524","1589658")
        check.inspect_garden("bank",old.replace("1589658","1608346"),("walk","court"),anpu=True)
        with self.assertRaises(ValueError):
            check.inspect_garden("missing",old,("walk","court"),anpu=True)

    def test_xingshao(self):
        old=(CYPRESS + ROUTE).replace("1173524","1572298")
        check.inspect_garden("ginkgo",old.replace("1572298","1589658"),("walk","court"),xingshao=True)
        with self.assertRaises(ValueError):
            check.inspect_garden("missing",old,("walk","court"),xingshao=True)

    def test_baishao(self):
        old=(CYPRESS + ROUTE).replace("1173524","1555208")
        check.inspect_garden("old",old,("walk","court"),yeju=True)
        check.inspect_garden("pine",old.replace("1555208","1559688"),("walk","court"),baishao=True)
        with self.assertRaises(ValueError):
            check.inspect_garden("missing",old,("walk","court"),baishao=True)
        totals=check.canopy_totals()
        self.assertIn((10,87360),totals)
        self.assertIn((1,14560),totals)
        self.assertNotIn((10,85120),totals)
        self.assertNotIn((2,29120),totals)

    def test_tingwa(self):
        walk=line(2,"JC_TEMPLE_WALK pieces=4419 supports=136 ready=1")
        tiles=line(1,"JC_TINGWA tiles=20 mesh=SM_Tingwa voice=S_Tingwa slots=3 collision=0")
        check.inspect_tingwa("old",walk,enabled=False)
        check.inspect_tingwa("visit",(tiles+walk)*2)
        aged=tiles.replace("SM_Tingwa","SM_Tongqin").replace("slots=3","slots=1")
        check.inspect_tingwa("aged",(aged+walk)*2,tongqin=True)
        with self.assertRaises(ValueError):
            check.inspect_tingwa("missing",tiles+walk,tongqin=True)
        for bad in ("",walk,tiles+walk*2,tiles*2+walk,
                    tiles.replace("tiles=20","tiles=19")+walk,
                    tiles.replace("S_Tingwa","None")+walk,
                    tiles.replace("collision=0","collision=1")+walk):
            with self.assertRaisesRegex(ValueError,"北院听瓦"):
                check.inspect_tingwa("invalid",bad)
        with self.assertRaises(ValueError):
            check.inspect_tingwa("old",tiles+walk,enabled=False)

    def test_chengyan(self):
        walk=line(2,"JC_TEMPLE_WALK pieces=4459 supports=136 ready=1")
        eaves=line(1,"JC_CHENGYAN groups=1 galleries=4 material=M_Timber collision=0 shadow=0")
        check.inspect_chengyan("old",walk,enabled=False)
        check.inspect_chengyan("visit",(eaves+walk)*2)
        for bad in ("",walk,eaves+walk*2,eaves*2+walk,
                    eaves.replace("galleries=4","galleries=3")+walk,
                    eaves.replace("M_Timber","M_Stone")+walk,
                    eaves.replace("collision=0","collision=1")+walk,
                    eaves.replace("shadow=0","shadow=1")+walk):
            with self.assertRaisesRegex(ValueError,"回廊承檐"):
                check.inspect_chengyan("invalid",bad)
        with self.assertRaises(ValueError):
            check.inspect_chengyan("old",eaves+walk,enabled=False)

    def test_quanyi(self):
        walk=line(2,"JC_TEMPLE_WALK pieces=4455 supports=136 ready=1")
        gauges=line(1,"JC_QUANYI gauges=3 others=6 material=M_QuanyiWater")
        check.inspect_quanyi("old",walk,enabled=False)
        check.inspect_quanyi("visit",(gauges+walk)*2)
        current=gauges.replace("M_QuanyiWater","M_LianxiWater")
        check.inspect_quanyi("lily",(current+walk)*2,lianxi=True)
        mesh=current.replace("M_LianxiWater","M_PujingWater")
        check.inspect_quanyi("reeds",(mesh+walk)*2,pujing=True)
        south=mesh.replace("M_PujingWater","M_PuqingWater")
        check.inspect_quanyi("south",(south+walk)*2,puqing=True)
        pads=south.replace("M_PuqingWater","M_LianpanWater")
        check.inspect_quanyi("pads",(pads+walk)*2,lianpan=True)
        wave=pads.replace("M_LianpanWater","M_LianyaoWater")
        check.inspect_quanyi("wave",wave+walk,lianyao=True)
        with self.assertRaisesRegex(ValueError,"量泉池"):
            check.inspect_quanyi("wave",pads+walk,lianyao=True)
        bed=line(3,"JC_GARDEN_ZONE zone=walk batches=40 triangles=2056260 ready=1")
        motion=line(4,"JC_LIANYAO pads=42 material=M_LianyaoLeaf collision=0")
        check.inspect_pad_motion("float",bed+motion)
        check.inspect_pad_motion("still",bed,enabled=False)
        for wrong in ("",motion*2,motion.replace("pads=42","pads=41"),motion.replace("collision=0","collision=1")):
            with self.assertRaisesRegex(ValueError,"量泉浮叶"):
                check.inspect_pad_motion("float",bed+wrong)
        with self.assertRaisesRegex(ValueError,"量泉池"):
            check.inspect_quanyi("pads",pads+walk+south+walk,lianpan=True)
        for wrong in (mesh,current,south.replace("others=6","others=5")):
            with self.assertRaisesRegex(ValueError,"量泉池"):
                check.inspect_quanyi("south",south+walk+wrong+walk,puqing=True)
        with self.assertRaisesRegex(ValueError,"量泉池"):
            check.inspect_quanyi("reeds",mesh+walk+current+walk,pujing=True)
        for wrong in (gauges,current.replace("gauges=3","gauges=2"),current.replace("others=6","others=5")):
            with self.assertRaisesRegex(ValueError,"量泉池"):
                check.inspect_quanyi("lily",current+walk+wrong+walk,lianxi=True)
        for bad in ("",walk,gauges+walk*2,gauges*2+walk,
                    gauges.replace("gauges=3","gauges=2")+walk,
                    gauges.replace("others=6","others=5")+walk,
                    gauges.replace("M_QuanyiWater","M_QiuyingWater")+walk):
            with self.assertRaisesRegex(ValueError,"量泉池"):
                check.inspect_quanyi("invalid",bad)
        with self.assertRaises(ValueError):
            check.inspect_quanyi("old",gauges+walk,enabled=False)

    def test_cenglu(self):
        slopes=line(1,"JC_CENGLU mesh=SM_Cenglu slopes=M_LanxiuHills collision=0 original=0")
        check.inspect_cenglu("old","",enabled=False)
        check.inspect_cenglu("court",slopes)
        for invalid in ("",slopes+slopes,slopes.replace("collision=0","collision=1"),
                        slopes.replace("original=0","original=1"),slopes.replace("M_LanxiuHills","M_Ridge")):
            with self.assertRaisesRegex(ValueError,"侧坡"):
                check.inspect_cenglu("invalid",invalid)
        with self.assertRaises(ValueError):
            check.inspect_cenglu("old",slopes,enabled=False)

    def test_qingdai(self):
        guide=line(1,"JC_QINGDAI tails=3 triangles=6768 collision=0 material=M_Qingdai")
        show=line(1,"JC_QINGDAI_SHOW visible=1")
        hide=line(3,"JC_QINGDAI_SHOW visible=0")
        lift=line(2,"JC_FENGSUI_USE upper=0 seconds=2.25 signs=2")
        trip=guide+show+lift+hide+show
        check.inspect_qingdai("old","",enabled=False)
        check.inspect_qingdai("court",guide+show)
        check.inspect_qingdai("trip",trip,travel=True)
        for invalid in (guide+trip,trip.replace("collision=0","collision=1"),
                        trip.replace("M_Qingdai","DefaultMaterial"),trip.replace("tails=3","tails=2"),
                        guide+show+hide+lift+show,guide+show+lift+hide,guide+show+hide+show):
            with self.assertRaises(ValueError):
                check.inspect_qingdai("invalid",invalid,travel=True)

    def test_fengsui(self):
        pair=line(1,"JC_FENGSUI site=0 triangles=15816 collision=0 material=M_Fengsui")
        pair+=line(1,"JC_FENGSUI site=1 triangles=14976 collision=0 material=M_Fengsui")
        pair+=line(1,"JC_FENGSUI_REPLACED discs=6 arrows=10 path=3")
        low=line(2,"JC_FENGSUI_USE upper=0 seconds=2.25 signs=2")
        high=line(4,"JC_FENGSUI_USE upper=1 seconds=2.65 signs=2")
        drain=line(3,"JC_DRAINED")
        route=pair+low+drain+high
        check.inspect_fengsui("old","",enabled=False)
        check.inspect_fengsui("ready",pair)
        check.inspect_fengsui("trip",route,travel=True)
        hems=line(1,"JC_FENGJIN site=0 bound=1 invalid=0")+line(1,"JC_FENGJIN site=1 bound=1 invalid=0")
        modern=hems+route.replace('15816','21640').replace('14976','20800').replace('M_Fengsui','M_Fengjin')
        check.inspect_fengsui("modern",modern,travel=True)
        socket=line(1,"JC_FENGZUO stones=16 keys=8 leaves=14 tris=5880 invalid=0")+modern.replace("21640","26680")
        check.inspect_fengsui("socket",socket,travel=True,socket=True)
        for bad in (modern, socket.replace("leaves=14","leaves=13"), socket.replace("keys=8","keys=7"),
                    socket.replace("26680","21640"), socket.replace("invalid=0","invalid=1"),
                    socket.replace("20800","26680"), socket+"-JinCiOldFengzuo"):
            with self.assertRaisesRegex(ValueError,"风眼"):
                check.inspect_fengsui("invalid",bad,travel=True,socket=True)
        for bad in (hems+route,modern.replace('bound=1','bound=0'),modern.replace('invalid=0','invalid=3'),
                    '-JinCiOldFengjin\n'+modern,modern.replace('21640','15816'),modern+hems):
            with self.assertRaisesRegex(ValueError,"风眼"):
                check.inspect_fengsui("invalid",bad,travel=True)
        for invalid in (pair,route+high,route.replace("collision=0","collision=1"),
                        pair+low+high+drain,pair+high+drain+low,pair+low+high,
                        route.replace("2.65","2.25"),route.replace("signs=2","signs=1"),
                        route.replace("path=3","path=0"),route.replace("site=1","site=0")):
            with self.assertRaisesRegex(ValueError,"风眼"):
                check.inspect_fengsui("invalid",invalid,travel=True)

    def test_stair_ranges_on_approach(self):
        far=line(1,"JC_YUANJIE far=1 material=M_YuanjieSteps wake=0")
        near=line(2,"JC_YUANJIE far=0 material=MID_M_HuitanSteps_0 wake=0")
        landing=line(3,"JC_TABO slot=0 warning=0 wet=1 active=1 bound=1")
        route=far+near+landing+far
        check.inspect_yuanjie("court",route)
        for invalid in ("",far+landing,near+landing+far,far+near+far+landing,
                        route.replace("wake=0","wake=1"),route.replace("slot=0","slot=1"),
                        route.replace("HuitanSteps","YuanjieSteps"),route+far,far+near+landing):
            with self.assertRaisesRegex(ValueError,"浅水"):
                check.inspect_yuanjie("court",invalid)

    def test_stair_refraction(self):
        message=line(2,"JC_QIANJIE material=M_QianjieWater pool=M_DiluWater")
        check.inspect_qianjie("clear",message)
        check.inspect_qianjie("old","",enabled=False)
        for invalid in ("",message*2,message.replace("M_DiluWater","M_TaboWater"),
                        message.replace("M_QianjieWater","M_DiluWater")):
            with self.assertRaisesRegex(ValueError,"浅水"):
                check.inspect_qianjie("clear",invalid)
        with self.assertRaisesRegex(ValueError,"浅水"):
            check.inspect_qianjie("old",message,enabled=False)

    def test_pond_stairs(self):
        spans=[line(0,f"JC_TABO_STAIR x={x}.0 half=125.0 width=840.0 collision=0") for x in (-3125,3125)]
        text="".join(spans)
        check.inspect_stairs("both",text)
        check.inspect_stairs("old","",enabled=False)
        for bad in ("",spans[0],text+spans[1],text.replace("collision=0","collision=1"),
                    text.replace("125.0 width","120.0 width"),text.replace("-3125.0","3125.0")):
            with self.assertRaisesRegex(ValueError,"鱼沼"):
                check.inspect_stairs("both",bad)
        with self.assertRaisesRegex(ValueError,"鱼沼"):
            check.inspect_stairs("old",text,enabled=False)

    def test_wake_contact(self):
        def event(slot,warning,wet,x,z,active):
            return line(2,f"JC_TABO slot={slot} warning={warning} wet={wet} tide=125.00 x={x}.0 y=0.0 z={z}.0 active={active} bound={active}")
        approach=event(1,1,0,-3250,242,1)
        splash=event(0,0,1,-2996,92,1)
        walk=event(2,0,1,-2900,92,1)
        dry=event(-1,0,0,-2700,92,0)
        log=approach+splash+walk+dry
        check.inspect_wake("walk",log)
        resident=line(2,"JC_YINPU_WATER material=MID_M_YingboWake_0")+''.join(
            line(2,f"JC_YINPU_POOL rings={n}")+sample.replace("bound=0","bound=1")
            for n,sample in zip((1,2,3,0),(approach,splash,walk,dry)))
        check.inspect_wake("resident",resident)
        for broken in (resident.replace("rings=0","rings=1"),resident.replace("rings=1","rings=0"),
                       resident.replace("rings=3","rings=7"),resident.replace("bound=1","bound=0")):
            with self.assertRaises(ValueError):
                check.inspect_wake("broken",broken)
        check.inspect_wake("linger",log+approach+event(-1,1,0,-3230,242,0))
        check.inspect_wake("old",log.replace("bound=1","bound=0"),rendered=False)
        for bad in ("",log+line(2,"JC_TABO broken"),splash+walk+dry,approach+splash+dry,
                    log.replace("bound=1","bound=0"),log.replace("x=-3250","x=-2999"),
                    log.replace("tide=125","tide=-112"),approach+walk+splash+dry):
            with self.assertRaisesRegex(ValueError,"鱼沼"):
                check.inspect_wake("walk",bad)

    def test_baixi_grove(self):
        records = [line(1,f"JC_BAIXI tile={i}_{j} tips=M_BaixiTips shade=SM_BaixiShade_{i}_{j} collision=0 old=0")
                   for i in range(3) for j in range(2)]
        records += [line(1,f"JC_XIUZHI tile={k} collision=0 shadow={int(not k.startswith('Ridge_'))} old=0")
                    for k in ("South","Ridge_N","West_0","West_1","Ridge_E0","Ridge_E1")]
        tiles = "".join(reversed(records))
        check.inspect_grove("legacy","",legacy=True)
        travel = "".join(line(2,f"JC_{label}_SHADE visible={v} active={v*n}")
                         for v in (0,1,0) for label,n in (("GROVE",6),("COURT",5)))
        check.inspect_grove("court",tiles+travel,travel=True)
        deck=tiles.replace("SM_BaixiShade_2_1","SM_LinglanShade")
        crown=line(2,"JC_LINGLAN_GROVE visible=SM_Taibai shade=SM_LinglanShade")
        check.inspect_grove("terrace",deck+crown)
        check.inspect_grove("terrace",deck+crown.replace("SM_Taibai","SM_Linglan"))
        for bad in (deck+crown+crown,deck+crown+"-JinCiOldTaibai",tiles+crown,
                    deck+crown.replace("SM_Taibai","SM_Test"),deck+crown.replace("SM_LinglanShade","SM_Test")):
            with self.assertRaises(ValueError):
                check.inspect_grove("terrace",bad)
        with self.assertRaises(ValueError):
            check.inspect_grove("legacy",tiles,legacy=True)
        for bad in (tiles+records[0],tiles.replace(records[2],""),tiles.replace("collision=0","collision=1"),
                    tiles.replace("old=0","old=1"),tiles.replace("Shade_2_1","Shade_1_1"),
                    tiles.replace("M_BaixiTips","M_Spray"),tiles.replace("shadow=0","shadow=1"),
                    tiles.replace(records[-1],""),tiles+records[-1]):
            with self.assertRaisesRegex(ValueError,"柏林"):
                check.inspect_grove("court",bad)
        for bad in ("",travel.replace("active=6","active=5"),travel.replace("GROVE_SHADE visible=0 active=0","GROVE_SHADE visible=0 active=6")):
            with self.assertRaisesRegex(ValueError,"柏林"):
                check.inspect_grove("travel",tiles+bad,travel=True)

    def test_west_grove(self):
        parts=[line(1,f"JC_XIBAI mesh=SM_Xibai_0_{j}_{i} cast=0 collision=0")
               for j in (1,0) for i in range(3)]
        text=''.join(parts)
        check.inspect_west("court",text)
        check.inspect_west("old","",enabled=False)
        updated=text.replace("SM_Xibai_0_0_0","SM_Cezhi_0_0").replace("SM_Xibai_0_1_0","SM_Cezhi_0_1")
        check.inspect_west("court",updated,cezhi=True)
        south=[line(1,f"JC_LANGBAI mesh=SM_Langbai_{i}_0 tips=M_BaixiTips cast=0 collision=0") for i in range(2)]
        near=updated.replace("SM_Xibai_0_0_2","SM_Langbai_0_0")
        planted=near+''.join(south)
        check.inspect_west("court",planted,cezhi=True)
        fine=planted.replace("SM_Langbai_0_0","SM_Xizhen_0_0")
        check.inspect_west("court",fine,cezhi=True)
        needle=fine.replace("M_BaixiTips","M_Zhenye",1)
        check.inspect_west("court",needle,cezhi=True)
        for bad in (near,near+south[1],updated+''.join(south),planted+south[0],
                    needle.replace("M_BaixiTips","M_Zhenye"),planted.replace("M_BaixiTips","M_Zhenye",1),
                    fine.replace("SM_Xizhen_0_0","SM_Langbai_0_0",1),fine.replace("Langbai_1_0","Xizhen_1_0"),
                    planted.replace('M_BaixiTips','M_Bark'),planted.replace('cast=0','cast=1')):
            with self.assertRaises(ValueError):
                check.inspect_west("court",bad,cezhi=True)
        for bad in [text,updated+parts[0],updated.replace("SM_Cezhi_0_0","SM_Xibai_0_0_0"),
                    updated.replace("SM_Cezhi_0_1","SM_Cezhi_0_0")]:
            with self.assertRaises(ValueError):
                check.inspect_west("court",bad,cezhi=True)
        for bad in ("",text+parts[0],text.replace(parts[0],""),
                    text.replace("cast=0","cast=1"),text.replace("collision=0","collision=1")):
            with self.assertRaises(ValueError):
                check.inspect_west("court",bad)

    def test_court_shadow_switch(self):
        pairs = ('ShengMu_Eaves YanyingSkirt','ShengMu_Roof XianjingHall','XianDian_Roof YanyingRoof',
                 'North_Pavilion XianjingNorth','South_Pavilion XianjingSouth')
        rows = [line(1, f'JC_XIANJING body=SM_{a} caster=SM_{b} collision=0 hidden=1 original=0')
                for a,b in (p.split() for p in pairs)]
        off = line(2,'JC_COURT_SHADE visible=0 active=0')
        on = line(3,'JC_COURT_SHADE visible=1 active=5')
        log = ''.join(reversed(rows))
        loft = ''.join(line(2,msg) for msg in (check.JIETAI,check.XISUO,check.XIANYIN,check.LANGYING,check.LINGGUANG,
                                                check.WELL,"JC_RAFTERS ready=1"))
        check.inspect_loft('mixed',log+loft,puppet=check.XIANYIN)
        with self.assertRaises(ValueError):
            check.inspect_loft('mixed',log+loft+line(3,'JC_STALE body=SM_OldBody'),puppet=check.XIANYIN)
        check.inspect_court_shadows('old','',legacy=True)
        check.inspect_court_shadows('court',log+(off+on)*2,travel=True)
        with self.assertRaisesRegex(ValueError,'庭院投影'):
            check.inspect_court_shadows('old',log,legacy=True)
        for bad in ('',log+rows[0],log.replace(rows[1],rows[2]),log.replace('hidden=1','hidden=0'),
                    log.replace('collision=0','collision=1'),log.replace('original=0','original=1')):
            with self.assertRaisesRegex(ValueError,'庭院投影'):
                check.inspect_court_shadows('new',bad)
        for bad in ('',off,on+off,off+on.replace('active=5','active=4'),off.replace('active=0','active=5')+on):
            with self.assertRaisesRegex(ValueError,'庭院投影'):
                check.inspect_court_shadows('route',log+bad,travel=True)

    def test_wet_bank_and_water(self):
        wet = line(1, "JC_TINGYING bank=SM_TaitingBank lilies=SM_YiheLilies wet=1")
        far = line(1, "JC_CHENGTING bank=SM_ChengtingBank lilies=SM_ChengtingLilies shared_wet=1")
        pond = line(1, "JC_YUZHAO meshes=5 water=M_DiluWater leaves=12.00 scale=1.00")
        near = wet
        drops = line(1, "JC_DILU mesh=SM_Dilu material=M_DiluBead collision=0")
        wet += drops + far
        check.inspect_bank(wet + pond)
        check.inspect_bank((wet + pond) * 2)
        opened = wet + line(1,check.HUITAN) + line(1,check.HUITAN_POND)
        check.inspect_bank(opened,huitan=True)
        split=opened.replace('SM_TaitingBank','SM_Fenan0')
        for i in range(8):
            split+=line(1,f'JC_FENAN mesh=SM_Fenan{i} wet=1 cast=1 collision=0')
        split+=line(2,'JC_FENAN_RANGE visible=0 far=0 shown=0')
        split+=line(3,'JC_FENAN_RANGE visible=1 far=1 shown=0')
        split+=line(4,'JC_FENAN_RANGE visible=1 far=0 shown=8')
        check.inspect_bank(split,huitan=True,split=True,travel=True)
        current=split.replace(check.HUITAN,check.XILAN).replace(check.HUITAN_POND,check.XILAN_POND)
        check.inspect_bank(current,huitan=True,split=True,travel=True,xilan=True)
        vines=current.replace('SM_Fenan','SM_Chuiman')
        for i in range(8):
            vines+=line(1,f'JC_CHUIMAN tile={i} leaf=M_ChuimanLeaf')
        check.inspect_bank(vines,huitan=True,split=True,travel=True,xilan=True,chuiman=True)
        high=vines+line(1,'JC_WANGCHI mesh=SM_WangchiBank wet=1 cast=1 collision=0')
        for i,(v,h,f,n) in enumerate(((1,1,0,0),(1,0,0,1),(1,0,1,0),(0,0,0,0))):
            high+=line(i+1,f'JC_WANGCHI_RANGE visible={v} high={h} full={f} near={n}')
        check.inspect_bank(high,huitan=True,split=True,travel=True,xilan=True,chuiman=True,wangchi=True)
        wind=high.replace('M_Xilan','M_Qingwu')
        check.inspect_bank(wind,huitan=True,split=True,travel=True,xilan=True,chuiman=True,wangchi=True,qingwu=True)
        finish = line(1, "JC_SHUIHEN stone=M_ShuihenStone dynamic=1")
        opts = dict(huitan=True, split=True, travel=True, xilan=True, chuiman=True, wangchi=True, qingwu=True)
        check.inspect_bank(wind + finish, shuihen=True, **opts)
        reflected = wind.replace("M_Qingwu", "M_Yingbo") + finish
        check.inspect_bank(reflected, shuihen=True, yingbo=True, **opts)
        runoff = reflected.replace("M_ShuihenStone", "M_ShenqingStone")
        check.inspect_bank(runoff, shuihen=True, yingbo=True, shenqing=True, **opts)
        planar = runoff.replace("M_ShenqingStone", "M_PingshiStone")
        check.inspect_bank(planar, shuihen=True, yingbo=True, shenqing=True, pingshi=True, **opts)
        for bad in [runoff, planar + "-JinCiOldPingshi", planar.replace("dynamic=1", "dynamic=0")]:
            with self.assertRaises(ValueError):
                check.inspect_bank(bad, shuihen=True, yingbo=True, shenqing=True, pingshi=True, **opts)
        with self.assertRaises(ValueError):
            check.inspect_bank(reflected, shuihen=True, yingbo=True, shenqing=True, **opts)
        rush = reflected.replace("SM_Chuiman4", "SM_Puxian4") + line(1, "JC_QIBO pair=1")
        self.assertIn("SM_Puxian4", rush)
        check.inspect_bank(rush, shuihen=True, yingbo=True, **opts)
        coping = rush.replace("SM_Chuiman1", "SM_Yanan1") + line(1, "JC_NANLAN pair=1")
        check.inspect_bank(coping, shuihen=True, yingbo=True, **opts)
        both = (coping.replace("SM_Yanan1", "SM_Jiaodun1").replace("SM_Chuiman3", "SM_Beidun3")
                .replace("M_ShuihenStone", "M_PingshiStone"))
        northeast = dict(opts, shuihen=True, yingbo=True, shenqing=True, pingshi=True, jiaodun=True, beidun=True)
        check.inspect_bank(both, **northeast)
        reeds = both.replace("SM_Beidun3","SM_Beipu3").replace("SM_Chuiman7","SM_Beipu7")
        check.inspect_bank(reeds, beipu=True, **northeast)
        western = reeds.replace("SM_Chuiman0","SM_Xidun0").replace("SM_Chuiman2","SM_Xidun2")
        check.inspect_bank(western, beipu=True, xidun=True, **northeast)
        pool = western + line(1, "JC_XIYI pair=1")
        check.inspect_bank(pool, beipu=True, xidun=True, xiyi=True, **northeast)
        fern=pool.replace("SM_Xidun2","SM_Xijue2").replace("SM_Chuiman5","SM_Xijue5")
        check.inspect_bank(fern, beipu=True, xidun=True, xiyi=True, xijue=True, **northeast)
        for bad in (pool, fern+"-JinCiOldXijue", fern.replace("SM_Xijue2","SM_Xidun2"),
                    fern.replace("SM_Xijue5","SM_Chuiman5")):
            with self.assertRaisesRegex(ValueError, "西蕨|岸段"):
                check.inspect_bank(bad, beipu=True, xidun=True, xiyi=True, xijue=True, **northeast)
        for bad in (western, pool.replace("JC_XIYI pair=1","JC_XIYI pair=0"), pool+"-JinCiOldXiyi"):
            with self.assertRaisesRegex(ValueError, "西漪"):
                check.inspect_bank(bad, beipu=True, xidun=True, xiyi=True, **northeast)
        for bad in (reeds, western.replace("SM_Xidun0","SM_Chuiman0"), western.replace("SM_Xidun2","SM_Chuiman2"),
                    western.replace("bank=SM_Xidun0","bank=SM_Chuiman0"),
                    western+"-JinCiOldXidun"):
            with self.assertRaises(ValueError):
                check.inspect_bank(bad, beipu=True, xidun=True, **northeast)
        for bad in (both, reeds.replace("SM_Beipu7","SM_Chuiman7"), reeds.replace("SM_Beipu3","SM_Beidun3"),
                    reeds+"-JinCiOldBeipu", reeds+"-JinCiOldBeidun"):
            with self.assertRaises(ValueError):
                check.inspect_bank(bad, beipu=True, **northeast)
        for bad in (both.replace("SM_Beidun3", "SM_Chuiman3"), both + "-JinCiOldBeidun",
                    both.replace("SM_Jiaodun1", "SM_Yanan1"), both + "-JinCiOldDonggen"):
            with self.assertRaises(ValueError):
                check.inspect_bank(bad, **northeast)
        for bad in (coping.replace("SM_Yanan1", "SM_Yanan2"), coping + "-JinCiOldYanan",
                    coping.replace("JC_NANLAN pair=1", "JC_NANLAN pair=0")):
            with self.assertRaises(ValueError):
                check.inspect_bank(bad, shuihen=True, yingbo=True, **opts)
        for bad in (rush.replace("pair=1", "pair=0"), rush.replace("SM_Puxian4", "SM_Puxian5"),
                    rush + "-JinCiOldPuxian", wind + finish, reflected.replace("M_YingboWake", "M_QingwuWake"),
                    reflected.replace("M_YingboPool", "M_QingwuPool", 1),
                    reflected.replace("dynamic=1", "dynamic=0")):
            with self.assertRaises(ValueError):
                check.inspect_bank(bad, shuihen=True, yingbo=True, **opts)
        with self.assertRaises(ValueError):
            check.inspect_bank(reflected, shuihen=True, **opts)
        old = finish.replace("M_ShuihenStone", "M_TaitingStone")
        check.inspect_bank(wind + old, shuihen=False, **opts)
        for wrong in ("", finish * 2, old, finish.replace("dynamic=1", "dynamic=0")):
            with self.assertRaises(ValueError):
                check.inspect_bank(wind + wrong, shuihen=True, **opts)
        for bad in [high,wind.replace('M_QingwuWake','M_XilanWake'),wind.replace('M_QingwuPool','M_XilanPool',1)]:
            with self.assertRaises(ValueError):
                check.inspect_bank(bad,huitan=True,split=True,travel=True,xilan=True,chuiman=True,wangchi=True,qingwu=True)
        for bad in [vines,high.replace('high=1','high=0'),high.replace('full=0','full=1',1),
                    high.replace('SM_WangchiBank','SM_ChengtingBank')]:
            with self.assertRaises(ValueError):
                check.inspect_bank(bad,huitan=True,split=True,travel=True,xilan=True,chuiman=True,wangchi=True)
        for bad in [current,vines.replace('M_ChuimanLeaf','M_TaitingLeaf',1),
                    vines.replace('SM_Chuiman3','SM_Fenan3'),vines.replace('tile=5','tile=6')]:
            with self.assertRaises(ValueError):
                check.inspect_bank(bad,huitan=True,split=True,travel=True,xilan=True,chuiman=True)
        for bad in [split,current.replace('M_XilanPool','M_HuitanPool',1),
                    current.replace('M_XilanWake','M_HuitanWake'),current.replace('M_HuitanSteps','M_XilanPool')]:
            with self.assertRaises(ValueError):
                check.inspect_bank(bad,huitan=True,split=True,travel=True,xilan=True)
        for bad in (opened,split.replace('SM_Fenan3','SM_Fenan0'),split.replace('cast=1','cast=0'),
                    split.replace('far=1 shown=0','far=1 shown=8'),split.replace('shown=8','shown=7')):
            with self.assertRaisesRegex(ValueError,"鱼沼"):
                check.inspect_bank(bad,huitan=True,split=True,travel=True)
        check.inspect_bank(opened*2)
        check.inspect_bank(wet+pond,huitan=False)
        for wrong in (wet+pond,opened+line(1,check.HUITAN),opened.replace("M_HuitanWake","M_TaboWater"),
                      opened.replace("M_HuitanPool","M_DiluWater"),opened.replace("M_HuitanSteps","M_QianjieWater"),
                      opened+line(1,"JC_QIANJIE material=M_QianjieWater pool=M_DiluWater")):
            with self.assertRaisesRegex(ValueError,"鱼沼"):
                check.inspect_bank(wrong,huitan=True)
        with self.assertRaisesRegex(ValueError,"鱼沼"):
            check.inspect_bank(opened,huitan=False)
        for invalid in ("", pond, wet, pond + wet, wet + pond + pond,
                        near + pond, far + pond, wet.replace("shared_wet=1","shared_wet=0") + pond,
                        wet + pond.replace("DiluWater","YiheWater"),
                        wet + pond.replace("DiluWater","TaitingWater"),
                        near + far + pond, wet.replace("collision=0","collision=1") + pond,
                        wet.replace("DiluBead","Spring") + pond,
                        wet.replace("wet=1", "wet=0") + pond,
                        wet.replace("TaitingBank","YiheBank") + pond,
                        wet.replace("TaitingBank", "TingyingBank") + pond,
                        wet + pond.replace("DiluWater","ChengtingWater"),
                        wet.replace("YiheLilies", "TingyingLilies") + pond,
                        wet + pond.replace("DiluWater", "QingboWater"),
                        wet + pond.replace("DiluWater", "YuZhaoWater"),
                        wet + pond.replace("DiluWater", "TingyingWater"),
                        wet + pond.replace("12.00", "0.00")):
            with self.subTest(sequence=invalid), self.assertRaisesRegex(ValueError, "鱼沼"):
                check.inspect_bank(invalid)

    def test_drained_bridge_and_refill(self):
        high = line(5, "JC_POND tide=125.00 submerged=3 lilies=1")
        low = line(10, "JC_POND tide=-830.00 submerged=0 lilies=0")
        check.inspect_pond(high + high + low + low + high + low)
        for invalid in ("", high + low, low + high + low,
                        high + low.replace("lilies=0", "lilies=1") + high,
                        high + low.replace("submerged=0", "submerged=1") + low + high,
                        high + low + high.replace("125.00", "113.00")):
            with self.subTest(sequence=invalid), self.assertRaisesRegex(ValueError, "鱼沼"):
                check.inspect_pond(invalid)

    def test_portico_after_recession(self):
        shut = line(276, "JC_DOOR pulls=1 lotus=0 cloth=0")
        opened = line(736, "JC_DOOR pulls=0 lotus=1 cloth=1")
        shot = line(104, 'Tracing Screenshot "JinCi_Passage"')
        cleared = line(150, "JC_DOOR_CLEAR mask=7")
        views = dict.fromkeys(("JinCi_Shut", "JinCi_Ajar", "JinCi_Passage"), "front")
        good = shut + opened + shot + cleared
        check.inspect_portico(good, views)
        for event in (shut, opened, shot, cleared):
            with self.subTest(missing=event), self.assertRaises(ValueError):
                check.inspect_portico(good.replace(event, ""), views)
        for bad in (opened + shut + shot + cleared, shut + opened + cleared + shot,
                    good.replace("mask=7", "mask=0"), good.replace("lotus=1", "lotus=0"),
                    good.replace("pulls=0", "pulls=1"), good.replace("cloth=1", "cloth=0")):
            with self.subTest(event=bad), self.assertRaises(ValueError):
                check.inspect_portico(bad, views)
        with self.assertRaisesRegex(ValueError, "机位"):
            check.inspect_portico(good, dict(views, JinCi_Ajar="side"))

    def test_hero_mesh_and_collision(self):
        for invalid in ("", "JC_PILGRIM mesh=SK_ShenTingHero collision=0",
                        "JC_PILGRIM mesh=SK_ShenTingWillow collision=0",
                        "JC_PILGRIM mesh=SK_ShenTingHeron collision=0",
                        "JC_PILGRIM mesh=SK_ShenTingYun collision=0",
                        "JC_PILGRIM mesh=SK_ShenTingLan collision=0",
                        "JC_PILGRIM mesh=SK_ShenTingHeng collision=0",
                        "JC_PILGRIM mesh=SK_ShenTingJiyue collision=0",
                        "JC_PILGRIM mesh=SK_ShenTingLangyu collision=0",
                        "JC_PILGRIM mesh=SK_ShenTingLingxiao collision=0",
                        "JC_PILGRIM mesh=SK_ShenTingQingheng collision=0",
                        "JC_PILGRIM mesh=SK_ShenTingZhaolin collision=0",
                        "JC_PILGRIM mesh=SK_ShenTingYanqing collision=0",
                        "JC_PILGRIM mesh=SK_ShenTingMingche collision=1"):
            self.log(ROUTE, invalid)
            with self.subTest(rig=invalid), self.assertRaisesRegex(ValueError, "沈汀"):
                check.inspect_log("route")

    def test_hero_consistent_across_spawns(self):
        current = line(0, "JC_PILGRIM mesh=SK_ShenTingMingche collision=0")
        baseline = line(1, "JC_PILGRIM mesh=SK_ShenTingYanqing collision=0")
        check.inspect_hero("current", current + current)
        check.inspect_hero("oldyanqing", baseline + baseline, "Yanqing")
        for second in (baseline, current.replace("collision=0", "collision=1")):
            with self.subTest(second=second), self.assertRaisesRegex(ValueError, "沈汀"):
                check.inspect_hero("mixed", current + second)

    def test_revisit_fast_switch_and_route_order(self):
        for body, zones in (
            (ROUTE + INTERIOR + COURT + APPROACH, ("walk", "court")),
            (COURT + BEDS + INTERIOR + COURT + APPROACH + WALK, ("court", "walk")),
            (APPROACH + WALK + line(165, "JC_LIGHT region=approach csm=9800"), ("walk",)),
            (INTERIOR + COURT + BEDS, ("court",)),
        ):
            with self.subTest(zones=zones):
                self.log(body)
                check.inspect_log("route", zones=zones)

    def test_unexpected_zone_and_wrong_order(self):
        self.log(ROUTE)
        for zones in (("court",), ("walk",), ("court", "walk")):
            with self.subTest(zones=zones), self.assertRaisesRegex(ValueError, "首次进入顺序"):
                check.inspect_log("route", zones=zones)

    def test_qingbo_and_previous_garden_are_distinct(self):
        current = CYPRESS + ROUTE
        previous = current.replace("1173524", "291218").replace("75156", "23132")
        for old, good, bad in ((True, previous, current), (False, current, previous)):
            with self.subTest(old=old):
                check.inspect_garden("study", good, ("walk", "court"), old_garden=old)
                with self.assertRaisesRegex(ValueError, "三角面数"):
                    check.inspect_garden("study", bad, ("walk", "court"), old_garden=old)

    def test_old_shrubs_require_an_explicit_baseline(self):
        previous = (CYPRESS+ROUTE).replace("1173524","822994").replace("75156","62932")
        check.inspect_garden("old", previous, ("walk","court"), old_shrubs=True)
        for baseline,body in ((False,previous),(True,CYPRESS+ROUTE)):
            with self.assertRaisesRegex(ValueError, "三角面数"):
                check.inspect_garden("mixed",body,("walk","court"),old_shrubs=baseline)

    def test_prebuilt_late_or_missing_beds(self):
        for body in (WALK + APPROACH + COURT + BEDS,
                     ROUTE.replace("[  1]LogTemp: Display: JC_GARDEN", "[  2]LogTemp: Display: JC_GARDEN"),
                     APPROACH + COURT + BEDS, APPROACH + WALK + COURT,
                     APPROACH + INTERIOR + ROUTE):
            with self.subTest(body=body), self.assertRaisesRegex(ValueError, "创建"):
                self.log(body)
                check.inspect_log("route")

    def test_taijing_changes_only_court_geometry(self):
        current = CYPRESS + ROUTE.replace("75156", "126108")
        check.inspect_garden("new", current, ("walk", "court"), taijing=True)
        with self.assertRaisesRegex(ValueError, "三角面数"):
            check.inspect_garden("legacy", current, ("walk", "court"))
        with self.assertRaisesRegex(ValueError, "三角面数"):
            check.inspect_garden("missing", CYPRESS + ROUTE, ("walk", "court"), taijing=True)

    def test_duplicate_or_incorrect_metrics(self):
        for body, error in ((ROUTE + APPROACH + WALK, "重复创建"),
                            (ROUTE + BEDS, "重复创建"),
                            (ROUTE.replace("75156", "62931"), "三角面数"),
                            (ROUTE.replace("batches=40", "batches=39"), "批次"),
                            (ROUTE.replace("ready=1", "ready=0"), "未就绪"),
                            (ROUTE.replace("2.256", "nan"), "指标不全"),
                            (ROUTE + "JC_GARDEN_LIFE walk=40 court=8 triangles=272790 ready=1\n", "JC_GARDEN_LIFE")):
            with self.subTest(body=body), self.assertRaisesRegex(ValueError, error):
                self.log(body)
                check.inspect_log("route")

    def test_log_predates_map_or_binary(self):
        log = self.log(ROUTE)
        for asset, error in ((check.DETAIL, "精细地图"), (check.BINARY, "游戏模块")):
            with self.subTest(asset=asset), self.assertRaisesRegex(ValueError, error):
                for path in (check.DETAIL, check.BINARY):
                    os.utime(path, (100, 100))
                os.utime(log, (110, 110))
                os.utime(asset, (120, 120))
                check.inspect_log("route")


if __name__ == "__main__":
    unittest.main()

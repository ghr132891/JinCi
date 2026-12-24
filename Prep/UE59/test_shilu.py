from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'Tools'))
from check_playtest import inspect_shilu


class LoftPaint(unittest.TestCase):
    def test_gate_placeholder(self):
        from tempfile import TemporaryDirectory
        from check_playtest import inspect_gate_paint
        from PIL import Image
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            frame = Image.new("RGB", (1400, 850), (120, 38, 30))
            frame.save(folder/"JinCi_Start.png")
            inspect_gate_paint(folder)
            blank = frame.copy()
            blank.paste((80, 91, 94), (577,365,825,445))
            blank.save(folder/"JinCi_Start.png")
            with self.assertRaisesRegex(ValueError, "鱼沼入场倒影"):
                inspect_gate_paint(folder)
            frame.paste((55, 55, 55), (1110, 160, 1370, 440))
            frame.save(folder/"JinCi_Start.png")
            with self.assertRaisesRegex(ValueError, "鱼沼门扇"):
                inspect_gate_paint(folder)

    def test_cistern_missing_water_or_reflections(self):
        from tempfile import TemporaryDirectory
        from check_playtest import inspect_cistern_paint
        from PIL import Image
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            frame = Image.new("RGB", (1400,850), (8,25,38))
            image = folder / "JinCi_Cistern.png"
            frame.paste((88,60,45), (520,330,1000,375))
            frame.save(image)
            inspect_cistern_paint(folder)
            for box in ((805,430,970,580), (520,330,1000,375)):
                missing = frame.copy()
                missing.paste((15,18,20), box)
                missing.save(image)
                with self.assertRaisesRegex(ValueError, "听水潭"):
                    inspect_cistern_paint(folder)

    def test_hall_placeholder(self):
        from tempfile import TemporaryDirectory
        from check_playtest import inspect_hall_paint
        from PIL import Image
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            frame = Image.new("RGB", (1400,850), (77,41,22))
            target = folder / "JinCi_Hall.png"
            frame.save(target)
            inspect_hall_paint(folder)
            for box in ((395,280,550,400), (840,280,1000,400), (620,210,710,350)):
                missing = frame.copy()
                missing.paste((33,33,33), box)
                missing.save(target)
                with self.assertRaisesRegex(ValueError, "圣母殿"):
                    inspect_hall_paint(folder)

    def test_mountain_placeholder(self):
        from tempfile import TemporaryDirectory
        from check_playtest import inspect_mountain_paint
        from PIL import Image
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            frame = Image.new("RGB", (1400,850), (100,95,90))
            frame.paste((60,100,55), (444,238,554,320))
            frame.save(folder/"JinCi_Mountain.png")
            with self.assertRaisesRegex(ValueError, "山门石道"):
                inspect_mountain_paint(folder)
            for x in range(650,920,2):
                frame.paste((115,110,105), (x,450,x+1,550))
            frame.save(folder/"JinCi_Mountain.png")
            inspect_mountain_paint(folder)
            frame.paste((90,90,90), (444,238,554,320))
            frame.save(folder/"JinCi_Mountain.png")
            with self.assertRaisesRegex(ValueError, "山门树冠"):
                inspect_mountain_paint(folder)

    def test_ready_before_first_rain(self):
        from check_playtest import inspect_dancai
        log = ("JC_DANCAI materials=16 missing=16 busy=0 requested=1 ms=2.1 frame=20\n"
               "JC_DANCAI materials=16 missing=0 busy=0 requested=0 ms=0.01 frame=88\n"
               "JC_RAFTERS ready=1\n"
               "JC_DANCAI_RELEASE pending=0 waited=0.0 delta=0.016 entry=1\nJC_LOFT_VIEW eye_x=1508")
        inspect_dancai(log)
        batch = log.split("\n",1)[0]+"\n"
        inspect_dancai(batch.replace("frame=20","frame=19")+log)
        for bad in (batch+log, log.replace("requested=1","requested=2"), log.replace("pending=0", "pending=1"), log.replace("waited=0.0", "waited=1.6"),
                    log.replace("materials=16", "materials=0"), log.split("\n", 1)[1],
                    log.replace("JC_LOFT_VIEW", "late"), log.replace("entry=1", "entry=0")):
            with self.assertRaises(ValueError):
                inspect_dancai(bad)

    def test_check_both_sides_and_both_views(self):
        from tempfile import TemporaryDirectory
        from check_playtest import inspect_loft_paint
        from PIL import Image
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            for view in ("Rafters", "Rain"):
                Image.new("RGB", (1400, 850), (20, 70, 80)).save(folder/f"JinCi_{view}.png")
            inspect_loft_paint(folder)
            for view, side in (("Rain", 700), ("Rafters", 0)):
                image = Image.new("RGB", (1400, 850), (20, 70, 80))
                image.paste((55, 55, 55), (side, 0, side+700, 850))
                image.save(folder/f"JinCi_{view}.png")
                with self.assertRaisesRegex(ValueError, view):
                    inspect_loft_paint(folder)


    def test_rain_right_rails_independent_of_patrol(self):
        from tempfile import TemporaryDirectory
        from check_playtest import inspect_loft_paint
        from PIL import Image
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            image = Image.new("RGB", (1400, 850), (20, 70, 80))
            image.save(folder/"JinCi_Rafters.png")
            rails = [(1210, 450, 1395, 510), (1210, 530, 1395, 650)]
            image.paste((55, 55, 55), (700, 0, 1400, 850))
            for box in rails:
                image.paste((15, 31, 32), box)
            image.save(folder/"JinCi_Rain.png")
            inspect_loft_paint(folder)
            for box in rails:
                missing = image.copy()
                missing.paste((20, 70, 80), (970, 480, 1200, 625))
                missing.paste((55, 55, 55), box)
                missing.save(folder/"JinCi_Rain.png")
                with self.assertRaisesRegex(ValueError, "Rain"):
                    inspect_loft_paint(folder)


class CourtStone(unittest.TestCase):
    def test_mound_alignment(self):
        from qingjie_mask import gate_mounds
        walk = ('JC_TEMPLE_WALK pieces=4291 supports=136 ready=1\nJC_TAIGEN_ANCHORS materials=3\n'
                'JC_SHILU court=M_JieyinCourt count=6 bound=1\nJC_GARDEN_ZONE zone=walk batches=40\n')
        plants = ''.join(f'JC_JIEYIN bank={s} east={e} mound={i} x={x:.2f} y={y:.2f}\n'
                         for s,e,i,x,y,_ in gate_mounds())
        self.assertEqual(plants.count('JC_JIEYIN '),20)
        inspect_shilu('reload',(walk+plants)*2,beds=True)
        for bad in (walk,walk+plants*2,walk+plants+'-JinCiOldJieyin',
                    walk+plants.replace('-9890.00','-9891.00',1),
                    walk.replace('M_JieyinCourt','M_ShiluCourt')+plants):
            with self.assertRaises(ValueError):
                inspect_shilu('mismatch',bad,beds=True)

    def test_material_binding(self):
        walk = 'JC_TEMPLE_WALK pieces=4291 supports=136 ready=1\nJC_TAIGEN_ANCHORS materials=3\n'
        flags = 'JC_SHILU court=M_ShiluCourt count=6 bound=1\n'
        before = flags.replace('M_ShiluCourt', 'M_QingjieCourt')
        inspect_shilu('repeat', (walk+flags)*2)
        inspect_shilu('previous', '-JinCiOldShilu\n'+walk+before, active=False)
        for bad in ('', before, flags*2, flags+'-JinCiOldShilu', flags.replace('6', '5'),
                    flags.replace('bound=1', 'bound=0')):
            with self.assertRaises(ValueError):
                inspect_shilu('invalid', walk+bad)

"""Frame boundaries and capture markers for standalone approach launches."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Tools"))
from chuguang_check import distribution, sky
from check_playtest import inspect_garden


class ChuguangTest(unittest.TestCase):
    def test_windows(self):
        frames = [14000, 208] + [16] * 318
        frames[20], frames[21], frames[319] = 89, 50, 93
        self.assertEqual(distribution(frames), (14000, 208, 89, 585, 16, 16, 319, 93, 1))
        for bad in (frames[:-1], frames + [16], [0] + frames[1:], frames[:-1] + [float("nan")]):
            with self.assertRaises(ValueError):
                distribution(bad)

    def test_queue(self):
        update = "JC_CHUGUANG meshes=44 remaining=0 ms=12.05\n"
        light = "JC_LIGHT region=approach\n"
        clear = "JC_CHUGUANG frame=1 sky=0 shaders=1 textures=0 meshes=0\n"
        pending = clear.replace("sky=0", "sky=1")
        self.assertEqual(sky(light + update + clear, False), 1)
        self.assertEqual(sky(pending + clear.replace("frame=1", "frame=64"), True), 64)
        for bad in (update + light + clear, light + update * 2 + clear, light + clear,
                    light + update + pending, light + update + clear * 2):
            with self.assertRaises(ValueError):
                sky(bad, False)

    def test_direct_court_proof(self):
        start = "LogInit: Command Line: /Game/Maps/L_JinCi_Detail -game -JinCiProof\n"
        tree = "JC_QINIAN ready=1 meshes=3 collision=0 original=0\n"
        ready = "[  0]LogTemp: Display: JC_CHUGUANG meshes=37 remaining=0 ms=16.515\n"
        light = "[  1]LogTemp: Display: JC_LIGHT region=court\n"
        bed = "[  1]LogTemp: Display: JC_GARDEN_ZONE zone=court batches=8 triangles=75156 ready=1 build_ms=26.1\n"
        inspect_garden("proof", start + tree + ready + light + bed, ("court",))
        for bad in (ready * 2 + light + bed, light + ready + bed, ready + bed + light,
                    ready.replace("[  0]", "[  1]") + light + bed,
                    ready + (light + bed).replace("[  1]", "[  2]"),
                    ready + light + bed.replace("[  1]", "[  2]")):
            with self.assertRaises(ValueError):
                inspect_garden("proof", start + tree + bad, ("court",))
        with self.assertRaises(ValueError):
            inspect_garden("proof", tree + ready + light + bed, ("court",))

    def test_first_visible_walk(self):
        tree = "JC_QINIAN ready=1 meshes=3 collision=0 original=0\n"
        light = "[  0]LogTemp: Display: JC_LIGHT region=approach\n"
        ready = "[  0]LogTemp: Display: JC_CHUGUANG meshes=44 remaining=0 ms=15.013\n"
        bed = "[  1]LogTemp: Display: JC_GARDEN_ZONE zone=walk batches=40 triangles=1173524 ready=1 build_ms=18.33\n"
        inspect_garden("launch", tree + light + ready + bed, ("walk",))
        for bad in (light + bed, ready + light + bed, light + ready * 2 + bed,
                    light + ready + bed.replace("[  1]", "[  2]"), light + ready.replace("[  0]", "[  1]") + bed):
            with self.assertRaises(ValueError):
                inspect_garden("launch", tree + bad, ("walk",))

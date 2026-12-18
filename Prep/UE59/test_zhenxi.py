"""Synthetic startup captures use UE's zero-based frame numbers."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Tools"))
import zhenxi_check as trace


class ZhenxiTests(unittest.TestCase):
    def test_both_sides_of_warmup_and_last_frame(self):
        times = [13000, 210] + [20] * 518
        times[20] = 225
        times[21] = 50
        times[119] = 89
        times[120] = 75
        times[519] = 55
        rdg = [0.1] * 520
        rdg[119] = 64
        result = trace.summarize(times, rdg, 118)
        self.assertIn("early=20/225.00 warm=119/89.00 measured=120/75.00", result)
        self.assertIn("slow=119/89.00/64.00/n/a,120/75.00/0.10/n/a,519/55.00/0.10/n/a", result)

    def test_probe_is_an_observation(self):
        def probe(i, pending):
            return f"JC_CHUGUANG frame={i} sky={pending} shaders=0 textures=0 meshes=0\n"
        self.assertIsNone(trace.sky_clear(probe(1, 1)))
        self.assertEqual(trace.sky_clear(probe(1, 0)), 1)
        self.assertEqual(trace.sky_clear(probe(1, 1) + probe(104, 0)), 104)
        for bad in ("", probe(2, 1), probe(1, 1) + probe(320, 0), probe(1, 0) * 2):
            with self.assertRaises(ValueError):
                trace.sky_clear(bad)

    def test_bad_warmup_also_fails(self):
        for value in ("inf", "nan", "missing", "-1"):
            with self.assertRaises(ValueError):
                trace.series(["FrameTime"], [["12"], [value]], "FrameTime")
        for header in ([], ["RDG", "RDG"]):
            with self.assertRaises(ValueError):
                trace.series(header, [["1"]], "RDG")
        with self.assertRaises(ValueError):
            trace.summarize([20] * 519, [0] * 519, None)
        with self.assertRaises(ValueError):
            trace.summarize([20, 0] + [20] * 518, [0] * 520, None)

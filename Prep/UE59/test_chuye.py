"""Reject missing foreground finishes, late requests, dropped frames and blank foliage."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Tools"))
import chuye_check as study


class FirstLeavesTests(unittest.TestCase):
    def test_routes(self):
        garden = "JC_GARDEN_ZONE zone=walk batches=40"
        cypress = "JC_CUISE slots=2\n"
        added = ("JC_CHUYE menu=1 fans=M_QuantingLeaf bark=M_BaiguBark "
                 "grass=M_YejuLeaf queued=3 submit_ms=5.125\n")
        study.check_queue(garden, False, False)
        study.check_queue(cypress + garden, True, False)
        study.check_queue(cypress + added + garden, True, True)
        study.check_queue(cypress + added.replace("menu=1", "menu=0") + garden, False, True)
        for bad in (cypress + garden, cypress + added + added + garden, cypress + garden + added,
                    cypress + added.replace("M_QuantingLeaf", "M_LintingGrove") + garden,
                    cypress + added.replace("menu=1", "menu=0") + garden):
            with self.assertRaises(ValueError):
                study.check_queue(bad, True, True)

    def test_color_regions(self):
        for menu, full in ((True, (9000, 1500, 30)), (False, (105000, 29000, 59, 28000))):
            rows = dict.fromkeys(study.FRAMES, full)
            study.colors(rows, menu, True)
            for channel in range(len(full)):
                changed = list(full)
                changed[channel] = 0
                missing = {**rows, 9: tuple(changed)}
                study.colors(missing, menu, False)
                with self.assertRaises(ValueError):
                    study.colors(missing, menu, True)
            with self.assertRaises(ValueError):
                study.colors(dict.fromkeys(study.FRAMES, (0,) * len(full)), menu, False)
            del rows[9]
            with self.assertRaises(ValueError):
                study.colors(rows, menu, True)

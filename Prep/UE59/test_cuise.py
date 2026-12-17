"""Protect the early canopy, yellow leaves and bark independently."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Tools"))
from cuise_check import FRAMES, verify_colors, verify_queue


class CuiseTest(unittest.TestCase):
    def test_queue_scope(self):
        cmd = "LogInit: Command Line: -game"
        garden = "\nJC_GARDEN_ZONE zone=walk"
        marker = "\nJC_CUISE slots=2 canopy=M_LintingGrove queued=3 submit_ms=3.671"
        verify_queue(cmd + " -JinCiOldCuise" + garden, True)
        verify_queue(cmd + marker + garden, False)
        verify_queue(cmd + marker.replace("queued=3", "queued=0") + garden, False)
        for bad in (cmd + marker * 2 + garden, cmd + garden + marker,
                    cmd + marker.replace("slots=2", "slots=1") + garden,
                    cmd + marker.replace("queued=3", "queued=4") + garden):
            with self.assertRaises(ValueError):
                verify_queue(bad, False)
        with self.assertRaises(ValueError):
            verify_queue(cmd + " -JinCiOldCuise" + marker + garden, True)

    def test_early_tints(self):
        rows = dict.fromkeys(FRAMES, (8970, 1853, 31.07))
        rows[3] = (5679, 1341, 21.55)
        verify_colors(rows, False)
        for muted in ((2, 1341, 21.55), (5679, 6, 21.55), (5679, 1341, 2.72)):
            rows[3] = muted
            verify_colors(rows, True)
            with self.assertRaises(ValueError):
                verify_colors(rows, False)
        rows.pop(18)
        with self.assertRaises(ValueError):
            verify_colors(rows, True)

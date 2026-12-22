"""Catch render stalls that move across the 60-frame warm-up boundary."""
from contextlib import redirect_stdout
from importlib.util import find_spec
from io import StringIO
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'Tools'))


@unittest.skipUnless(find_spec('numpy') and find_spec('PIL'), 'UE image review environment required')
class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.cols = ['FrameTime', 'RenderThreadTime', 'GPUTime',
                     'Exclusive/RenderThread/RDG_Execute', 'Exclusive/GameThread/EventWait']
        self.rows = [[20, 19, 19, .2, 16] for _ in range(220)]
        self.rows[0][0] = 15600

    def report(self):
        from jiechu_check import startup
        result = StringIO()
        with patch('jiechu_check.read_capture', return_value=(self.cols, self.rows)), redirect_stdout(result):
            startup(Path('Saved/Jiechu/Example'), 'New03', 'example')
        return result.getvalue()

    def test_late_spike_below_percentile(self):
        self.rows[61] = [131.59, 131.61, 19.9, 85.87, 129.09]
        result = self.report()
        self.assertIn('P95 (1-59) 20', result)
        self.assertIn('over 33.33 ms (60-219) 1 peak frame 61', result)
        self.assertIn('131.59 131.61 19.9 85.87 129.09', result)

    def test_boundary_and_initial_load(self):
        self.rows[59][0] = 123
        self.rows[60][0] = 135
        self.rows[219][0] = 119
        result = self.report()
        self.assertIn('slowest (40-59) 59 ', result)
        self.assertIn('over 33.33 ms (60-219) 2 peak frame 60 ', result)

    def test_missing_counter(self):
        self.cols.pop()
        with self.assertRaisesRegex(ValueError, 'render thread counters'):
            self.report()

    def test_incomplete_capture(self):
        self.rows.pop()
        with self.assertRaisesRegex(ValueError, 'invalid steady'):
            self.report()

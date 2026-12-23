from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'Tools'))
from check_playtest import inspect_qupan


class CanalSkirts(unittest.TestCase):
    def test_sections(self):
        zone = 'JC_GARDEN_ZONE zone=walk batches=40 triangles=2233206 ready=1 build_ms=2.01\n'
        parts = [f'JC_QUPAN x={x} bank={s} tris=6942 nearest=985.3 gap=68.0 height=56.4 invalid=0\n'
                 for x in (-24452, -25330) for s in (1, -1)]
        rows = ''.join(parts[::-1])+zone
        self.assertEqual(inspect_qupan('walk', rows, active=True), 27768)
        self.assertEqual(inspect_qupan('two journeys', rows*2), 27768)
        self.assertEqual(inspect_qupan('historical', zone), 0)
        self.assertEqual(inspect_qupan('fallback', zone, active=False), 0)
        for bad in (zone, rows+parts[0], rows.replace(parts[0],parts[1]),
                    rows.replace('6942', '6943'), rows.replace('985.3', '345.2'),
                    rows.replace('68.0', '0.0'), rows.replace('56.4', '104.8'),
                    rows.replace('invalid=0', 'invalid=1'), '-JinCiOldQupan '+rows):
            with self.assertRaises(ValueError):
                inspect_qupan('bad', bad, active=True)
        with self.assertRaises(ValueError):
            inspect_qupan('unexpected', rows, active=False)

"""The ramp may only become walkable after the north winch finishes."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'Tools'))
from diaojie_check import trace


def winch():
    lines = ['JC_DIAOJIE_END frames=450']
    for i in range(450):
        step = i % 150
        t = np.clip((step-6)/105., 0., 1.)
        phase = 1 if step < 6 else 2 if step < 112 else 3
        level = 125.-955.*t*t*(3.-2.*t)
        s = np.clip((t-.08)/.92, 0., 1.)
        angle = np.radians(97.*(1.-s)**2*(1.+2.*s))
        x = 1585.-460.*np.cos(angle)-336.*np.sin(angle)
        z = 1400.+460.*np.sin(angle)-336.*np.cos(angle)
        lines.append(f'JC_DIAOJIE_RUN i={i} phase={phase} level={level:.2f} visible=1 fixed=1 '
                     f'top={int(phase == 3)} x={x:.2f} z={z:.2f}')
    return '\n'.join(lines)


class DrawFlight(unittest.TestCase):
    def test_lock_and_path(self):
        good = winch()
        self.assertEqual(trace(good, True).shape, (450, 3))
        for bad in (good.replace('top=0', 'top=1'), good.replace('top=1', 'top=0'),
                    good.replace('fixed=1', 'fixed=0'), good.replace('z=1064.', 'z=1054.'),
                    good.replace('i=300 ', 'i=301 '), good.replace('x=1125.', 'x=1150.'),
                    good.replace('level=-830.', 'level=-800.'), good + '\nJC_SAVE '):
            with self.assertRaises(ValueError):
                trace(bad, True)

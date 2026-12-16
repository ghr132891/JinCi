"""Sample the same coping data shipped with the pond, without UE or Blender."""
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'Tools'))
import xilan


class BankProfile(unittest.TestCase):
    def test_course_depths_and_openings(self):
        rows,counts=xilan.profile()
        self.assertEqual(counts,[91,92,91,91,70,67,66,70,67])
        self.assertEqual(len(rows),64)
        for side in range(4):
            for course in range(16):
                row=rows[16*side+course]
                self.assertEqual(len(row),3*xilan.WIDTH)
                if course>=9:
                    self.assertFalse(any(row))
                    continue
                depths=row[0::3]
                self.assertFalse(any(depths[1500:2596]))
                self.assertFalse(any(depths[:30]+depths[-30:]))
                for band in (depths[50:1450],depths[-1450:-50]):
                    self.assertTrue(all(band))
                    average=28+sum(band)/len(band)/10
                    target=(44.2,36.1,32.8)[min(course,2)]
                    self.assertLess(abs(average-target),2.)
                self.assertEqual(max(row[1::3]),255)
                self.assertEqual(min(row[1::3]),0)

    def test_texture_and_stair_isolation(self):
        data=xilan.texture_bytes()
        self.assertEqual(data,xilan.texture_bytes())
        self.assertEqual(data[16:24],bytes.fromhex('0000100000000040'))
        source=SimpleNamespace(backwash='pool',rim='edge',slope='steps')
        profile=xilan.finish(source)
        self.assertEqual(vars(source),dict(backwash='pool',rim='edge',slope='steps'))
        self.assertEqual(profile.slope,source.slope)
        self.assertNotIn('COURSES',profile.backwash)
        self.assertIn('AshlarSampler',profile.backwash)
        self.assertIn('capillary',profile.rim)

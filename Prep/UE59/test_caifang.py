"""The new friezes must replace only the two named entrances."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'Tools'))
from caifang_check import beams

SAMPLE='''JC_CAIFANG x=-29300 beams=4 flowers=212 faces=2626 invalid=0 material=M_Scroll collision=0 shadow=1
JC_CAIFANG x=-18800 beams=5 flowers=319 faces=3710 invalid=0 material=M_Scroll collision=0 shadow=1
'''


class Friezes(unittest.TestCase):
    def test_versions(self):
        beams(SAMPLE,True)
        beams('',False)
        with self.assertRaises(ValueError):
            beams(SAMPLE,False)

    def test_missing_or_repeated(self):
        for rows in ('',SAMPLE.splitlines()[0],SAMPLE+SAMPLE):
            with self.assertRaises(ValueError):
                beams(rows,True)

    def test_mesh_and_material(self):
        for a,b in [('x=-18800','x=-6530'),('invalid=0','invalid=1'),('319','318'),
                    ('faces=3710','faces=5010'),('beams=4','beams=5'),('shadow=1','shadow=0'),
                    ('M_Scroll','MI_Gold'),('collision=0','collision=1')]:
            with self.subTest(a=a),self.assertRaises(ValueError):
                beams(SAMPLE.replace(a,b),True)

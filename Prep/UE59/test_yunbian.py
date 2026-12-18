"""Guard controls for the paired UE entrance captures."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'Tools'))
from yunbian_check import BOARDS, FRAMES, VIEWS, verify_log


def sample(active=True):
    lines=['JC_TEMPLE_WALK pieces=4312 supports=136 ready=1',
           'JC_GARDEN_ZONE zone=walk batches=40 triangles=1986130 ready=1',
           'JC_WENJIN part=rim count=2 material=M_WenjinBrass collision=0',
           'JC_WENJIN part=tablet count=1 material=M_WenjinStone collision=0']
    if active:
        lines.extend('JC_YUNBIAN mesh=SM_Yunbian'+x+' slots=2 collision=0 shadow=1' for x in BOARDS)
    lines.extend(f'JC_YUNBIAN_VIEW shot={v} frame={f}' for v,f in zip(VIEWS,FRAMES))
    lines.extend(f'JC_ART_CAMERA eye={i}' for i in range(6))
    return '\n'.join(lines+['JC_YUNBIAN_END frames=8','LogExit: Exiting.'])


class Boards(unittest.TestCase):
    def test_pair(self):
        for active in (True,False):
            self.assertEqual(len(verify_log(sample(active),active)[1]),6)

    def test_wrong_build(self):
        for active in (True,False):
            with self.assertRaises(ValueError):
                verify_log(sample(active),not active)

    def test_controls(self):
        for a,b in [('supports=136','supports=137'),('collision=0','collision=1'),
                    ('shadow=1','shadow=0'),('z=587','z=585'),('slots=2','slots=1'),
                    ('frame=54','frame=55'),('eye=2','eye=3'),('tablet','removed'),
                    ('LogExit','JC_FAIL'),('triangles=1986130','triangles=1')]:
            with self.subTest(a=a),self.assertRaises(ValueError):
                verify_log(sample().replace(a,b),True)

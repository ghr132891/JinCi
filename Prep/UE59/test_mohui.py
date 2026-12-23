from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'Tools'))
from check_playtest import inspect_mohui


class InkChannel(unittest.TestCase):
    def test_order(self):
        first = 'JC_TEMPLE_WALK pieces=4291\nJC_MOHUI x=-27900 marks=2 material=M_ShequFanWater\n'
        second = 'JC_MOHUI x=-26400 marks=5 material=M_ShequWater\n'
        third = 'JC_MOHUI x=-24900 marks=9 material=M_MohuiWater\n'
        ok = first+second+third
        old = ok.replace('M_MohuiWater', 'M_ShequWater')
        inspect_mohui('twice', ok*2)
        clear = ok.replace('M_ShequFanWater', 'M_QuchiWater')
        inspect_mohui('current', clear*2, quchi=True)
        middle = clear.replace('M_ShequWater','M_YingquWater')
        inspect_mohui('both',middle*2,quchi=True,yingqu=True)
        final = middle.replace('M_MohuiWater','M_HuiguangWater')
        inspect_mohui('last',final*2,huiguang=True)
        for bad in (middle,final+middle,'-JinCiOldHuiguang '+final,final.replace('marks=9','marks=8')):
            with self.assertRaises(ValueError):
                inspect_mohui('last',bad,huiguang=True)
        for bad in (clear, middle+clear, '-JinCiOldYingqu '+middle, middle.replace('marks=5','marks=9')):
            with self.assertRaises(ValueError):
                inspect_mohui('second',bad,quchi=True,yingqu=True)
        for bad in (ok, clear+ok, '-JinCiOldQuchi '+clear, clear.replace('marks=2', 'marks=1')):
            with self.assertRaises(ValueError):
                inspect_mohui('first', bad, quchi=True)
        inspect_mohui('prior', '-JinCiOldMohui '+old, active=False)
        for bad in (old, first+third+second, ok+third, ok.replace('marks=9','marks=5'),
                    ok.replace('M_ShequWater','M_MohuiWater'), ok+'-JinCiOldMohui'):
            with self.assertRaises(ValueError):
                inspect_mohui('bad', bad)

    def test_debug_keys(self):
        section = (ROOT/'Config/DefaultInput.ini').read_text().split('[/Script/Engine.PlayerInput]')[1]
        self.assertIn('-DebugExecBindings=(Key=F5,Command="viewmode shadercomplexity")', section)
        self.assertIn('-DebugExecBindings=(Key=F9,Command="shot showui")', section)
        self.assertNotIn('!DebugExecBindings', section)

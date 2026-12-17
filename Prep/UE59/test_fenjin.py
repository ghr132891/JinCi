"""Keep the Mac pipeline experiment scoped and retain the late-frame checks."""
import configparser
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"Tools"))
from fenjin_check import timings


class FenjinTest(unittest.TestCase):
    def test_platform_scope(self):
        ini=configparser.ConfigParser()
        ini.read(ROOT/'Config/Mac/MacEngine.ini')
        self.assertEqual(ini.getint('SystemSettings','r.AsyncPipelineCompile'),2)
        self.assertEqual(ini.getint('SystemSettingsEditor','r.AsyncPipelineCompile'),1)
        self.assertNotIn('r.AsyncPipelineCompile',(ROOT/'Config/DefaultEngine.ini').read_text())

    def test_gate_window(self):
        rows=[20.]*220
        rows[0],rows[122],rows[124],rows[142],rows[143],rows[219]=5000.,160.,480.,78.,51.,320.
        prior,first,peak,total,late,typical,full,worst=timings(rows,True)
        self.assertEqual((first,peak,total,late,typical,worst),(160.,480.,1078.,320.,20.,5000.))
        self.assertEqual(prior+total+sum(rows[143:]),full)
        self.assertEqual(timings(rows,False)[:3],(0,5000.,20.))
        self.assertEqual(timings(rows,False)[4],480.)

    def test_missing_or_invalid(self):
        for row in ([20.]*219,[20.]*221,[20.]*219+[0],[20.]*219+[float('nan')]):
            with self.assertRaises(ValueError):
                timings(row,True)

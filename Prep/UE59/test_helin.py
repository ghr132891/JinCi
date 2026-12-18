"""Check full registration timing, including the deferred work."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'Tools'))
from helin_check import costs, state

LOG='''JC_GARDEN_ZONE zone=walk batches=40 triangles=1986130 ready=1 build_ms=18.524
JC_GARDEN_COST zone=walk generate_ms=0.021 copy_ms=1.002 register_ms=17.000 other_ms=0.501
JC_YUYIN staged=1 casts=8 deferred=26
JC_HELIN batch=1 patches=40 deferred=26 setup_ms=0.005 submit_ms=0.039 flush_ms=16.955
JC_LINTING_WALK jobs=10 ready_at_entry=10 lead_ms=130.400
JC_YUYIN_WAKE count=22 x=-20450 y=0
'''


class Helin(unittest.TestCase):
    def test_standalone_opt_in(self):
        root=Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory() as folder:
            editor=Path(folder)/'Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor'
            editor.parent.mkdir(parents=True)
            editor.write_text('#!/bin/bash\nprintf "%s\\n" "$@"\n')
            editor.chmod(0o700)
            for level,enabled,tools in (('detail','1','0'),('detail','0','0'),
                                        ('detail','1','1'),('whitebox','1','0')):
                env=dict(os.environ,UE_ENGINE=folder,JINCI_BATCH_GARDEN=enabled,JINCI_PLAY_TOOLS=tools)
                args=subprocess.check_output(['bash','Tools/jinci.sh','court',level],
                                             cwd=root,env=env,text=True).splitlines()
                self.assertEqual(args.count('-AsyncStaticMeshCompilation=0'),
                                 int(level=='detail' and enabled=='1' and tools=='0'))
                self.assertIn('-JinCiCourt',args)

    def test_paths(self):
        self.assertEqual(costs(LOG,True)['register'],17)
        normal=LOG.replace('batch=1','batch=0').replace('0.039','16.995').replace('16.955','0.000')
        self.assertEqual(costs(normal,False)['register'],17)
        self.assertEqual(state(LOG),state(normal))
        self.assertNotEqual(state(LOG),state(normal.replace('count=22','count=12')))

    def test_invalid_registration(self):
        for bad in (LOG+LOG,LOG.replace('batch=1','batch=0'),LOG.replace('casts=8','casts=20'),
                    LOG.replace('patches=40','patches=39'),LOG.replace('16.955','0.000'),
                    LOG.replace('0.039','0.940'),LOG.replace('26','4',1),
                    LOG.replace('0.039','16.995').replace('16.955','0.000')):
            with self.subTest(log=bad),self.assertRaises(ValueError):
                costs(bad,True)

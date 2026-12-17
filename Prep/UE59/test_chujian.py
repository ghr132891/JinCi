"""Guard the launcher's isolated gameplay profile and the menu study."""
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Tools"))
from chujian_check import verify_profile


class ChujianTest(unittest.TestCase):
    def test_standalone_flags(self):
        for mode in (None, "0", "1"):
            env = os.environ.copy()
            env.pop("JINCI_PLAY_TOOLS", None)
            if mode is not None:
                env["JINCI_PLAY_TOOLS"] = mode
            args = subprocess.check_output([
                "bash", "-uc", 'source Tools/standalone.sh; echo "${jinci_standalone_args[@]}"'
            ], cwd=ROOT, env=env, text=True)
            self.assertEqual(args.split(), ["-game"] if mode == "1" else ["-game", "-DisablePython"])

    def test_profile_evidence(self):
        shared = "\nStarting MCP server on port 8609\nLogAssetRegistry: Completed OnFilesLoaded.Broadcast:"
        cmd = "LogInit: Command Line: -game"
        off = "\nPython disabled via command-line flag '-DisablePython'"
        full = cmd + "\nLogPython: Display: Running start-up script" + shared
        sync = cmd + " -DisablePython" + off + shared
        trial = cmd + " -DisablePython -AssetGatherSync=false" + off + shared
        for log, name in ((full, "Full"), (sync, "Sync"), (trial, "Play")):
            verify_profile(log, name)
            for bad in (log.replace("8609", "8601"), log.replace(shared, ""),
                        log.replace("OnFilesLoaded", "Pending"), log + "\n" + cmd,
                        log.replace(off, "") if name != "Full" else log + off):
                with self.assertRaises(ValueError):
                    verify_profile(bad, name)
        with self.assertRaises(ValueError):
            verify_profile(trial, "Sync")
        with self.assertRaises(ValueError):
            verify_profile(sync.replace("-game", "-game -AssetGatherSync=true"), "Sync")
        with self.assertRaises(ValueError):
            verify_profile(trial + "\nthreading support is disabled", "Play")

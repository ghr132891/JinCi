"""Offline UE CSV fixtures for the timing and fixed-camera checks."""
from contextlib import redirect_stderr, redirect_stdout
import csv
from io import StringIO
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Tools"))
import frame_report as report


FIELDS = [f"View/{name}{axis}" for name in ("Pos", "Forward", "Up") for axis in "XYZ"]
POSE = [-4590.25, -17, 658, .8, .6, 0, 0, 0, 1]


class FrameReportTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def fixture(self, name="run", *, pose=POSE, fields=FIELDS, changes=None, frames=520,
                ue=True, command="-game -JinCiCourt -JinCiBench", footer=True):
        path = self.folder / (name + ".csv")
        base = (["EVENTS"] if ue else []) + list(report.TIMES) + [report.INSTANCES]
        with path.open("w", newline="", encoding="utf-8-sig") as stream:
            writer = csv.writer(stream)
            writer.writerow(base if ue else base + fields)
            for i in range(1, frames + 1):
                row = ([""] if ue else []) + [30 if i <= 120 else 20, 19, 2, 4, 177]
                # UE can append counters during warm-up and repeat the full header at the end.
                if i > 6 or not ue:
                    camera = dict(zip(FIELDS, pose))
                    camera.update((changes or {}).get(i, {}))
                    row.extend(camera[key] for key in fields)
                writer.writerow(row)
            if ue and footer:
                writer.writerow(base + fields)
                writer.writerow(["[HasHeaderRowAtEnd]", "1", "[commandline]", command])
        return path

    def cli(self, *args):
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            rc = report.main(list(map(str, args)))
        return rc, out.getvalue(), err.getvalue()

    def test_matching_ue_captures(self):
        first = self.fixture("first", changes={120: {"View/PosX": 9300, "View/ForwardX": -1}})
        second = self.fixture("second", fields=FIELDS[::-1], command="-game -jincibench")
        code, out, err = self.cli("--fixed-view", "--pool", first, second)
        self.assertEqual((code, err), (0, ""))
        self.assertIn("Combined  n=800  FrameTime=20.00ms FPS=50.00 P95=20.00ms", out)
        self.assertEqual(out.count("View@121 Pos="), 2)
        self.assertIn("Forward=(0.800000,0.600000,0.000000)", out)
        self.assertIn("Up=(0.000000,0.000000,1.000000)", out)

    def test_drift_on_each_axis_including_a_return_to_start(self):
        for axis, key in enumerate(FIELDS):
            with self.subTest(key=key):
                delta = .011 if axis < 3 else .0002
                file = self.fixture(changes={275: {key: POSE[axis] + delta}})
                code, out, err = self.cli("--fixed-view", file)
                self.assertEqual(code, 1)
                self.assertNotIn("FPS=", out)
                self.assertIn("camera drift", err)
                self.assertIn(key, err)

    def test_position_span_and_measured_boundaries(self):
        file = self.fixture(changes={
            121: {"View/PosY": -16.995},
            520: {"View/PosY": -17.005, "View/ForwardZ": .0001},
        })
        self.assertEqual(self.cli("--fixed-view", file)[0], 0)
        file = self.fixture(changes={121: {"View/PosY": -16.994}, 520: {"View/PosY": -17.006}})
        self.assertEqual(self.cli("--fixed-view", file)[0], 1)

    def test_windowed_and_offscreen_samples_are_not_pooled(self):
        first = self.fixture("first")
        second = self.fixture("second", command="-game -JinCiBench -RenderOffscreen")
        third = self.fixture("third", command="-game -JinCiBench -renderoffscreen")
        self.assertEqual(self.cli("--fixed-view", first, second)[0], 0)
        self.assertEqual(self.cli("--fixed-view", "--pool", second, third)[0], 0)
        for flags in ([], ["--fixed-view"]):
            code, out, err = self.cli(*flags, "--pool", first, second)
            self.assertEqual(code, 1)
            self.assertIn("cannot pool windowed and offscreen", err)
            self.assertNotIn("Combined", out)

    def test_different_views_fail_even_without_pool(self):
        first = self.fixture("first")
        for other in ([0, *POSE[1:]], [*POSE[:3], .6, -.8, 0, 0, 0, 1], [*POSE[:6], .6, -.8, 0]):
            with self.subTest(camera=other):
                second = self.fixture("second", pose=other)
                for flags in ([], ["--pool"]):
                    code, out, err = self.cli("--fixed-view", *flags, first, second)
                    self.assertEqual(code, 1)
                    self.assertIn("different camera views", err)
                    self.assertNotIn("Combined", out)
        code, out, err = self.cli("--pool", first, second)
        self.assertEqual(code, 0)
        self.assertIn("Combined", out)
        self.assertIn("warning: different camera views", err)

    def test_unlocked_capture_is_rejected_even_when_stationary(self):
        file = self.fixture(command="-game -JinCiBenchOther")
        self.assertIn("lacks -JinCiBench", self.cli("--fixed-view", file)[2])
        self.assertEqual(self.cli("--fixed-view", file)[0], 1)

    def test_missing_duplicate_and_corrupt_camera(self):
        for columns in ([], FIELDS[:-1], FIELDS + ["View/UpZ"]):
            file = self.fixture(fields=columns)
            code, _, err = self.cli("--fixed-view", file)
            self.assertEqual(code, 1)
            self.assertIn("missing or ambiguous View/", err)
        for invalid in ("", "nan", "inf", "bad"):
            file = self.fixture(changes={520: {"View/PosZ": invalid}})
            code, _, err = self.cli("--fixed-view", file)
            self.assertEqual(code, 1)
            self.assertIn("invalid View/PosZ in frame 520", err)
        for up in ([0, 0, 0], [.8, .6, 0]):
            file = self.fixture(pose=[*POSE[:6], *up])
            code, _, err = self.cli("--fixed-view", file)
            self.assertEqual(code, 1)
            self.assertIn("camera basis", err)

    def test_default_mode_warns_but_keeps_old_data(self):
        legacy = self.fixture("old", ue=False, fields=[])
        self.assertEqual(report.read_samples(legacy)["FrameTime"], [20.] * 400)
        moving = self.fixture("moving", changes={415: {"View/PosX": -4588}})
        code, out, err = self.cli("--pool", legacy, moving)
        self.assertEqual(code, 0)
        self.assertIn("Combined  n=800", out)
        self.assertIn("View unavailable", out)
        self.assertIn("warning: camera drift", err)
        self.assertEqual(self.cli("--fixed-view", legacy)[0], 1)

    def test_all_frames_are_checked_across_runs(self):
        # Both files stay within tolerance of their own starting pose. The
        # combined extremes still span more than the allowed 0.01 cm.
        one = self.fixture("one", changes={219: {"View/PosY": -16.994}})
        two = self.fixture("two", changes={320: {"View/PosY": -17.006}})
        self.assertEqual(self.cli("--fixed-view", one)[0], 0)
        self.assertEqual(self.cli("--fixed-view", two)[0], 0)
        code, out, err = self.cli("--fixed-view", "--pool", one, two)
        self.assertEqual(code, 1)
        self.assertIn("different camera views", err)
        self.assertNotIn("Combined", out)

    def test_timing_and_footer_integrity_are_still_required(self):
        for kwargs in (dict(frames=519), dict(footer=False)):
            file = self.fixture(**kwargs)
            self.assertEqual(self.cli(file)[0], 1)
            self.assertEqual(self.cli("--fixed-view", file)[0], 1)


if __name__ == "__main__":
    unittest.main()

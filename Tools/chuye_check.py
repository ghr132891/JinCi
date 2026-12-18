"""Audit first appearance separately from settled color and frame timing."""
from pathlib import Path
import argparse
import re

from cuise_check import metrics
from frame_report import read_rows, read_view, view_drift
from zhenxi_check import inspect, require, series, sky_clear

FRAMES = (3, 9, 18, 33, 54, 180, 246)
CAMERA = ("JC_ART_CAMERA eye=X=-29460.000 Y=-1360.000 Z=3770.000 "
          "target=X=-27234.000 Y=-1490.000 Z=3975.000 fov=83.0")


def check_queue(log, menu, new):
    require(log.count("JC_GARDEN_ZONE zone=walk") == 1, "missing or repeated garden")
    found = re.findall(r"JC_CHUYE [^\r\n]+", log)
    require(len(found) == int(new), "unexpected number of gate requests")
    require(log.count("JC_CUISE slots=") == int(menu or new), "wrong cypress requests")
    if new:
        require(re.fullmatch(rf"JC_CHUYE menu={int(menu)} fans=M_QuantingLeaf bark=M_BaiguBark "
                             r"grass=M_YejuLeaf queued=[0-3] submit_ms=\d+\.\d+", found[0]), "wrong finishes")
        require(log.index("JC_CUISE slots=") < log.index(found[0]) < log.index("JC_GARDEN_ZONE zone=walk"),
                "late material submission")


def read_log(base, name):
    log = (base / (name + ".log")).read_text(errors="replace")
    menu, new = name.startswith("Menu"), "New" in name
    args = re.findall(r"LogInit: Command Line: (.*)", log)
    require(len(args) == 1 and "LogExit: Exiting." in log and not re.search(
        r"JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material", log), name)
    cmd = args[0].split()
    require(("-JinCiOldChuye" in cmd) != new and "-JinCiOldCuise" not in cmd and
            ("-JinCiBench" in cmd) != menu and "-RenderOffscreen" in cmd and
            "-ResX=1920" in cmd and "-ResY=1080" in cmd, "wrong launch")
    require(menu or (CAMERA in log and "JC_BENCH point=springs input=0 save=0" in log), "wrong pose")
    require("JC_GATE_SKY active=1" in log and sky_clear(log) is not None, "sky missing or pending")
    require(menu or "JC_YUANXING_LOD far=1 reset=1 x=-29460 y=-1360 fov=83.0" in log, "different canopy LOD")
    require("JC_GARDEN_ZONE zone=walk batches=40 " in log and
            "JC_BAIYIN_TREES count=20 nonblocking=20" in log and "JC_LUOXING leaves=480" in log and
            "JC_QINGLU beds=41 blades=3010 batches=10 material=M_YejuLeaf" in log, "different garden")
    check_queue(log, menu, new)
    return log


def gate(path):
    import numpy as np
    from PIL import Image

    with Image.open(path) as img:
        require(img.size == (1920, 1080), "wrong gate resolution")
        pixels = np.asarray(img.convert("RGB"), dtype=np.int16)

    def region(x, y, w, h):
        return pixels[y:y+h, x:x+w].transpose(2, 0, 1)

    r, g, b = region(55, 13, 685, 218)
    green = int(((g > r + 4) & (g > b + 5)).sum())
    r, g, b = region(876, 340, 195, 198)
    gold = int(((r > b + 25) & (g > b + 18)).sum())
    r, _, b = region(418, 398, 74, 290)
    bark = round(float((r-b).mean()), 2)
    r, g, b = region(137, 784, 580, 233)
    herb = int(((g > r + 5) & (g > b + 12)).sum())
    return green, gold, bark, herb


def colors(rows, menu, new):
    require(tuple(rows) == FRAMES, "missing sampled frame")
    minimum = (7000, 1300, 22) if menu else (85000, 23000, 45, 20000)
    end = rows[246]
    require(all(len(values) == len(minimum) for values in rows.values()) and
            all(x > low for x, low in zip(end, minimum)), "unsettled view")
    if new:
        for frame, values in rows.items():
            # The third frame still has sparse leaf coverage while temporal AA converges.
            fraction = .30 if frame == 3 else .65
            require(all(x >= fraction * ref for x, ref in zip(values, end)),
                    f"missing early color at {frame}")


def compare(base):
    from PIL import Image, ImageChops, ImageStat

    print("frame, cypress green, ginkgo yellow, bark red minus blue, ground green (gate only)")
    for view in ("Gate", "Menu"):
        paths = {}
        for side in ("Old", "New"):
            name = view + side
            log = read_log(base, name)
            require(f"-UserDir=Saved/Chuye/{base.name}/{name} " in log and
                    "-benchmark -fps=30" in log, "unexpected user directory or timestep")
            shots = re.findall(r'\[\s*(\d+)\]LogCore: Display: Tracing Screenshot "Frame(\d+)" taken with size: 1920 x 1080', log)
            require(shots == [(str(t), str(t)) for t in FRAMES], "unexpected shots")
            rows = {}
            for frame in FRAMES:
                image = base / name / f"Saved/Screenshots/MacEditor/Frame{frame}.png"
                paths[side, frame] = image
                rows[frame] = (metrics if view == "Menu" else gate)(image)
                print(name, frame, *rows[frame])
            colors(rows, view == "Menu", side == "New")
        for frame in (180, 246):
            with Image.open(paths["Old", frame]) as old, Image.open(paths["New", frame]) as new:
                diff = ImageChops.difference(old.convert("RGB"), new.convert("RGB"))
                mae = sum(ImageStat.Stat(diff).mean) / 3
                print(view, frame, f"settled MAE={mae:.5f}")
                require(mae < 1, "inspect settled frame")


def timing(base):
    views = []
    for name in ("GateOld1", "GateNew1", "GateNew2", "GateOld2"):
        log = read_log(base, name)
        require("Tracing Screenshot" not in log and "-benchmark" not in log and "t.MaxFPS 0" in log,
                "throttled profile")
        path = base / (name + ".csv")
        inspect(path)
        header, rows, _ = read_rows(path)
        views.extend(read_view(header, rows))
        times = series(header, rows, "FrameTime")
        print(name, f"first20={sum(times[1:21]):.2f}ms peak21+={max(times[21:]):.2f}ms",
              f"sky+1={times[sky_clear(log)+1]:.2f}ms")
    require(not view_drift(views), "camera drift")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("images", type=Path)
    parser.add_argument("--bench", type=Path)
    args = parser.parse_args()
    compare(args.images)
    if args.bench:
        timing(args.bench)

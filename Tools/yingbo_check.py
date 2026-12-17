"""Compare the hall reflection across matched UE camera and tide sequences."""
from pathlib import Path
import math
import re
import statistics
import sys

from check_playtest import inspect_bank, inspect_outer_crowns, require
from yuyin_check import read_capture


def read_run(base, name, new, *, layered=False):
    log = (base / f"{name}.log").read_text(errors="replace")
    require("LogExit: Exiting." in log and not re.search(
        r"JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material", log),
        f"{name} UE error")
    cmds = re.findall(r"LogInit: Command Line: (.*)", log)
    require(len(cmds) == 1, "Unexpected UE launches")
    args = cmds[0].split()
    switch = "-JinCiOldCengbai" if layered else "-JinCiOldYingbo"
    require((switch in args) == (not new) and f"-UserDir={base/name}" in args,
            "Wrong material version or user directory")
    inspect_bank(log, huitan=True, split=True, xilan=True, chuiman=True, wangchi=True,
                 qingwu=True, shuihen=True, yingbo=layered or new)
    inspect_outer_crowns(name, log, True, east=True, cengbai=layered and new)
    require("JC_YURUN surfaces=3 material=M_YurunStone" in log, "Missing bridge material")
    return log, args


def inspect(base, name):
    new = name == "after"
    log, args = read_run(base, name, new)
    require({"-JinCiPortraits", "-JinCiYingboStudy", "-benchmark", "-fps=30"}.issubset(args)
            and "-JinCiMistProbe" not in args, "Incorrect capture mode")
    require(log.count("JC_QINGWU_END frames=270") == 1, "Incomplete sequence")
    cameras = re.findall(r"JC_ART_CAMERA eye=([^\r\n]+)", log)
    require(cameras == ["X=-3710.000 Y=0.000 Z=625.000 target=X=2500.000 Y=0.000 Z=235.000 fov=79.0",
                        "X=-3410.000 Y=-475.000 Z=770.000 target=X=1120.000 Y=840.000 Z=26.000 fov=70.0"],
            "Incorrect camera direction")
    rows = re.findall(r"\[\s*(\d+)\]LogTemp: Display: JC_QINGWU_VIEW frame=(\d+) shot=(\d) "
                      r"eye=X=([-\d.]+) Y=([-\d.]+) Z=([-\d.]+) tide=([-\d.]+) wet=([-\d.]+) surface=(\S+)", log)
    shots = re.findall(r'\[\s*(\d+)\]LogCore: Display: Tracing Screenshot "Pond(\d+)" taken with size: 1280 x 800', log)
    require(len(rows) == 270 and shots == [(row[0], f"{i:04d}") for i, row in enumerate(rows)],
            "Missing or mistimed screenshots")
    for i, (_, frame, shot, x, y, z, tide, wet, surface) in enumerate(rows):
        require(int(frame) == i and int(shot) == i//90 and
                surface == ("M_YingboPool" if new else "M_QingwuPool"), f"Invalid surface or shot at {i}")
        t = (i % 90)/89
        eye = ((-4593.923,84,673.609), (-3710+1170*t,0,625-80*t), (-3410,-475,770))[i//90]
        level = 125 - (955*t*t*(3-2*t) if i >= 180 else 0)
        require(math.dist(tuple(map(float, (x,y,z))), eye) < .01, f"Incorrect eye at {i}")
        require(max(abs(float(v)-level) for v in (tide,wet)) < .01, f"Waterline diverged at {i}")
    return [row[1:-1] for row in rows]


def images(base):
    import numpy as np
    from PIL import Image
    require(inspect(base, "before") == inspect(base, "after"), "Mismatched cameras or tides")

    def read(name, at):
        with Image.open(base / name / "Saved/Screenshots/MacEditor" / f"Pond{at:04d}.png") as im:
            require(im.size == (1280,800), "Incorrect frame size")
            frame = np.asarray(im.convert("L"), dtype=np.int16)
            require(frame.std() > 10, f"Blank frame {name} {at}")
            return frame

    entrance = [[], []]
    for index, shot in enumerate(("entrance", "glide", "drawdown")):
        changes = []
        previous = None
        for i in range(index*90, index*90+90):
            pair = [read(side, i) for side in ("before", "after")]
            if index == 0:
                for frames, frame in zip(entrance, pair):
                    frames.append(frame[358:417,335:800].copy())
                require(abs(pair[0][505:700,420:570]-pair[1][505:700,420:570]).mean() < 1, "Avatar shifted")
            diff = pair[1]-pair[0]
            require(abs(diff[:295]).mean() < .5 and (abs(diff) >= 10).mean() < .1, "Unexpected scene change")
            changes.append(abs(diff).mean())
            if previous is not None:
                require(abs(diff-previous).mean() < 1.5, f"Reflection jumped at {i}")
            previous = diff
        print(shot, "mean, peak, last 15", *(round(float(n),4) for n in
                                              (np.mean(changes), max(changes), np.mean(changes[-15:]))))
        require(np.mean(changes) > .05, f"No visible reflection change in {shot}")
        if index == 2:
            require(max(changes[-15:]) < .2, "New reflection persisted at low water")

    # The 90-frame average keeps the column edges while attenuating moving glints.
    scores = []
    for side, frames in zip(("before", "after"), entrance):
        water = np.stack(frames)
        average = water.mean(axis=0)
        edge = abs(average[:,4:]-average[:,:-4]).mean()
        adjacent = abs(np.diff(water, axis=0))
        motion = abs(water[:-15]-water[15:]).mean()
        p99 = np.percentile(adjacent,99)
        print(side, "brightness, edge, adjacent, p99, half-second",
              *(round(float(n),3) for n in (average.mean(), edge, adjacent.mean(), p99, motion)))
        require(.5 < motion < 20 and adjacent.mean() < 2 and p99 < 16, "Frozen water or flicker")
        scores.append((average.mean(), edge, adjacent.mean()))
    old, new = scores
    require(abs(old[0]-new[0]) < 4 and new[1] > old[1]*1.35 and new[2] < old[2]+.4,
            "Insufficient reflection contrast or unstable water")


def profile(base, *, layered=False):
    anchor = None
    print("sample median_ms p95_ms peak_ms GPU_median_ms")
    for name in ("Base01","New02","New03","Base04"):
        log, args = read_run(base, name, name.startswith("New"), layered=layered)
        require({"-JinCiBench","-JinCiCourt","-ResX=1920","-ResY=1080","-novsync"}.issubset(args)
                and "JC_BENCH point=court pitch=-10 yaw=0 input=0 save=0" in log
                and "-benchmark" not in args and "Tracing Screenshot" not in log, "Invalid timing run")
        cols, rows = read_capture(log, user_dir=base/name)
        frames, gpu = [], []
        for row in rows[60:]:
            point = tuple(float(row[cols.index("View/Pos"+axis)]) for axis in "XYZ")
            if anchor is None:
                anchor = point
            require(math.dist(point, anchor) < 1, "Unstable entrance view")
            frames.append(float(row[cols.index("FrameTime")]))
            gpu.append(float(row[cols.index("GPUTime")]))
        require(all(math.isfinite(v) and v>0 for v in frames+gpu), "Invalid frame times")
        print(name, *(round(x,2) for x in (statistics.median(frames), sorted(frames)[151],
                                           max(frames), statistics.median(gpu))))


if __name__ == "__main__":
    if (len(sys.argv) not in (2,3) or sys.argv[2:] not in ([],["timing"]) or
            not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}", sys.argv[1])):
        raise SystemExit("Usage: python3 Tools/yingbo_check.py LABEL [timing]")
    (profile if len(sys.argv)==3 else images)(Path("Saved/Yingbo")/sys.argv[1])

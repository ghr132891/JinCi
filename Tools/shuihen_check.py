"""Verify the two bridge renders and a separate 1080p frame-time series."""
from pathlib import Path
import math
import re
import statistics
import sys

from check_playtest import inspect_bank, require
from yuyin_check import read_capture

FRAMES = (88, 174, 232, 292, 315, 330, 352, 414, 470, 528)


def verify_levels(log):
    samples = re.findall(r"JC_SHUIHEN_LEVEL tick=(\d+) tide=(-?[\d.]+) bank=(-?[\d.]+) bridge=(-?[\d.]+)", log)
    require([int(row[0]) for row in samples] == list(range(106)), "Incomplete falling-water trace")
    for tick, *values in samples:
        t = int(tick) / 105
        expected = 125 - 955 * t * t * (3 - 2*t)
        require(all(abs(float(x) - expected) <= .002 for x in values), f"Waterline diverged at {tick}")


def read_run(base, name, new):
    log = (base / f"{name}.log").read_text(errors="replace")
    require("LogExit: Exiting." in log and not re.search(
        r"JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material", log),
        f"{name} UE error")
    cmds = re.findall(r"LogInit: Command Line: (.*)", log)
    require(len(cmds) == 1, "Unexpected UE launches")
    args = cmds[0].split()
    require(("-JinCiOldShuihen" in args) == (not new) and f"-UserDir={base/name}" in args,
            "Wrong material version or user directory")
    inspect_bank(log, huitan=True, split=True, xilan=True, chuiman=True, wangchi=True,
                 qingwu=True, shuihen=new)
    require("JC_YURUN surfaces=3 material=M_YurunStone" in log, "Missing bridge material")
    return log, args


def inspect(base, name):
    log, args = read_run(base, name, name == "after")
    require({"-JinCiPortraits", "-JinCiShuihenStudy", "-benchmark", "-fps=30"}.issubset(args),
            "Incorrect capture mode")
    verify_levels(log)
    layers = set(re.findall(r"JC_WANGCHI_RANGE visible=1 high=(\d) full=(\d) near=(\d)", log))
    require(layers == {("1","0","0"), ("0","1","0"), ("0","0","1")}, "Missing bank detail level")
    views = re.findall(r"JC_SHUIHEN_VIEW frame=(\d+) level=(-?[\d.]+)", log)
    shots = re.findall(r'\[\s*(\d+)\]LogCore: Display: Tracing Screenshot "Bank(\d+)" taken with size: 1400 x 850', log)
    require([int(v[0]) for v in views] == list(FRAMES) and
            shots == [(str(f+1), str(f)) for f in FRAMES] and
            log.count("JC_SHUIHEN_END frames=10") == 1, "Wrong capture sequence")
    for f, level in views:
        at = int(f)
        t = (at-300)/105 if 300 <= at <= 405 else (0 if at in (88,292) else 1)
        require(abs(float(level) - (125-955*t*t*(3-2*t))) <= .002, "Wrong waterline in capture")
    cameras = re.findall(r"JC_ART_CAMERA .+", log)
    require(len(cameras) == 4, "Missing fixed views")
    return views, cameras


def repeat_score(region):
    """Measure the old 31 px period and search for nearby replacement bands."""
    import numpy as np
    p = np.pad(region, ((0,0), (8,8)), mode="reflect")
    hp = region - np.mean([p[:, i:i+region.shape[1]] for i in range(17)], axis=0)
    def lag(d):
        return float(np.corrcoef(hp[:, :-d].ravel(), hp[:, d:].ravel())[0, 1])
    return lag(31), max(lag(d) for d in range(17,125)), float(region.mean()), float(region.std())


def images(base):
    import numpy as np
    from PIL import Image
    require(inspect(base, "before") == inspect(base, "after"), "Mismatched cameras or tides")
    def read(name, at):
        with Image.open(base / name / "Saved/Screenshots/MacEditor" / f"Bank{at}.png") as im:
            require(im.size == (1400,850), "Unexpected image dimensions")
            return np.asarray(im.convert("RGB"), dtype=float).mean(axis=2)
    for at in FRAMES:
        old, new = read("before", at), read("after", at)
        delta = np.abs(old-new)
        require(np.isfinite(delta).all() and old.std() > 10 and new.std() > 10, "Invalid image")
        print(at, "mean absolute difference", round(float(delta.mean()), 3))
        if at == 174:
            require(delta[510:705,410:850].mean() < 2, "Bridge/player foreground shifted")
            for x0, x1 in ((100,371), (930,1290)):
                a, b = (repeat_score(g[358:467, x0:x1]) for g in (old,new))
                print(x0, "lag31, max17-124, mean, std", *(tuple(round(v,3) for v in s) for s in (a,b)))
                require(a[0] > .22 and abs(b[0]) < .15 and b[1] < .21,
                        "Repetition still visible or incorrect view")
                require(abs(a[2]-b[2]) < 12 and .65 < b[3]/a[3] < 1.35, "Wall brightness or contrast drift")
        if at in (232,330,470,528):
            require(delta.mean() > 2, "Missing wall response")


def profile(base):
    anchor = None
    print("sample median_ms p95_ms peak_ms GPU_median_ms")
    for name in ("Base01","New02","New03","Base04"):
        log, args = read_run(base, name, name.startswith("New"))
        require({"-JinCiBench","-JinCiZhijinBench","-ResX=1920","-ResY=1080","-novsync"}.issubset(args)
                and "JC_BENCH point=fork open=1 input=0 save=0" in log
                and "-benchmark" not in args and "Tracing Screenshot" not in log, "Invalid timing run")
        cols, rows = read_capture(log, user_dir=base/name)
        frames, gpu = [], []
        for row in rows[60:]:
            point = tuple(float(row[cols.index("View/Pos"+axis)]) for axis in "XYZ")
            if anchor is None:
                anchor = point
            require(math.dist(point, anchor) < 1, "Unstable bridge view")
            frames.append(float(row[cols.index("FrameTime")]))
            gpu.append(float(row[cols.index("GPUTime")]))
        require(all(math.isfinite(v) and v>0 for v in frames+gpu), "Invalid frame times")
        print(name, *(round(x,2) for x in (statistics.median(frames), sorted(frames)[151],
                                           max(frames), statistics.median(gpu))))


if __name__ == "__main__":
    if (len(sys.argv) not in (2,3) or sys.argv[2:] not in ([],["timing"]) or
            not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}", sys.argv[1])):
        raise SystemExit("Usage: python3 Tools/shuihen_check.py LABEL [timing]")
    (profile if len(sys.argv)==3 else images)(Path("Saved/Shuihen")/sys.argv[1])

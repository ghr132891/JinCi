"""Keep launch spikes visible on both sides of the fixed-view warm-up boundary."""
import math
from pathlib import Path
import re
import sys

from frame_report import FRAMES, WARMUP, read_rows, read_view, view_drift

VIEWS = {"Menu": "JC_CUISE slots=", "Gate": "JC_ART_CAMERA eye=X=-29460.000 Y=-1360.000",
         "Tree": "JC_ART_CAMERA eye=X=-27960.000 Y=-745.000"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sky_clear(log):
    changes = re.findall(r"JC_CHUGUANG frame=(\d+) sky=([01]) shaders=[01] textures=[01] meshes=[01]", log)
    frames = [int(f) for f, _ in changes]
    require(frames and frames[0] == 1 and frames == sorted(set(frames)) and frames[-1] < 320,
            "missing or unordered sky probe")
    # This is a sampled queue flag. It cannot identify an individual GPU pass.
    return next((int(f) for f, pending in changes if pending == "0"), None)


def series(header, rows, key):
    require(header.count(key) == 1, "missing or duplicate " + key)
    index = header.index(key)
    try:
        values = [float(row[index]) for row in rows]
    except (IndexError, ValueError):
        raise ValueError("incomplete " + key) from None
    require(all(math.isfinite(x) and x >= 0 for x in values), "invalid " + key)
    return values


def summarize(times, rdg, clear, visibility=None):
    require(len(times) == len(rdg) == FRAMES and min(times) > 0, "invalid frame samples")
    # Zero-based game frames. Keep the engine startup sample separate.
    def peak(start, end):
        i = max(range(start, end), key=times.__getitem__)
        return f"{i}/{times[i]:.2f}"

    slow = [i for i in range(21, FRAMES) if times[i] > 50]
    def costs(i):
        wait = f"{visibility[i]:.2f}" if visibility is not None else "n/a"
        return f"{i}/{times[i]:.2f}/{rdg[i]:.2f}/{wait}"

    events = ",".join(costs(i) for i in slow)
    return (f"init={times[0]:.0f} sky={clear if clear is not None else 'pending@319'} "
            f"early={peak(1, 21)} warm={peak(21, WARMUP)} measured={peak(WARMUP, FRAMES)} "
            f"slow={events or '-'}")


def inspect(path, view=None, cached_expected=False):
    log = path.with_suffix(".log").read_text(encoding="utf-8", errors="replace")
    header, rows, metadata = read_rows(path)
    require("LogExit: Exiting." in log and not re.search(
        r"JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material", log), "failed run")
    args = re.findall(r"LogInit: Command Line: (.+)", log)
    command = metadata.get("[commandline]", "").strip('" ')
    require(len(args) == 1 and command.endswith(args[0].strip('" ')) and "-JinCiChuguangProbe" in args[0],
            "CSV and launch arguments differ")
    gather = re.findall(r"AssetRegistryGather time ([0-9.]+)s", log)
    require(len(gather) == 1, "missing or ambiguous registry timing")
    cached = "Asset registry cache read as " in log
    pose = []
    if view:
        require(VIEWS[view] in log and f"-UserDir={path.with_suffix('')}" in command and
                "-RenderOffscreen" not in command and "-benchmark" not in command and
                "-ResX=1920 -ResY=1080" in command and "t.MaxFPS 0" in command, "wrong study setup")
        require(cached == cached_expected, "unexpected registry state")
        require(("-JinCiBench" in command) == (view != "Menu"), "wrong menu or fixed view")
        if view != "Menu":
            require("JC_BENCH point=springs input=0 save=0" in log, "interactive bench")
            pose = read_view(header, rows)
    wait = "Exclusive/RenderThread/EventWait/Visibility"
    visibility = series(header, rows, wait) if wait in header else None
    result = summarize(series(header, rows, "FrameTime"),
                       series(header, rows, "Exclusive/RenderThread/RDG_Execute"), sky_clear(log), visibility)
    print(path.stem, f"cached={int(cached)} gather={gather[0]}s", result)
    return pose


def main(paths):
    print("Zero-based frames, ms. Peaks = frame/time. Slow after frame 20 = frame/time/RDG/visibility wait (>50 ms).")
    for path in paths:
        if path.is_dir():
            for view in VIEWS:
                first = inspect(path / (view + "First.csv"), view)
                second = inspect(path / (view + "Cached.csv"), view, True)
                require(not view_drift(first + second), "camera drift " + view)
        else:
            inspect(path)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Usage: python3 -B Tools/zhenxi_check.py STUDY_DIR | PROFILE.csv ...")
    try:
        main(map(Path, sys.argv[1:]))
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))

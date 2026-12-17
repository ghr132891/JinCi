"""Mac standalone. Validate the two locations before comparing the first frames."""
import math
from pathlib import Path
import re
import statistics
import sys

import check_playtest as qa
import cuise_check as gate
import yuyin_check as capture
from chujian_check import verify_profile
from fenjin_check import require


def distribution(times):
    require(len(times) == 320 and all(math.isfinite(t) and t > 0 for t in times), "Invalid frame sample")
    late = times[21:]
    peak = max(range(21, len(times)), key=times.__getitem__)
    return (times[0], times[1], max(times[2:21]), sum(times[1:21]), statistics.median(late),
            sorted(late)[math.ceil(.95 * len(late)) - 1], peak, times[peak], sum(t > 50 for t in late))


def sky(log, old):
    ready = re.findall(r'JC_CHUGUANG meshes=(\d+) remaining=(\d+) ms=(\d+\.\d+)', log)
    require(len(ready) == int(not old), "Wrong number of startup updates")
    if ready:
        total, left, _ = ready[0]
        require(int(total) >= int(left) and log.index("JC_LIGHT region=approach") <
                log.index("JC_CHUGUANG meshes="), "Late daylight or invalid mesh counts")
    samples = re.findall(r'JC_CHUGUANG frame=(\d+) sky=([01]) shaders=[01] textures=[01] meshes=[01]', log)
    frames = [int(frame) for frame, _ in samples]
    require(frames and frames[0] == 1 and frames == sorted(set(frames)) and frames[-1] < 320,
            "Missing or unordered sky observations")
    require(samples[-1][1] == "0", "Sky capture queue still pending")
    # Engine-wide queue state. This is not a count of GPU captures.
    return next(int(frame) for frame, pending in samples if pending == "0")


def inspect(base, name, mode):
    log = (base / (name + ".log")).read_text(errors="replace")
    verify_profile(log, "Sync", port=8614)
    args = re.findall(r"LogInit: Command Line: (.*)", log)[0].split()
    old = name.endswith(("01", "04"))
    stage = name.startswith("Stage")
    require(("-JinCiOldChuguang" in args) == old and "-JinCiChuguangProbe" in args and
            f"-UserDir={base / name}" in args and "-ResX=1920" in args and "-ResY=1080" in args and
            ("-JinCiYanjieBench" in args) == stage and ("JC_BENCH point=springs input=0 save=0" in log) == stage,
            "Wrong camera or launch mode")
    require("LogExit: Exiting." in log and not re.search(
        r"JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|missing usage flag", log),
        "Incomplete or failed run")
    require("JC_APPROACH ready=1 visit=0" in log and "JC_BAIYIN_TREES count=20 nonblocking=20" in log and
            "JC_YANJIE pockets=12" in log and "JC_GARDEN_ZONE zone=walk batches=40" in log and
            "JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=14600 ao=68" in log, "Unexpected exterior")
    if not stage:
        gate.verify_queue(log, False)
    capture.check_water(log)
    qa.inspect_apron(name, log, wenjin=True)
    qa.inspect_garden(name, log, ("walk",), jiebai=True, jianshi=True, taihen=True, yanjie=True)
    qa.inspect_lamps(name, log)
    qa.inspect_roofs(name, log)
    clear = sky(log, old)
    if mode == "timing":
        require("-novsync" in args and "-csvCaptureFrames=320" in args and
                'r.AsyncPipelineCompile = "2"' in log and "t.MaxFPS 0" in log and
                not {"-benchmark", "-RenderOffscreen"}.intersection(args) and "Tracing Screenshot" not in log,
                "Invalid real-time profile")
        columns, rows = capture.read_capture(log, user_dir=base / name, expected_frames=320)
        index = columns.index("FrameTime")
        stats = distribution([float(row[index]) for row in rows])
        peak = rows[stats[6]]
        costs = [float(peak[columns.index("Exclusive/RenderThread/" + field)])
                 for field in ("RDG_Execute", "EventWait/Visibility")]
        print(name, clear, *[round(x, 2) for x in (*stats, *costs)])
        return
    shots = re.findall(r'\[\s*(\d+)\]LogCore: Display: Tracing Screenshot "Frame(\d+)" taken with size: 1920 x 1080', log)
    require(shots == [(str(t), str(t)) for t in gate.FRAMES] and "-fps=30" in args and "-benchmark" in args and
            'r.TextureStreaming = "1"' in log, "Wrong screenshot frames")
    folder = base / name / "Saved/Screenshots/MacEditor"
    photos = {t: folder / f"Frame{t}.png" for t in gate.FRAMES}
    if not stage:
        gate.verify_colors({t: gate.metrics(path) for t, path in photos.items()}, False)
    print(name, "sky queue first clear", clear)
    return photos


if __name__ == "__main__":
    mode, label = sys.argv[1:]
    require(mode in ("timing", "gate", "images") and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}", label), "Bad run")
    base = Path("Saved/Chuguang") / label
    places = ("Gate",) if mode == "gate" else ("Gate", "Stage")
    if mode == "gate":
        mode = "timing"
    if mode == "timing":
        print("sample sky_clear launch first max2_20 sum1_20 median21_319 p95 peak_frame peak over50 peak_RDG peak_visibility")
    for place in places:
        runs = [inspect(base, place + suffix, mode)
                for suffix in (("01", "02", "03", "04") if mode == "timing" else ("01", "02"))]
        if mode == "images":
            gate.compare_final(runs[0][126], runs[1][126])

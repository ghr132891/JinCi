"""Check isolated Mac gate captures, separating frame timing and visual evidence."""
from pathlib import Path
import re
import sys

import check_playtest as qa
from chujian_check import report, verify_profile
from fenjin_check import require
import yuyin_check as probe

FRAMES = (3, 9, 18, 33, 61, 126)
SAMPLES = ("Sync01", "Sync02", "Sync03", "Sync04")


def verify_queue(log, original):
    args = re.findall(r"LogInit: Command Line: (.*)", log)
    require(len(args) == 1 and ("-JinCiOldCuise" in args[0].split()) == original, "Wrong launch mode")
    markers = re.findall(r"JC_CUISE [^\r\n]+", log)
    if original:
        require(not markers, "Baseline queued material jobs")
        return
    require(len(markers) == 1 and re.fullmatch(
        r"JC_CUISE slots=2 canopy=M_LintingGrove queued=[0-3] submit_ms=\d+\.\d+", markers[0]),
        "Unexpected vegetation slots or repeated request")
    require(log.index(markers[0]) < log.index("JC_GARDEN_ZONE zone=walk"), "Late queue")


def metrics(path):
    import numpy as np
    from PIL import Image

    with Image.open(path) as image:
        require(image.size == (1920, 1080) and image.mode in ("RGB", "RGBA"), "Wrong gate view")
        # Signed values avoid overflow at bright edges.
        pixels = np.asarray(image, dtype=np.int16)[:, :, :3]
    r, g, b = pixels[565:648, 1270:1440].transpose(2, 0, 1)
    green = int(((g > r + 5) & (g > b + 7)).sum())
    r, g, b = pixels[566:620, 1106:1148].transpose(2, 0, 1)
    gold = int(((r > b + 25) & (g > b + 20)).sum())
    r, _, b = pixels[657:694, 1338:1368].mean(axis=(0, 1))
    return green, gold, round(float(r - b), 2)


def verify_colors(rows, original):
    require(tuple(rows) == FRAMES, "Missing gate frame")
    green, gold, bark = rows[126]
    require(green > 7000 and gold > 1500 and bark > 22, "Unsettled or mismatched final view")
    if not original:
        for t, (g, y, warmth) in rows.items():
            require(g >= .5 * green and y >= .55 * gold and warmth >= .45 * bark,
                    f"Grey crown or bark at frame {t}")


def images(base, name, log, original):
    verify_profile(log, "Sync")
    directory = base / ("User_" + name)
    require(f"-UserDir=Saved/Cuise/{base.name}/{directory.name} " in log and
            "LogExit: Exiting." in log and 'r.TextureStreaming = "1"' in log and
            "JC_APPROACH ready=1 visit=0" in log and
            "JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=14600 ao=68" in log and
            "JC_BAIYIN_TREES count=20 nonblocking=20" in log, "Wrong environment")
    probe.check_water(log)
    probe.verify_surfaces(log)
    qa.inspect_garden(name, log, ("walk",), jiebai=True)
    qa.inspect_grass(name, log, puying=True, yeju=True, rongtai=True, pusui=True)
    shots = re.findall(r'\[\s*(\d+)\]LogCore: Display: Tracing Screenshot "Frame(\d+)" taken with size: 1920 x 1080', log)
    require(shots == [(str(t), str(t)) for t in FRAMES], "Capture times did not match")
    folder = directory / "Saved/Screenshots/MacEditor"
    rows = {t: metrics(folder / f"Frame{t}.png") for t in FRAMES}
    print(name, rows)
    verify_colors(rows, original)
    return folder / "Frame126.png"


def render_costs(base, name, log):
    # Keep the two different stalls visible, even when their frame indices move.
    user = Path("Saved/Cuise") / base.name / ("User_" + name)
    columns, frames = probe.read_capture(log, user_dir=user)
    costs = ("FrameTime", "RenderThreadTime", "GPUTime", "Exclusive/RenderThread/EventWait/Visibility",
             "Exclusive/RenderThread/RDG_Execute", "Exclusive/RenderThread/EventWait")
    indices = [columns.index(field) if field in columns else None for field in costs]
    for start, end in ((2, 21), (21, len(frames))):
        i = max(range(start, end), key=lambda t: float(frames[t][indices[0]]))
        print(name, i, *[round(float(frames[i][j]), 2) if j is not None else "-" for j in indices])


def compare_final(first, second):
    import numpy as np
    from PIL import Image

    with Image.open(first) as a, Image.open(second) as b:
        delta = np.abs(np.asarray(a, dtype=np.int16)[:, :, :3] - np.asarray(b, dtype=np.int16)[:, :, :3])
    mean = float(delta.mean())
    print(f"Frame 126 RGB MAE {mean:.4f}")
    require(mean < 1.0, "Settled views differ")


if __name__ == "__main__":
    mode, label = sys.argv[1:]
    require(mode in ("images", "timing") and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}", label),
            "Expected images or timing and a study label")
    base = Path(__file__).resolve().parents[1] / "Saved/Cuise" / label
    print("frame (green, gold, bark R-B)" if mode == "images" else
          "initial frame1 peak1-20 sum1-20 sum0-20 peak21-219 median21-219 total (ms)")
    settled = []
    for name in SAMPLES:
        log = (base / (name + ".log")).read_text(errors="replace")
        require(not re.search(r"JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material", log),
                f"Engine error in {name}")
        original = name in ("Sync01", "Sync04")
        verify_queue(log, original)
        if mode == "images":
            settled.append(images(base, name, log, original))
        else:
            require("Tracing Screenshot" not in log, "Screenshot during timing")
            print(name, *[round(x, 2) for x in report(base, name)])
            print("peak frame index, frame, render, GPU, visibility wait, RDG execution, event wait (ms)")
            render_costs(base, name, log)

    if mode == "images":
        compare_final(settled[0], settled[1])
        compare_final(settled[3], settled[2])

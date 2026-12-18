"""Verify the reviewed sky and matched Mac standalone captures. Pillow only for --images."""
import argparse
import math
from pathlib import Path
import re
import struct
import zlib

from frame_report import read_rows, read_view, view_drift
from zhenxi_check import inspect, require, series, sky_clear

ROOT = Path(__file__).resolve().parents[1]
SKY = ROOT / "Art/Lighting/GateSky.jcsky"
DETAIL = ROOT / "Content/Maps/L_JinCi_Detail.umap"
HEADER = struct.Struct("<Iif27f")
POSE = {"Gate": "JC_ART_CAMERA eye=X=-29460.000 Y=-1360.000 Z=3770.000",
        "Water": "JC_ART_CAMERA eye=X=-28013.000 Y=-412.000 Z=3647.000",
        "Menu": "JC_CUISE slots="}


def reviewed():
    source = (ROOT / "Source/JinCi/GateSky.cpp").read_text()
    def crc(field):
        return int(re.search(r"\b" + field + r"=0x([0-9a-f]{8})\b", source)[1], 16)
    return crc("DetailCRC"), crc("SkyCRC")


def validate(data):
    require(len(data) == HEADER.size + 48 * sum(4**i for i in range(8)), "wrong capture size")
    magic, size, average, *sh = HEADER.unpack_from(data)
    require((magic, size) == (0x4A430501, 128), "wrong sky version or resolution")
    require(all(math.isfinite(x) for x in [average, *sh]) and min(average, *sh[::9]) > 0, "bad irradiance")
    pos = HEADER.size
    while size:
        span = 8 * size * size
        faces = set()
        for _ in range(6):
            face = bytes(data[pos:pos+span])
            faces.add(face)
            total = 0
            for r, g, b, a in struct.iter_unpack("<4e", face):
                require(math.isfinite(r+g+b+a) and min(r, g, b) >= 0, "invalid radiance")
                total += r+g+b
            require(total > 0, "black cube face")
            pos += span
        require(len(faces) == 6, "duplicate cube face")
        size //= 2
    return zlib.crc32(data)


def log_for(base, name, view):
    log = (base / (name + ".log")).read_text(errors="replace")
    require("LogExit: Exiting." in log and not re.search(
        r"JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material", log), name)
    require(POSE[view] in log and (view == "Menu") == ("-JinCiBench" not in log), "wrong view " + name)
    new = "New" in name
    require(("-JinCiOldGateSky" in log) != new, "wrong path " + name)
    hits = re.findall(r"JC_GATE_SKY active=([^\r\n]+)", log)
    require(hits == ([f"1 size=128 mips=8 crc={reviewed()[1]:08x}"] if new else []), "sky " + name)
    require(sky_clear(log) is not None, "sky queue still pending " + name)
    return log


def pending(log, frame):
    changes = re.findall(r"JC_CHUGUANG frame=(\d+) sky=([01]) shaders=([01]) textures=([01]) meshes=([01])", log)
    state = [row[1:] for row in changes if int(row[0]) <= frame]
    require(state, "missing startup probe")
    return "1" in state[-1]


def images(base):
    from PIL import Image, ImageChops, ImageStat
    for view in POSE:
        names = [view + side for side in ("Old", "New")]
        logs = [log_for(base, name, view) for name in names]
        require(len(set(re.search(r"JC_ART_CAMERA .*", log)[0] if view != "Menu" else view
                        for log in logs)) == 1, "mismatched camera")
        for frame in (9, 54, 180, 246):
            pair = []
            for name, log in zip(names, logs):
                require(f'Tracing Screenshot "Frame{frame}" taken with size: 1920 x 1080' in log, name)
                with Image.open(base / name / f"Saved/Screenshots/MacEditor/Frame{frame}.png") as img:
                    require(img.size == (1920, 1080), name)
                    rgb = img.convert("RGB")
                    require(max(ImageStat.Stat(rgb).stddev) > 15, "empty frame")
                    pair.append(rgb)
            diff = ImageChops.difference(*pair)
            mean = sum(ImageStat.Stat(diff).mean) / 3
            pct = sum(diff.convert("L").histogram()[13:]) * 100 / (1920 * 1080)
            loading = any(pending(log, frame) for log in logs)
            print(view, frame, "loading" if loading else "ready",
                  f"RGB_MAE={mean:.4f} luma_abs_diff_gt12={pct:.4f}%")
            require(not loading or frame < 180, "late asset readiness")
            # An unfinished shader can still be drawing a fallback material.
            # Flag these for review separately from the settled light comparison.
            if mean >= 1 or pct >= 1:
                require(loading, "inspect lighting difference")
                print("REVIEW", view, frame, "loading difference exceeds settled tolerance")


def bench(base):
    views = []
    for name in ("GateOld1", "GateNew1", "GateNew2", "GateOld2"):
        log = log_for(base, name, "Gate")
        path = base / (name + ".csv")
        inspect(path)
        header, rows, _ = read_rows(path)
        views.extend(read_view(header, rows))
        times = series(header, rows, "FrameTime")
        i = sky_clear(log) + 1
        rdg = series(header, rows, "Exclusive/RenderThread/RDG_Execute")
        window = times[max(1, i-3):i+5]
        print(name, f"next={i}/{times[i]:.2f}ms RDG={rdg[i]:.2f}ms",
              f"window={max(window):.2f}ms peak21+={max(times[21:]):.2f}ms",
              f"slow21+={sum(t > 50 for t in times[21:])}")
    require(not view_drift(views), "camera moved")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for opt in ("candidate", "images", "bench"):
        parser.add_argument("--" + opt, type=Path)
    args = parser.parse_args()
    current = zlib.crc32(DETAIL.read_bytes()), validate((args.candidate or SKY).read_bytes())
    print("DetailCRC=0x%08x SkyCRC=0x%08x" % current)
    if not args.candidate:
        require(current == reviewed(), "map or sky changed, review and bake again")
    else:
        require(not (args.images or args.bench), "review a candidate separately")
    if args.images:
        images(args.images)
    if args.bench:
        bench(args.bench)

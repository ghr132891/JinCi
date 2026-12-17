"""Compare the two isolated UE gate sweeps. Run with Pillow and NumPy."""
from pathlib import Path
import re
import sys

import check_playtest as qa
from fenjin_check import require
import yuyin_check as probe

FRAMES = (0, 41, 76, 116, 163, 213, 263)
YAWS = ("0.00", "34.00", "1.64", "-34.00", "-34.00", "-34.00", "-34.00")


def gate_version(base, new, text):
    """Return the two cumulative feature flags for this A/B pair."""
    joints = base.parent.name == "Taihen"
    gate = joints or new
    active = joints and new
    flag = "-JinCiOld" + base.parent.name
    require((flag in text) == (not new), "Wrong version switch")
    qa.inspect_garden(base.name, text, ("walk",), jiebai=True, jianshi=gate, taihen=active)
    return gate, active


def bed_hashes(text):
    rows = re.findall(r"JC_BED_CHECK walk (\d+) verts=(\d+) indices=(\d+) hash=(\w+) .*collision=0", text)
    batches = {int(slot): (v, i, h) for slot, v, i, h in rows}
    require(len(rows) == 40 and set(batches) == set(range(40)), "Missing or blocking walk bed")
    return batches


def inspect(base, name):
    new = name == "after"
    text = (base / (name + ".log")).read_text(errors="replace")
    require("LogExit: Exiting." in text and not re.search(
        r"JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material", text),
        f"{name} UE failed")
    commands = re.findall(r"LogInit: Command Line: (.*)", text)
    require(len(commands) == 1, "Expected one launch")
    args = commands[0].split()
    require({"-game", "-JinCiTest", "-JinCiWrite", "-JinCiGateStudy", "-JinCiVerifyBeds",
             f"-UserDir={base / name}", "-benchmark", "-fps=60"}.issubset(args), "Incorrect test branch")
    saves = re.findall(r"-JinCiArchive=([a-fA-F0-9-]{36})\b", commands[0])
    require(len(saves) == 1 and "JC_LOAD 1 floor=0" in text, "Missing isolated journey")
    require("JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=14600 ao=68" in text
            and "JC_BAIYIN_TREES count=20 nonblocking=20" in text, "Gate environment changed")
    # The menu and new journey each load a water set. Architecture is shared.
    parts = text.split("JC_POOL_LOAD ")
    require(len(parts) == 3, "Expected menu and journey pools")
    require(all(chunk.count("JC_APPROACH ready=1 visit=0") == 1 for chunk in parts[1:]),
            "Approach failed to initialize")
    shared = parts[0] + parts[1].partition("JC_APPROACH ")[2]
    for segment in parts[1:]:
        scene = shared + "\nJC_POOL_LOAD " + segment.partition("JC_APPROACH ")[0]
        probe.check_water(scene)
        probe.verify_surfaces(scene)
    gate, joints = gate_version(base, new, text)
    qa.inspect_grass(name, text, puying=True, yeju=True, rongtai=True, pusui=True)
    moving = 647554 if gate else 617954
    moss = 34420 if joints else 27828
    require(f"JC_QINGLU_CHECK moving={moving} moss={moss} invalid=0" in text, "Ground mesh failed")
    roots = re.findall(r"JC_TAIHEN_SIDE sign=(-?1) roots=(\d+)", text)
    require(sorted(roots) == ([("-1", "88"), ("1", "88")] if joints else []), "Missing root contacts")
    beds = re.findall(r"JC_JIANSHI_SIDE sign=(-?1) vertices=(\d+) inner=([\d.]+) top=([\d.]+)", text)
    require(sorted(b[0] for b in beds) == (["-1", "1"] if gate else []), "Missing gate bed")
    for side, vertices, inner, top in beds:
        require(int(vertices) == (35812 if joints else 31046) and float(inner) > 482 and 50 < float(top) < 110,
                f"{side} bed dimensions or clearance changed")
    sweep = re.findall(r"JC_JIANSHI frame=(\d+) yaw=(-?[\d.]+)", text)
    shots = re.findall(r'\[\s*(\d+)\]LogCore: Display: Tracing Screenshot "Gate(\d+)" taken with size: 1400 x 850', text)
    require(sweep == [(str(k), yaw) for k, yaw in zip(FRAMES, YAWS)] and
            shots == [(str(k+155), str(k)) for k in FRAMES] and
            text.count("JC_JIANSHI_END frames=7") == 1, "Incomplete gate turn")
    cameras = re.findall(r"JC_ART_CAMERA .+", text)
    require(len(cameras) == 3, "Missing close view")
    return saves[0], cameras, bed_hashes(text)


def compare(base):
    import numpy as np
    from PIL import Image

    def read(side, frame):
        with Image.open(base / side / "Saved/Screenshots/MacEditor" / f"Gate{frame}.png") as image:
            require(image.size == (1400, 850), "Unexpected gate capture size")
            return np.asarray(image.convert("RGB"), dtype=np.int16)

    for frame in FRAMES:
        delta = np.abs(read("after", frame) - read("before", frame)).max(axis=2) > 12
        if frame in (0, 76):
            require(delta[430:, :480].sum() > 3000 and delta[430:, 920:].sum() > 3000,
                    "Both lamp beds must be visible")
            require(delta[480:, 480:920].mean() < .002, "Player or path changed")
        if frame <= 116:
            require(delta[:390].mean() < .002, "Upper gate or HUD changed")
        require(delta.sum() > (60000 if frame >= 163 else 1000), f"Missing detail in frame {frame}")
        print(f"Gate{frame}  changed pixels {delta.sum()}")


def timing(base):
    from chujian_check import report
    from cuise_check import verify_queue

    print("sample version first_ms peak_1_20_ms median_21_219_ms peak_21_219_ms")
    for name in ("Sync01", "Sync02", "Sync03", "Sync04"):
        log = (base / (name + ".log")).read_text(errors="replace")
        new = name in ("Sync02", "Sync03")
        require("Tracing Screenshot" not in log, "Screenshot during profile")
        for cvar, value in (("NumBufferedOcclusionQueries", 1), ("Occlusion.ResetHoldsBufferedFrames", 0),
                            ("HZBOcclusion", 0)):
            require(f'r.{cvar} = "{value}"' in log, "Unexpected occlusion settings")
        verify_queue(log, False)
        gate_version(base, new, log)
        first, _, early, _, _, peak, median, _ = report(base, name)
        print(name, "after" if new else "before", *(round(v, 2) for v in (first, early, median, peak)))


def main(label, profile=False, series="Jianshi"):
    require(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}", label), "Invalid capture label")
    base = Path("Saved") / series / label
    if profile:
        return timing(base)
    old, before, first = inspect(base, "before")
    new, after, last = inspect(base, "after")
    # Gate beds are slots 0 and 3. Only their ground and grove layers may change.
    require({slot for slot in first if first[slot] != last[slot]} == {0, 1, 12, 13},
            "Unexpected geometry change outside the gate or missing gate layer")
    require(old != new and before == after, "Shared archive or unmatched cameras")
    compare(base)


if __name__ == "__main__":
    args = sys.argv[1:]
    series = "Jianshi"
    if args[:1] == ["--taihen"]:
        series = "Taihen"
        args = args[1:]
    if not args or args[1:] not in ([], ["timing"]):
        raise SystemExit("Usage: python3 Tools/jianshi_check.py [--taihen] LABEL [timing]")
    main(args[0], len(args) == 2, series)

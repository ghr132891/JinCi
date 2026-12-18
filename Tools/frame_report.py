#!/usr/bin/env python3
"""Report 520-frame UE captures, excluding 120 warm-up frames. P95 uses nearest rank."""
import argparse
import csv
import math
from pathlib import Path
from statistics import fmean
import sys

FRAMES = 520
WARMUP = 120
TIMES = ("FrameTime", "GPUTime", "GameThreadTime", "RenderThreadTime")
INSTANCES = "GPUSceneInstanceCount"
VIEW = tuple(f"View/{group}{axis}" for group in ("Pos", "Forward", "Up") for axis in "XYZ")
# UE writes these vectors as decimal floats. Allow one printed step for directions,
# and a tenth of a millimetre for the world-space origin (centimetres).
POSITION_TOLERANCE = 0.01
DIRECTION_TOLERANCE = 0.0001


def read_view(header, rows):
    for field in VIEW:
        if header.count(field) != 1:
            raise ValueError(f"missing or ambiguous {field}")
    columns = [header.index(field) for field in VIEW]
    view = []
    for number, row in enumerate(rows[WARMUP:], WARMUP + 1):
        values = []
        for field, index in zip(VIEW, columns):
            try:
                value = float(row[index])
            except (IndexError, ValueError):
                raise ValueError(f"invalid {field} in frame {number}") from None
            if not math.isfinite(value):
                raise ValueError(f"invalid {field} in frame {number}")
            values.append(value)
        forward, up = values[3:6], values[6:9]
        if (abs(math.hypot(*forward) - 1) > 0.001 or abs(math.hypot(*up) - 1) > 0.001
                or abs(sum(a * b for a, b in zip(forward, up))) > 0.001):
            raise ValueError(f"invalid Forward/Up camera basis in frame {number}")
        view.append(values)
    return view


def view_drift(view):
    # Compare the entire span, not only the first and last frames. The same
    # calculation across captures also catches two different locked cameras.
    changes = []
    for name, values in zip(VIEW, zip(*view)):
        limit = POSITION_TOLERANCE if name.startswith("View/Pos") else DIRECTION_TOLERANCE
        span = max(values) - min(values)
        if span > limit + 1e-9:
            changes.append(f"{name}={span:.6g}")
    return ", ".join(changes)


def view_label(view):
    # Report the first measured pose. An average might never have been on screen.
    def vec(start):
        return "(" + ",".join(f"{v:.6f}" for v in view[0][start:start + 3]) + ")"
    return f"View@{WARMUP + 1} Pos={vec(0)} Forward={vec(3)} Up={vec(6)}"


def read_rows(path):
    """Return the final counter names, all original frames and the UE footer."""
    # The engine initialization event in frame 1 can exceed csv's 128 KiB limit.
    csv.field_size_limit(32 * 1024 * 1024)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        header = next(reader, [])
        rows = list(reader)
    if not header:
        raise ValueError("empty capture")
    # UE appends new counters during recording and writes the final header again.
    # Initial frames may have fewer trailing columns, never fewer measured fields.
    metadata = {}
    if header[0] == "EVENTS":
        if len(rows) < 2 or rows[-1][:2] != ["[HasHeaderRowAtEnd]", "1"]:
            raise ValueError("missing UE capture footer")
        footer = rows.pop()
        metadata = dict(zip(footer[::2], footer[1::2]))
        if metadata.get("[csvmaxfilebytesreached]", "0") != "0":
            raise ValueError("CSV exceeded UE's size limit")
        final = rows.pop()
        if final[:len(header)] != header:
            raise ValueError("inconsistent UE headers")
    else:
        final = header
    if len(rows) != FRAMES:
        raise ValueError(f"expected {FRAMES} frames, found {len(rows)}")
    width = len(header)
    for number, row in enumerate(rows, 1):
        if not width <= len(row) <= len(final):
            raise ValueError(f"invalid columns in frame {number}")
        width = len(row)
    return final, rows, metadata


def _read_capture(path):
    final, rows, metadata = read_rows(path)
    fields = (*TIMES, INSTANCES) if INSTANCES in final else TIMES
    for field in fields:
        if final.count(field) != 1:
            raise ValueError(f"missing or ambiguous {field}")
    indices = {field: final.index(field) for field in fields}
    samples = {field: [] for field in fields}
    last_index = max(indices.values())
    for number, row in enumerate(rows, 1):
        if len(row) <= last_index:
            raise ValueError(f"invalid columns in frame {number}")
        for field, index in indices.items():
            try:
                value = float(row[index])
            except ValueError:
                raise ValueError(f"invalid {field} in frame {number}") from None
            if not math.isfinite(value) or value < 0 or (number > WARMUP and field in TIMES and value == 0):
                raise ValueError(f"invalid {field} in frame {number}")
            if number > WARMUP:
                samples[field].append(value)
    problems = []
    try:
        view = read_view(final, rows)
    except ValueError as error:
        view = []
        problems.append(str(error))
    command = metadata.get("[commandline]")
    if command is not None and "-jincibench" not in command.lower().split():
        problems.append("capture lacks -JinCiBench")
    offscreen = None if command is None else "-renderoffscreen" in command.lower().split()
    return samples, view, problems, offscreen


def read_capture(path):
    """Preserve the original three-field API for existing analysis tools."""
    return _read_capture(path)[:3]


def read_samples(path):
    """Retain the metric mapping for callers that read historical captures."""
    return read_capture(path)[0]


def report(path, samples):
    frame = samples["FrameTime"]
    average = fmean(frame)
    p95 = sorted(frame)[math.ceil(len(frame) * 0.95) - 1]
    metrics = " ".join(f"{name}={fmean(samples[name]):.2f}ms" for name in TIMES[1:])
    if INSTANCES in samples:
        metrics += f" {INSTANCES}={fmean(samples[INSTANCES]):.2f}"
    return (f"{path}  n={len(frame)}  FrameTime={average:.2f}ms "
            f"FPS={1000 / average:.2f} P95={p95:.2f}ms {metrics}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captures", type=Path, nargs="+")
    parser.add_argument("--pool", action="store_true", help="combine warmed frames from repeated runs of the same build")
    parser.add_argument("--fixed-view", action="store_true",
                        help="require -JinCiBench in recorded command lines and a locked camera across captures "
                             "(position span <= 0.01 cm, direction span <= 0.0001 per axis)")
    options = parser.parse_args(argv)
    runs = []
    poses = []
    render_modes = set()
    failed = False

    def issue(label, message):
        level = "error" if options.fixed_view else "warning"
        print(f"{label}: {level}: {message}", file=sys.stderr)

    for path in options.captures:
        try:
            samples, view, problems, offscreen = _read_capture(path)
            label = view_label(view) if view else "View unavailable"
            drift = view_drift(view)
            if drift:
                problems.append(f"camera drift after warm-up ({drift})")
            elif view:
                poses.extend(view)
            if problems:
                issue(path, "; ".join(problems))
                if options.fixed_view:
                    failed = True
                    print(f"{path}  {label}", file=sys.stderr)
                    continue
            print(f"{report(path, samples)}  {label}")
            if options.pool:
                runs.append(samples)
                if offscreen is not None:
                    render_modes.add(offscreen)
        except (OSError, csv.Error, ValueError) as error:
            print(f"{path}: {error}", file=sys.stderr)
            failed = True
    if len(poses) > FRAMES - WARMUP:
        drift = view_drift(poses)
        if drift:
            issue("captures", f"different camera views across files ({drift})")
            failed = failed or options.fixed_view
    if len(render_modes) > 1:
        print("captures: cannot pool windowed and offscreen runs", file=sys.stderr)
        failed = True
    if not failed and len(runs) > 1:
        common = set.intersection(*(set(run) for run in runs))
        combined = {name: [x for run in runs for x in run[name]] for name in common}
        print(report("Combined", combined))
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())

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


def read_samples(path):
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
    fields = (*TIMES, INSTANCES) if INSTANCES in final else TIMES
    for field in fields:
        if final.count(field) != 1:
            raise ValueError(f"missing or ambiguous {field}")
    indices = {field: final.index(field) for field in fields}
    samples = {field: [] for field in fields}
    width = len(header)
    last_index = max(indices.values())
    for number, row in enumerate(rows, 1):
        if not width <= len(row) <= len(final) or len(row) <= last_index:
            raise ValueError(f"invalid columns in frame {number}")
        width = len(row)
        for field, index in indices.items():
            try:
                value = float(row[index])
            except ValueError:
                raise ValueError(f"invalid {field} in frame {number}") from None
            if not math.isfinite(value) or value < 0 or (number > WARMUP and field in TIMES and value == 0):
                raise ValueError(f"invalid {field} in frame {number}")
            if number > WARMUP:
                samples[field].append(value)
    return samples


def report(path, samples):
    frame = samples["FrameTime"]
    average = fmean(frame)
    p95 = sorted(frame)[math.ceil(len(frame) * 0.95) - 1]
    metrics = " ".join(f"{name}={fmean(samples[name]):.2f}ms" for name in TIMES[1:])
    if INSTANCES in samples:
        metrics += f" {INSTANCES}={fmean(samples[INSTANCES]):.2f}"
    return (f"{path}  n={len(frame)}  FrameTime={average:.2f}ms "
            f"FPS={1000 / average:.2f} P95={p95:.2f}ms {metrics}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captures", type=Path, nargs="+")
    parser.add_argument("--pool", action="store_true", help="combine warmed frames from repeated runs of the same build")
    options = parser.parse_args()
    runs = []
    failed = False
    for path in options.captures:
        try:
            samples = read_samples(path)
            print(report(path, samples))
            if options.pool:
                runs.append(samples)
        except (OSError, csv.Error, ValueError) as error:
            print(f"{path}: {error}", file=sys.stderr)
            failed = True
    if not failed and len(runs) > 1:
        common = set.intersection(*(set(run) for run in runs))
        combined = {name: [x for run in runs for x in run[name]] for name in common}
        print(report("Combined", combined))
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())

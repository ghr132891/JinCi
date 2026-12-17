"""Validate one main-court to gate transition in each independent UE process."""
from pathlib import Path
import re
import statistics
import sys
import check_playtest as qa


def entry(text, new):
    if re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed', text):
        raise ValueError("UE reported a failure")
    for marker in ("JC_BENCH point=court pitch=-10 yaw=0 input=0 save=0",
                   "JC_APPROACH ready=1 visit=0", "LogExit: Exiting."):
        if text.count(marker)!=1:
            raise ValueError(marker)
    qa.inspect_garden("entry",text,("court","walk"),taijing=True,puji=True)
    qa.inspect_xingying("entry",text,lianmai=True)
    qa.inspect_grass("entry",text,puying=True,yeju=True,rongtai=True)

    def row(pattern):
        matches=re.findall(pattern,text)
        if len(matches)!=1:
            raise ValueError(pattern)
        return matches[0]

    gen,copy,registration,other=map(float,row(
        r"JC_GARDEN_COST zone=walk generate_ms=([\d.]+) copy_ms=([\d.]+) register_ms=([\d.]+) other_ms=([\d.]+)"))
    total=float(row(r"JC_GARDEN_ZONE zone=walk .*?build_ms=([\d.]+)"))
    selected,initial,deferred=map(int,row(
        r"JC_YUYIN staged=(\d) casts=(\d+) deferred=(\d+)"))
    active,changed=map(int,row(r"JC_LIANJING trim=1 casts=(\d+) total=40 changed=(\d+) reset=1 x=-30400 y=0\b"))
    if active!=8 or (selected,initial,changed)!=((1,8,0) if new else (0,40,32)):
        raise ValueError("Unexpected gate shadow coverage or registration path")
    if deferred!=(26 if new else 0) or "JC_YUYIN_WAKE" in text:
        raise ValueError("Unexpected visibility at the fixed gate")
    pose=float(row(r"JC_ENTRY pose_ms=([\d.]+) ready=1 x=-30400 y=0\b"))
    frames=re.findall(r"JC_ENTRY tick=(-?\d+) interval_ms=([\d.]+)",text)
    if [int(k) for k,_ in frames]!=list(range(-10,21)):
        raise ValueError("Incomplete transition")
    timings=[float(v) for _,v in frames]
    if (min(timings)<=0 or abs(total-gen-copy-registration-other)>.005
            or not 0<=registration<=total<=pose<=timings[10]+.001):
        raise ValueError("Inconsistent clock data")
    return (gen,copy,registration,total,pose,statistics.median(timings[:10]),
            timings[10],max(timings[11:]),sum(timings[10:]))


def render_frames(text, base, name):
    # UE stores its own profile in the user directory. Copy only measured
    # counters for this run, leaving launch metadata out of the report.
    import csv
    import math
    filename=re.findall(r'Writing CSV to file : .*/CSV/(Profile[a-zA-Z0-9_().-]+\.csv)',text)
    if len(filename)!=1:
        raise ValueError("Missing UE CSV")
    path=Path.home()/"Library/Application Support/Epic/UnrealEngine/5.9/Saved/Profiling/CSV"/filename[0]
    csv.field_size_limit(32*1024*1024)
    with path.open(encoding="utf-8-sig",newline="") as stream:
        header,*rows=list(csv.reader(stream))
    if rows[-1][:2]!=["[HasHeaderRowAtEnd]","1"] or rows[-2][:len(header)]!=header:
        raise ValueError("Invalid UE CSV footer")
    columns=rows[-2]
    frames=rows[:-2]
    if len(frames)!=220:
        raise ValueError("Incomplete UE frame capture")
    ticks=re.findall(r"\[\s*(\d+)\]LogTemp: Display: JC_ENTRY tick=(-?\d+) interval_ms=([\d.]+)",text)
    if [int(t) for _,t,_ in ticks]!=list(range(-10,21)):
        raise ValueError("Expected 31 timed UE frames")
    fields=["FrameTime","GameThreadTime","RenderThreadTime","GPUTime",
            "Exclusive/GameThread/EventWait","Exclusive/RenderThread/EventWait",
            "Exclusive/GameThread/FlushAsyncLoading","PSO/PSOMisses","View/PosX"]
    indices=[columns.index(k) for k in fields]
    samples=[]
    for frame,tick,elapsed in ticks:
        row=frames[int(frame)]
        values=[float(row[i]) for i in indices]
        if (not all(math.isfinite(v) for v in values) or values[0]<=0
                or abs(values[0]-float(elapsed))>max(12.,.12*values[0])):
            raise ValueError("Tick and UE frame clocks disagree")
        samples.append([int(tick),*values])
    if not (samples[0][-1]>-7000 and samples[-1][-1]<-28000):
        raise ValueError("Camera did not cross to the gate")
    with (base/(name+".frames.csv")).open("w",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(["tick",*fields])
        writer.writerows(samples)
    peak=max(samples[11:],key=lambda row:row[1])
    return peak[0],peak[1],peak[5],peak[6]


if __name__=="__main__":
    base=Path(sys.argv[1])
    print("sample  generate  copy  register  build  pose  pre-median  tick0  peak1-20  sum0-20 | peak_tick frame_ms game_wait_ms render_wait_ms")
    for name in ("Old01","Court01","Court02","Old02"):
        text=(base/(name+".log")).read_text(errors="replace")
        values=entry(text,name.startswith("Court"))+render_frames(text,base,name)
        print(name,*[f"{x:.2f}" for x in values])

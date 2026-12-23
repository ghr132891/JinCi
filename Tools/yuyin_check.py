"""Validate one main-court to gate transition in each independent UE process."""
from pathlib import Path
import re
import statistics
import sys
import check_playtest as qa


def entry(text, new, *, fallback=False, stairs=None):
    if re.search(r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed', text):
        raise ValueError("UE reported a failure")
    for marker in ("JC_BENCH point=court pitch=-10 yaw=0 input=0 save=0",
                   "JC_APPROACH ready=1 visit=0", "LogExit: Exiting."):
        if text.count(marker)!=1:
            raise ValueError(marker)
    # None selects the historical bank. The two stair runs both include Yeying.
    modern=stairs is not None
    qa.inspect_garden("entry",text,("court","walk"),taijing=True,puji=True,
                      pusui=modern,jiebai=bool(stairs))
    if not fallback:
        qa.inspect_xingying("entry",text,lianmai=True,yeying=modern)
    qa.inspect_grass("entry",text,puying=True,yeju=True,rongtai=True,pusui=modern)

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


def check_approach(text, queued, *, settled=True):
    rows=re.findall(r"JC_SHOUJING requested=(\d+) completed=(\d+) lead_ms=([\d.]+)",text)
    if len(rows)!=int(queued) or text.count("JC_SHOUJING ")!=len(rows):
        raise ValueError("Unexpected approach load")
    if queued:
        count,loaded,lead=rows[0]
        if (int(count)!=21 or not 0<=int(loaded)<=21 or (settled and count!=loaded)
                or float(lead)<=0 or text.index("JC_SHOUJING ")>text.index("JC_TEMPLE_WALK ")):
            raise ValueError("Approach assets missed the load window")


def check_water(text, *, old=False, fallback=0):
    material=("M_QiuyingWater","M_XiliWater","M_HanfangWater")[fallback]
    legacy=int(old or fallback==2)
    shallow=int(old or fallback==1)
    actual=re.findall(r"JC_POOL_LOAD [^\r\n]+",text)
    expected=f"JC_POOL_LOAD legacy={legacy} shallow={shallow} fallback={fallback} material={material}"
    if actual!=[expected]:
        raise ValueError(f"Unexpected pool load order {actual}")
    if re.findall(r"JC_QUANTING_POOLS [^\r\n]+",text)!=[f"JC_QUANTING_POOLS count=9 material={material}"]:
        raise ValueError("Incorrect pool count or active material")
    if fallback:
        profile=f"JC_QIUYING pools=0 profile=0x0 material={material}"
        if ("JC_XINGYING " in text or "JC_QUANYI " in text or
                re.findall(r"JC_QIUYING [^\r\n]+",text)!=[profile]):
            raise ValueError("A depth profile survived the fallback")
        bank="pools=9 stones=714 triangles=39984" if fallback==1 else "pools=0 stones=0 triangles=0"
        if re.findall(r"JC_XILI [^\r\n]+",text)!=[f"JC_XILI {bank} bank=M_XiliBank"]:
            raise ValueError("Unexpected bank geometry for fallback material")
        lilies="JC_QUANTING_LILIES count=45 mesh=SM_QuantingLily collision=0"
        if re.findall(r"JC_QUANTING_LILIES [^\r\n]+",text)!=[lilies]:
            raise ValueError("Lost lily instances")


def verify_surfaces(text):
    for inspect in (qa.inspect_roofs,qa.inspect_lamps,qa.inspect_quanyi,qa.inspect_chengyan,
                    qa.inspect_apron,qa.inspect_channels,qa.inspect_walls):
        inspect("entry",text)
    qa.inspect_tingwa("entry",text,tongqin=True)
    qa.inspect_springs("entry",text,edition="Qiuying")
    if "JC_LIANGQUAN cups=SM_Liangquan water=M_LiangquanWater" not in text:
        raise ValueError("Missing lesson assets")


def read_capture(text, *, user_dir=None, expected_frames=220):
    # UE stores its own profile in the user directory. Copy only measured
    # counters for this run, leaving launch metadata out of the report.
    filename=re.findall(r'Writing CSV to file : .*/CSV/(Profile[a-zA-Z0-9_().-]+\.csv)',text)
    if len(filename)!=1:
        raise ValueError("Missing UE CSV")
    root=Path.home()/"Library/Application Support/Epic/UnrealEngine/5.9/Saved"
    if user_dir is not None:
        # Mac resolves a relative -UserDir under the UE version directory.
        if user_dir.is_absolute() or '..' in user_dir.parts:
            raise ValueError("Expected a relative user directory")
        root=root.parent/user_dir/'Saved'
    return read_capture_file(root/'Profiling/CSV'/filename[0], expected_frames)


def read_capture_file(path, expected_frames):
    import csv
    csv.field_size_limit(32*1024*1024)
    with path.open(encoding="utf-8-sig",newline="") as stream:
        header,*rows=list(csv.reader(stream))
    if len(rows)<2 or rows[-1][:2]!=["[HasHeaderRowAtEnd]","1"] or rows[-2][:len(header)]!=header:
        raise ValueError("Invalid UE CSV footer")
    columns=rows[-2]
    frames=rows[:-2]
    if len(frames)!=expected_frames:
        raise ValueError("Incomplete UE frame capture")
    return columns,frames


def render_frames(text, base, name, *, loading=False, capture=None):
    import csv
    import math
    columns,frames=read_capture(text) if capture is None else capture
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
    result=(peak[0],peak[1],peak[5],peak[6])
    if loading:
        load=re.findall(r"LogLoad: Took ([\d.]+) seconds to LoadMap\(/Game/Maps/L_JinCi_Detail\)",text)
        if len(load)!=1:
            raise ValueError("Missing map timing")
        # Include all frames before the crossing, even those outside the probe.
        frame_index=columns.index("FrameTime")
        prior=[float(r[frame_index]) for r in frames[:int(ticks[10][0])]]
        result+=(1000*float(load[0]),sum(prior),samples[10][7],samples[16][1],samples[16][8])
    return result


if __name__=="__main__":
    mode=sys.argv[2] if len(sys.argv)==3 else "--yuyin"
    if len(sys.argv) not in (2,3) or mode not in ("--yuyin","--shoujing","--warm","--fallback","--jiebai"):
        raise ValueError("Unknown comparison")
    loading=mode!="--yuyin"
    base=Path(sys.argv[1])
    print("sample  generate  copy  register  build  pose  pre-median  tick0  peak1-20  sum0-20 | peak_tick frame_ms game_wait_ms render_wait_ms"+
          (" | map_ms prior_ms flush_ms frame6_ms pso6" if loading else ""))
    names=("Shallow","Legacy") if mode=="--fallback" else ("Old01","Court01","Court02","Old02")
    for name in names:
        text=(base/(name+".log")).read_text(errors="replace")
        fallback={"Shallow":1,"Legacy":2}.get(name,0)
        stairs=name.startswith("Court") if mode=="--jiebai" else None
        if loading:
            check_approach(text,mode=="--warm" and name.startswith("Court"))
            check_water(text,old=stairs is None and name.startswith("Old"),fallback=fallback)
            if not fallback:
                verify_surfaces(text)
        values=entry(text,loading or name.startswith("Court"),fallback=bool(fallback),stairs=stairs)
        values+=render_frames(text,base,name,loading=loading)
        print(name,*[f"{x:.2f}" for x in values])

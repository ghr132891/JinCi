"""Verify matched water-stage cameras, the missed echo retry and frame times."""
import math
from pathlib import Path
import re
import statistics
import sys

import check_playtest as qa
from check_playtest import require
from yuyin_check import read_capture

VIEWS = ("StageMirror", "Echo", "Apron", "Lip", "ReturnStage")
CAMERAS = (
    (-20730,-56,3780,-18990,0,3764,69),
    (-20125,-244,3710,-19785,15,3613,65),
    (-20038,223,3696,-19777,268,3604,51),
    (-19905,324,3661,-19752,492,3605,52),
    (-19090,162,3788,-19778,26,3664,73),
)


def read_run(base, name, new):
    log = (base/f"{name}.log").read_text(errors="replace")
    require("LogExit: Exiting." in log and not re.search(
        r"JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|missing usage flag",
        log), f"{name} UE error")
    commands = re.findall(r"LogInit: Command Line: (.*)", log)
    require(len(commands) == 1, "Unexpected UE launch count")
    args = commands[0].split()
    require(("-JinCiOldJinglan" in args) != new and f"-UserDir={base/name}" in args,
            "Wrong water or user directory")
    qa.inspect_apron(name,log,jinglan=new)
    qa.inspect_paper_motion(name,log)
    return log,args


def timeline(log, new):
    rows = re.findall(r"\[\s*(\d+)\]LogTemp: Display: JC_JINGLAN_VIEW frame=(\d+) lessons=(\d+) "
                      r"life=(\d+) warning=([\d.]+) lock=(-?\d+)",log)
    require(len(rows)==180 and "JC_JINGLAN_END frames=180" in log, "Incomplete retry")
    require(re.findall(r"JC_MOTION (\d+) aim=(-?\d+)",log)==[("3","23"),("2","-1")],
            "Expected one seal and one echo")
    for i,(tick,frame,lessons,life,warning,lock) in enumerate(rows):
        expect = 0 if i==0 else 1 if i<9 else 3 if i<129 else 7
        t = 2-((i-9)%60)/30 if 9<=i<129 else 0.
        require(int(frame)==i and int(lessons)==expect and life=="100" and lock=="23" and
                abs(float(warning)-t)<.0001, f"Stage lesson diverged at {i}")
    pulses = re.findall(r"\[\s*(\d+)\]LogTemp: Display: JC_JINGLAN_PULSE x=([-\d.]+) y=([-\d.]+) time=([-\d.]+)",log)
    require(len(pulses)==(31 if new else 0),"Unexpected wave count")
    for k,(tick,x,y,age) in enumerate(pulses):
        expect = (k+1)/30 if k<30 else -1.
        require(tick==rows[69+k][0] and float(x)==-105 and float(y)==0 and abs(float(age)-expect)<.0001,
                "Wrong wave origin, age or expiry")
    return rows


def inspect(base,side,retry):
    new=side=="after"
    log,args=read_run(base,side,new)
    flag="-JinCiJinglanStudy" if retry else "-JinCiYinglingReel"
    require({"-JinCiPortraits","-JinCiVerifyBeds",flag,"-benchmark","-fps=30"}.issubset(args),
            "Unexpected capture mode")
    if retry:
        rows=timeline(log,new)
        ticks=[row[0] for row in rows]
        qa.PROOF=base/side/"Saved/Screenshots/MacEditor"
        prefix="Retry"
    else:
        cameras=re.findall(r"JC_ART_CAMERA eye=([^\r\n]+)",log)
        expected=[f"X={x:.3f} Y={y:.3f} Z={z:.3f} target=X={a:.3f} Y={b:.3f} Z={c:.3f} fov={d:.1f}"
                  for x,y,z,a,b,c,d in CAMERAS]
        require(cameras==expected and "JC_QINGBO_END shots=450" in log,"Camera mismatch")
        rows=re.findall(r"\[\s*(\d+)\]LogTemp: Display: JC_QINGBO_VIEW (\w+) frame=(\d+) tide=125.00",log)
        require([(view,int(frame)) for _,view,frame in rows]==[(v,i) for v in VIEWS for i in (0,89)],
                "Unexpected camera order")
        ticks=[str(int(t)+i) for t,_,_ in rows[::2] for i in range(90)]
        qa.PROOF=base/side/"Saved/Yingling/reel"
        prefix="Yingling_"
    shots=re.findall(r'\[\s*(\d+)\]LogCore: Display: Tracing Screenshot "(\w+)" taken with size: 1280 x 800', log)
    require(shots==[(t,f"{prefix}{i:04d}") for i,t in enumerate(ticks)],"Wrong screenshot sequence")
    start=(base/side/"started").stat().st_mtime_ns
    require(len({qa.inspect_frame(n,start,(1280,800)) for _,n in shots})==len(ticks),"Duplicate frames")
    return rows,re.findall(r"JC_YINGLING [^\r\n]+",log)


def images(base,retry):
    import numpy as np
    from PIL import Image
    require(inspect(base,"before",retry)==inspect(base,"after",retry),"Pose or timing drift")
    path="Saved/Screenshots/MacEditor/Retry" if retry else "Saved/Yingling/reel/Yingling_"
    def read(side,i):
        with Image.open(base/side/f"{path}{i:04d}.png") as im:
            return np.asarray(im.convert("L"),dtype=np.int16)
    for j,shot in enumerate(("miss","retry") if retry else VIEWS):
        metrics=[]
        echo=[[],[]]
        for i in range(j*90,j*90+90):
            pair=[read(side,i) for side in ("before","after")]
            diff=abs(pair[0]-pair[1])
            metrics.append([diff.mean(), (diff>=12).mean(),diff[:185].mean()])
            if not retry and j==1:
                for samples,frame in zip(echo,pair):
                    samples.append(frame[365:750,1010:1240].copy())
        data=np.array(metrics)
        print(shot,"mean, fraction>=12, top",np.round(data.mean(axis=0),4))
        require(.03<data[:,0].mean()<30,"Insufficient response or incorrect image")
        if retry or j in (0,1,4):
            require(data[:,2].mean()<1,"Scene or HUD shifted")
        if not retry and j==1:
            for side,frames in zip(("before","after"),echo):
                a=np.stack(frames)
                d=abs(np.diff(a,axis=0))
                print(side,"brightness, adjacent, p99, half-second",
                      *(round(float(n),3) for n in (a.mean(),d.mean(),np.percentile(d,99),abs(a[:-15]-a[15:]).mean())))
                require(.01<d.mean()<10 and np.percentile(d,99)<65,"Static or unstable reflection")


def timing(base):
    print("sample median_ms p95_ms peak_ms GPU_median_ms")
    for name in ("Base01","New02","New03","Base04"):
        log,args=read_run(base,name,name.startswith("New"))
        require({"-JinCiBench","-JinCiQuantingBench","-JinCiJianboBench","-ResX=1920","-ResY=1080","-novsync"}.issubset(args)
                and "JC_BENCH point=springs input=0 save=0" in log
                and "-benchmark" not in args and "Tracing Screenshot" not in log, "Invalid timing run")
        cols,rows=read_capture(log,user_dir=base/name)
        frames,gpu=[],[]
        for row in rows[60:]:
            pos=tuple(float(row[cols.index("View/Pos"+axis)]) for axis in "XYZ")
            require(math.dist(pos,CAMERAS[1][:3])<1, "Wrong paper camera")
            frames.append(float(row[cols.index("FrameTime")]))
            gpu.append(float(row[cols.index("GPUTime")]))
        require(all(math.isfinite(v) and v>0 for v in frames+gpu),"Invalid frame times")
        print(name,*(round(n,2) for n in (statistics.median(frames),sorted(frames)[151],
                                         max(frames),statistics.median(gpu))))


if __name__=="__main__":
    if (len(sys.argv) not in (2,3) or sys.argv[2:] not in ([],["timing"],["retry"]) or
            not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}",sys.argv[1])):
        raise SystemExit("Usage: python3 Tools/jinglan_check.py LABEL [timing|retry]")
    root=Path("Saved/Jinglan")/sys.argv[1]
    if sys.argv[2:]==["timing"]:
        timing(root)
    else:
        images(root,sys.argv[2:]==["retry"])

"""Compare water-stage vegetation without mixing screenshots into frame timings."""
import math
from pathlib import Path
import re
import statistics
import sys

import check_playtest as qa
from check_playtest import require
from jianshi_check import bed_hashes
from yuyin_check import read_capture

EYES=(
    (-20142,701,3700,-19733,500,3624,67),
    (-20019,626,3655,-19912,540,3615,58),
    (-19905,-638,3643,-20032,-542,3611,54),
    (-19690,-1020,3792,-19642,37,3644,69),
)


def margins(log,new):
    rows=re.findall(r"JC_YANJIE_SIDE sign=(-?1) verts=(\d+) faces=(\d+) min=X=([-\d.]+) Y=([-\d.]+) "
                    r"Z=([-\d.]+) max=X=([-\d.]+) Y=([-\d.]+) Z=([-\d.]+)",log)
    require(len(rows)==log.count("JC_YANJIE_SIDE ")==(2 if new else 0),"Missing planting bounds")
    require(not new or {r[0] for r in rows}=={"1","-1"},"Missing side")
    for hand,v,t,*bounds in rows:
        require((int(v),int(t))==((10890,12744) if hand=="1" else (10458,12344)),
                "Wrong number of folded leaves or seed heads")
        x0,y0,z0,x1,y1,z1=map(float,bounds)
        a,b=(y0,y1) if hand=="1" else (-y1,-y0)
        require(-20130<x0<x1<-19550 and 513<a<b<580 and -.9<z0<0 and 30.<z1<48.,
                "Crosses water, tablet or path")
    expected=["pinned=50 vertices=2160"] if new else []
    require(re.findall(r"JC_YANJIE_WIND ([^\r\n]+)",log)==expected,"Seed stalk pinning failed")
    moving,moss=(665702,36820) if new else (647554,34420)
    require(f"JC_QINGLU_CHECK moving={moving} moss={moss} invalid=0" in log,"Invalid grass geometry")
    require("JC_YEJU_CHECK roots=708 petals=107380" in log,"Existing flowers changed")


def compare(old,new):
    require(set(old)==set(new)==set(range(40)),"Missing bed")
    for slot in range(40):
        if slot not in (4,16):
            require(old[slot]==new[slot],f"Unrelated bed {slot} changed")
        else:
            v,i,h=old[slot]
            a,b,c=new[slot]
            require(c!=h and (int(a)-int(v),int(b)-int(i))==
                    ((10458,12344*3) if slot==4 else (10890,12744*3)),f"Unexpected change at {slot}")


def inspect(base,side,new):
    log=(base/f"{side}.log").read_text(errors="replace")
    require("LogExit: Exiting." in log and not re.search(
        r"JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|missing usage flag",
        log),f"{side} UE error")
    cmds=re.findall(r"LogInit: Command Line: (.*)",log)
    require(len(cmds)==1,"Unexpected UE process count")
    args=cmds[0].split()
    require({"-game","-JinCiVerifyBeds",f"-UserDir={base/side}"}.issubset(args)
            and ("-JinCiOldYanjie" in args)!=new,"Wrong capture mode")
    qa.inspect_garden(side,log,("walk",),jiebai=True,jianshi=True,taihen=True,yanjie=new)
    qa.inspect_apron(side,log,wenjin=True)
    margins(log,new)
    return log,args,bed_hashes(log)


def shots(base,side):
    log,args,beds=inspect(base,side,side=="after")
    require({"-benchmark","-fps=30","-JinCiPortraits","-JinCiYanjieStudy"}.issubset(args)
            and "JC_YANJIE_END frames=450" in log,"Capture incomplete")
    qa.inspect_paper_motion(side,log)
    eyes=re.findall(r"JC_ART_CAMERA eye=([^\r\n]+)",log)
    require(eyes==[f"X={x:.3f} Y={y:.3f} Z={z:.3f} target=X={a:.3f} Y={b:.3f} Z={c:.3f} fov={d:.1f}"
                   for x,y,z,a,b,c,d in EYES],"Camera mismatch")
    views=re.findall(r"\[\s*(\d+)\]LogTemp: Display: JC_YANJIE_VIEW frame=(\d+) loc=([^\r\n]+)",log)
    ticks=[str(61+i+20*(i//90)) for i in range(450)]
    require(views==[(t,str(i),"X=-20233.000 Y=347.000 Z=3692.150") for i,t in enumerate(ticks)],
            "Player or clock mismatch")
    captures=re.findall(r'\[\s*(\d+)\]LogCore: Display: Tracing Screenshot "(\w+)" taken with size: 1280 x 800',log)
    require(captures==[(t,f"Verge{i:04d}") for i,t in enumerate(ticks)],"Missing or shifted frame")
    start=(base/side/"started").stat().st_mtime_ns
    qa.PROOF=base/side/"Saved/Screenshots/MacEditor"
    require(len({qa.inspect_frame(name,start,(1280,800)) for _,name in captures})==450,"Stale capture")
    return beds,re.findall(r"JC_YINGLING [^\r\n]+",log)


def images(base):
    from PIL import Image
    import numpy as np
    old,pose=shots(base,"before")
    new,other=shots(base,"after")
    compare(old,new)
    require(pose==other,"Puppet pose drift")
    def read(side,i):
        with Image.open(base/side/f"Saved/Screenshots/MacEditor/Verge{i:04d}.png") as img:
            return np.asarray(img.convert("L"),dtype=np.int16)
    for j,name in enumerate(("player","approach","right","left","side")):
        measurements=[]
        centres=[]
        for i in range(j*90,j*90+90):
            a,b=read("before",i),read("after",i)
            d=abs(a-b)
            if name=="left":
                # The outer stalk is silhouetted against static paving.
                # Subtract the matching old frame before tracking its tip.
                y,x=np.nonzero(d[96:195,495:620]>=20)
                require(x.size>45,"Missing spikelets")
                centres.append((x.mean(),y.mean()))
            measurements.append((d.mean(),(d>=12).mean(),d[:180].mean(),d[318:503,213:472].mean()))
        overall,area,top,lesson=np.mean(measurements,axis=0)
        print(name,"mean, fraction >=12, top",round(overall,3),round(area,5),round(top,3))
        require(.025<overall<35,f"{name} blank or mismatched scene")
        if centres:
            xy=np.asarray(centres)
            sweep=np.ptp(xy,axis=0)
            jump=np.linalg.norm(np.diff(xy,axis=0),axis=1).max()
            print("left spikelet extent, maximum step",np.round(sweep,2),round(jump,2))
            require(sweep[0]>2 and jump<6,"Frozen or detached spikelet")
        if j==0:
            print("player lesson",round(lesson,4))
            require(top<1 and lesson<1,"Lesson or HUD shifted")


def timing(base,steady=False):
    total,start=(720,240) if steady else (220,60)
    beds={}
    print("sample median_ms p95_ms peak_ms GPU_median_ms warm_over50 measured_over50 render_at_peak GPU_at_peak")
    for name in ("Base01","New02","New03","Base04"):
        new=name.startswith("New")
        log,args,mesh=inspect(base,name,new)
        require(mesh==beds.setdefault(new,mesh),"Non-deterministic planting")
        require({"-JinCiBench","-JinCiQuantingBench","-JinCiYanjieBench","-ResX=1920","-ResY=1080","-novsync"}.issubset(args)
                and "JC_BENCH point=springs input=0 save=0" in log and "-benchmark" not in args
                and "Tracing Screenshot" not in log,"Invalid timing run")
        require(f"-csvCaptureFrames={total}" in args,"Unexpected capture length")
        cols,rows=read_capture(log,user_dir=base/name,expected_frames=total)
        warm=sum(float(r[cols.index("FrameTime")])>50 for r in rows[:start])
        frames,gpu,render=[],[],[]
        for row in rows[start:]:
            pos=tuple(float(row[cols.index("View/Pos"+axis)]) for axis in "XYZ")
            require(math.dist(pos,EYES[1][:3])<1,"Wrong camera")
            frames.append(float(row[cols.index("FrameTime")]))
            gpu.append(float(row[cols.index("GPUTime")]))
            render.append(float(row[cols.index("RenderThreadTime")]))
        require(len(frames)==total-start and all(math.isfinite(x) and x>0 for x in frames+gpu+render),
                "Invalid frame times")
        peak=frames.index(max(frames))
        p95=sorted(frames)[math.ceil(.95*len(frames))-1]
        print(name,*(round(n,2) for n in (statistics.median(frames),p95,max(frames),statistics.median(gpu),
                                         warm,sum(x>50 for x in frames),render[peak],gpu[peak])))
    compare(beds[False],beds[True])


if __name__=="__main__":
    if (len(sys.argv) not in (2,3) or sys.argv[2:] not in ([],["timing"],["steady"]) or
            not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}",sys.argv[1])):
        raise SystemExit("Usage: python3 Tools/yanjie_check.py LABEL [timing|steady]")
    base=Path("Saved/Yanjie")/sys.argv[1]
    if sys.argv[2:]:
        timing(base,sys.argv[2:]==["steady"])
    else:
        images(base)

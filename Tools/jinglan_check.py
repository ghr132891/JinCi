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


BANK_VIEWS = ("StageMirror", "Echo", "RightGrass", "Lip", "LeftGrass")
BANK_CAMERAS = (CAMERAS[0], CAMERAS[1], (-19980,288,3672,-19918,492,3604,65), CAMERAS[3],
                (-19802,-278,3670,-19702,-476,3604,65))


def read_run(base, name, new):
    log = (base/f"{name}.log").read_text(errors="replace")
    require("LogExit: Exiting." in log and not re.search(
        r"JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material|missing usage flag",
        log), f"{name} UE error")
    commands = re.findall(r"LogInit: Command Line: (.*)", log)
    require(len(commands) == 1, "Unexpected UE launch count")
    args = commands[0].split()
    wenjin=base.parent.name=="Wenjin"
    require((f"-JinCiOld{base.parent.name}" in args) != new and f"-UserDir={base/name}" in args,
            "Wrong water or user directory")
    if base.parent.name in ("Yishi","Suiying"):
        bank=base.parent.name=="Suiying"
        qa.inspect_apron(name,log,wenjin=True,zhuzi=True,yishi=bank or new,suiying=bank and new)
        qa.inspect_garden(name,log,("walk",),jiebai=True,jianshi=True,taihen=True,yanjie=True,suifeng=True)
        require("JC_TEMPLE_WALK pieces=4412 supports=136 ready=1" in log and
                "JC_QINGLU_CHECK moving=675576 moss=37520 invalid=0" in log,
                "Water test has a mismatched garden or stage")
    elif base.parent.name=="Zhuzi":
        qa.inspect_apron(name,log,wenjin=True,zhuzi=new)
        qa.inspect_garden(name,log,("walk",),jiebai=True,jianshi=True,taihen=True,yanjie=True)
        require("JC_TEMPLE_WALK pieces="+("4412" if new else "4419")+" supports=136 ready=1" in log,
                "Unexpected instance or support count")
    else:
        qa.inspect_apron(name,log,jinglan=(not new if wenjin else new),wenjin=wenjin and new)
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


def inlay_views(log):
    rows=re.findall(r"\[\s*(\d+)\]LogTemp: Display: JC_WENJIN_VIEW frame=(\d+) loc=([^\r\n]+)",log)
    require(rows==[(str(i+61+(20 if i>=90 else 0)),str(i),"X=-20450.000 Y=0.000 Z=3692.150")
                   for i in range(180)] and "JC_WENJIN_END frames=180" in log,"Player or view timing drift")
    require(re.findall(r"JC_ART_CAMERA eye=([^\r\n]+)",log)==[
        "X=-19668.000 Y=694.000 Z=3930.000 target=X=-19415.000 Y=694.000 Z=3615.000 fov=62.0"
    ],"Wrong inscription view")
    return rows


def inspect(base,side,retry,inlay=False):
    new=side=="after"
    log,args=read_run(base,side,new)
    flag="-JinCiWenjinStudy" if inlay else "-JinCiJinglanStudy" if retry else "-JinCiYinglingReel"
    require({"-JinCiPortraits","-JinCiVerifyBeds",flag,"-benchmark","-fps=30"}.issubset(args),
            "Unexpected capture mode")
    if retry or inlay:
        rows=inlay_views(log) if inlay else timeline(log,new or base.parent.name in ("Wenjin","Yishi","Suiying"))
        ticks=[row[0] for row in rows]
        qa.PROOF=base/side/"Saved/Screenshots/MacEditor"
        prefix="Inlay" if inlay else "Retry"
    else:
        bank=base.parent.name=="Suiying"
        require(("-JinCiSuiyingStudy" in args)==bank,"Wrong bank view mode")
        cameras=re.findall(r"JC_ART_CAMERA eye=([^\r\n]+)",log)
        expected=[f"X={x:.3f} Y={y:.3f} Z={z:.3f} target=X={a:.3f} Y={b:.3f} Z={c:.3f} fov={d:.1f}"
                  for x,y,z,a,b,c,d in (BANK_CAMERAS if bank else CAMERAS)]
        require(cameras==expected and "JC_QINGBO_END shots=450" in log,"Camera mismatch")
        rows=re.findall(r"\[\s*(\d+)\]LogTemp: Display: JC_QINGBO_VIEW (\w+) frame=(\d+) tide=125.00",log)
        require([(view,int(frame)) for _,view,frame in rows]==[(v,i) for v in (BANK_VIEWS if bank else VIEWS) for i in (0,89)],
                "Unexpected camera order")
        ticks=[str(int(t)+i) for t,_,_ in rows[::2] for i in range(90)]
        qa.PROOF=base/side/"Saved/Yingling/reel"
        prefix="Yingling_"
    shots=re.findall(r'\[\s*(\d+)\]LogCore: Display: Tracing Screenshot "(\w+)" taken with size: 1280 x 800', log)
    require(shots==[(t,f"{prefix}{i:04d}") for i,t in enumerate(ticks)],"Wrong screenshot sequence")
    start=(base/side/"started").stat().st_mtime_ns
    require(len({qa.inspect_frame(n,start,(1280,800)) for _,n in shots})==len(ticks),"Duplicate frames")
    poses=re.findall(r"JC_YINGLING [^\r\n]+",log)
    if base.parent.name=="Suiying":
        from jianshi_check import bed_hashes
        return rows,poses,bed_hashes(log)
    return rows,poses


def images(base,retry,inlay=False):
    import numpy as np
    from PIL import Image
    require(inspect(base,"before",retry,inlay)==inspect(base,"after",retry,inlay),"Pose or timing drift")
    bank=base.parent.name=="Suiying"
    views=("miss","retry") if retry else (BANK_VIEWS if bank else VIEWS)
    path="Saved/Screenshots/MacEditor/Retry" if retry else "Saved/Yingling/reel/Yingling_"
    if inlay:
        views=("player","glyph")
        path="Saved/Screenshots/MacEditor/Inlay"
    def read(side,i):
        with Image.open(base/side/f"{path}{i:04d}.png") as im:
            return np.asarray(im.convert("L"),dtype=np.int16)
    # Test the submerged silhouettes only. The distant entrance, puppet
    # and HUD are controls and need not change when the bank is off screen.
    masks={"RightGrass":(555,395,835,530),"Lip":(488,388,760,535),
           "LeftGrass":(413,386,688,512)}
    for j,shot in enumerate(views):
        metrics=[]
        reflected=[]
        copper=[]
        echo=[[],[]]
        for i in range(j*90,j*90+90):
            pair=[read(side,i) for side in ("before","after")]
            diff=abs(pair[0]-pair[1])
            metrics.append([diff.mean(), (diff>=12).mean(),diff[:185].mean()])
            if bank and shot in masks:
                x,y,r,b=masks[shot]
                reflected.append((pair[1]-pair[0])[y:b,x:r].copy())
            if shot=="glyph":
                # The mid-stroke of 归 and its neighbouring blank stone.
                copper.append([pair[1][435:444,625:720].mean(),pair[1][466:492,625:720].mean()])
            if shot in ("Echo","player") or (base.parent.name=="Yishi" and shot in ("Apron","Lip")):
                for samples,frame in zip(echo,pair):
                    if shot=="Apron":
                        region=frame[485:690,300:800]
                    elif shot=="Lip":
                        region=frame[540:725,180:730]
                    else:
                        region=frame[500:568,686:805] if inlay else frame[365:750,1010:1240]
                    samples.append(region.copy())
        data=np.array(metrics)
        print(shot,"mean, fraction>=12, top",np.round(data.mean(axis=0),4))
        if bank:
            require(data[:,0].mean()<.65 and data[:,2].mean()<.4,"Unrelated scene or HUD change")
            if reflected:
                signal=np.stack(reflected)
                area=(np.abs(signal)>=8).sum(axis=(1,2))
                motion=np.abs(np.diff(signal,axis=0))
                print(shot,"bank pixels >=8 min/median/max",int(area.min()),int(np.median(area)),
                      int(area.max()),"motion",round(float(motion.mean()),3))
                require(area.min()>12 and np.median(area)>45,"Missing submerged leaf silhouettes")
                require(.025<motion.mean()<6,"Frozen or unstable reflection")
        elif base.parent.name=="Zhuzi":
            if shot=="player":
                require(data[:,0].mean()<.25, "Unexpected change at the pool entrance")
            else:
                require(.1<data[:,0].mean()<10 and data[:,2].mean()<.25,"Glyph or framing changed unexpectedly")
        else:
            require(.03<data[:,0].mean()<30,"Insufficient response or incorrect image")
        if shot=="glyph":
            contrast=np.asarray(copper)
            print("brass, stone",np.round(contrast.mean(axis=0),2))
            require(np.min(contrast[:,0]-contrast[:,1])>18,"Unreadable inlay")
        if retry or shot in ("StageMirror","Echo","ReturnStage","player"):
            require(data[:,2].mean()<1,"Scene or HUD shifted")
        if echo[0]:
            if shot in ("Apron","Lip"):
                change=np.mean([np.abs(a-b).mean() for a,b in zip(*echo)])
                print("submerged paving mean difference",round(float(change),3))
                require(.25<change<25,"Missing bed response or shifted framing")
            for side,frames in zip(("before","after"),echo):
                a=np.stack(frames)
                d=abs(np.diff(a,axis=0))
                print(side,"brightness, adjacent, p99, half-second",
                      *(round(float(n),3) for n in (a.mean(),d.mean(),np.percentile(d,99),abs(a[:-15]-a[15:]).mean())))
                require(.01<d.mean()<10 and np.percentile(d,99)<65,"Static or unstable reflection")


def relief(base):
    import numpy as np
    from PIL import Image
    views=[]
    for side in ("before","after"):
        log,args=read_run(base,side,side=="after")
        require({"-JinCiZhuziBench","-JinCiQuantingBench","-JinCiBench","-benchmark","-fps=30"}.issubset(args),
                "Wrong relief capture")
        require(re.findall(r"JC_ART_CAMERA eye=([^\r\n]+)",log)==[
            "X=-19555.000 Y=763.000 Z=3668.000 target=X=-19442.000 Y=687.000 Z=3617.000 fov=68.0"],
            "Relief camera drift")
        require(re.findall(r'\[\s*(\d+)\]LogCore: Display: Tracing Screenshot "(\w+)" taken with size: 1280 x 800',
                           log)==[("126","Relief")],"Missing or mistimed relief")
        qa.PROOF=base/side/"Saved/Screenshots/MacEditor"
        qa.inspect_frame("Relief",(base/side/"started").stat().st_mtime_ns,(1280,800))
        with Image.open(qa.PROOF/"Relief.png") as im:
            views.append(np.asarray(im,dtype=np.int16)[:,:,:3])
    delta=abs(views[1]-views[0]).max(axis=2)
    print("relief changed pixels >12, background mean",int((delta>12).sum()),round(float(delta[:200].mean()),4))
    require((delta>12).sum()>30000 and delta[:200].mean()<1,"No relief response or shifted background")


def timing(base):
    location=base.parent.name
    bench,eye={"Jinglan":("-JinCiJianboBench",CAMERAS[1][:3]),
               "Wenjin":("-JinCiWenjinBench",CAMERAS[0][:3]),
               "Zhuzi":("-JinCiZhuziBench",(-19555,763,3668)),
               "Yishi":("-JinCiJianboBench",CAMERAS[1][:3]),
               "Suiying":("-JinCiSuiyingBench",BANK_CAMERAS[2][:3])}[location]
    count,skip=(720,240) if location in ("Yishi","Suiying") else (220,60)
    print("sample median_ms p95_ms peak_ms GPU_median_ms warm_over50 measured_over50")
    for name in ("Base01","New02","New03","Base04"):
        log,args=read_run(base,name,name.startswith("New"))
        require({"-JinCiBench","-JinCiQuantingBench",bench,"-ResX=1920","-ResY=1080","-novsync"}.issubset(args)
                and "JC_BENCH point=springs input=0 save=0" in log
                and "-benchmark" not in args and "Tracing Screenshot" not in log, "Invalid timing run")
        cols,rows=read_capture(log,user_dir=base/name,expected_frames=count)
        frames,gpu=[],[]
        for row in rows[skip:]:
            pos=tuple(float(row[cols.index("View/Pos"+axis)]) for axis in "XYZ")
            require(math.dist(pos,eye)<1, "Wrong bench camera")
            frames.append(float(row[cols.index("FrameTime")]))
            gpu.append(float(row[cols.index("GPUTime")]))
        require(all(math.isfinite(v) and v>0 for v in frames+gpu),"Invalid frame times")
        print(name,*(round(n,2) for n in (statistics.median(frames),sorted(frames)[math.ceil(.95*len(frames))-1],
                                         max(frames),statistics.median(gpu))),
              sum(float(r[cols.index("FrameTime")])>50 for r in rows[:skip]),sum(x>50 for x in frames))


if __name__=="__main__":
    edition={"--wenjin":"Wenjin","--zhuzi":"Zhuzi","--yishi":"Yishi","--suiying":"Suiying"}.get(sys.argv[1] if len(sys.argv)>1 else "", "Jinglan")
    args=sys.argv[1:] if edition=="Jinglan" else sys.argv[2:]
    modes={"Jinglan":("","timing","retry"),"Wenjin":("","timing","retry","inlay"),
           "Zhuzi":("timing","inlay","low"),"Yishi":("","timing","retry"),
           "Suiying":("","timing","retry")}[edition]
    if (len(args) not in (1,2) or (args[1] if len(args)==2 else "") not in modes or
            not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,60}",args[0])):
        raise SystemExit("Usage: python3 Tools/jinglan_check.py [--wenjin|--zhuzi|--yishi|--suiying] LABEL [timing|retry|inlay|low]")
    root=Path("Saved")/edition/args[0]
    if args[1:]==["low"]:
        relief(root)
    elif args[1:]==["timing"]:
        timing(root)
    else:
        images(root,args[1:]==["retry"],args[1:]==["inlay"])

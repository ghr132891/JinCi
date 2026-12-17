"""Inspect the whole 220-frame capture, including late frames after the entry probe."""
import csv
import math
from pathlib import Path
import re
import statistics
import sys

import yuyin_check as probe
import check_playtest as qa


def require(condition, why):
    if not condition:
        raise ValueError(why)


def timings(rows, gate):
    require(len(rows)==220 and all(math.isfinite(x) and x>0 for x in rows), "Bad frame times")
    # The first interval after the measured teleport appears at CSV frame 122.
    # Exclude startup from the post-crossing peaks, but keep its cost visible.
    start=122 if gate else 0
    view=rows[start:]
    late=view[21:]
    return (sum(rows[:start]), view[0], max(view[1:21]), sum(view[:21]), max(late),
            statistics.median(late), sum(rows), max(rows))


def check(base,name,gate):
    log=(base/(name+'.log')).read_text(errors='replace')
    mode=1 if name.startswith("Old") else 2
    require(re.findall(r'r\.AsyncPipelineCompile = "(\d+)"',log)==[str(mode)],"Pipeline mode mismatch")
    require("LogExit: Exiting." in log and not re.search(
        r'JC_FAIL|: Error:|Fatal error:|Ensure condition failed|Failed to compile Material',log),name)
    require("JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=14600 ao=68" in log,"Different lighting")
    probe.check_water(log)
    probe.verify_surfaces(log)
    user_dir=None if gate else Path("Saved")/base.parent.name/base.name/("User_"+name)
    capture=probe.read_capture(log,user_dir=user_dir)
    columns,frames=capture
    if gate:
        probe.entry(log,True,stairs=True)
        probe.render_frames(log,base,name,loading=True,capture=capture)
        require(re.search(r'\[\s*122\]LogTemp: Display: JC_ENTRY tick=0 ',log),"Misaligned transition")
    else:
        require('JC_APPROACH ready=1 visit=0' in log and 'JC_BENCH ' not in log and
                'JC_ENTRY ' not in log and f'-UserDir={user_dir}' in log,"Not an isolated menu")
        qa.inspect_garden(name,log,('walk',),jiebai=True)
        qa.inspect_xingying(name,log,yeying=True)
        qa.inspect_grass(name,log,puying=True,yeju=True,rongtai=True,pusui=True)
    fields=['FrameTime','GameThreadTime','RenderThreadTime','GPUTime','View/PosX']
    indices=[columns.index(c) for c in fields]
    values=[[float(row[i]) for i in indices] for row in frames]
    result=timings([v[0] for v in values],gate)
    require(all(v[-1]<-28000 for v in values[(122 if gate else 0):]),"Camera left the gate")
    with (base/(name+'.window.csv')).open('w',newline='') as stream:
        out=csv.writer(stream)
        out.writerow(fields)
        out.writerows(values)
    return result


if __name__=='__main__':
    kind,label=sys.argv[1:]
    require(kind in ('gate','menu') and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,60}',label),"Unknown run")
    base=Path(__file__).resolve().parents[1]/'Saved/Fenjin'/label
    print('sample prior first peak1-20 sum0-20 later_peak later_median total worst (ms)')
    for name in ('Old01','Court01','Court02','Old02'):
        print(name,*[round(x,2) for x in check(base,name,kind=='gate')])

"""Compare Mac -game launch profiles using complete isolated menu captures."""
import csv
from pathlib import Path
import re
import sys

from fenjin_check import check, require


def verify_profile(log, profile, *, port=8609):
    require(profile in ('Full','Sync','Play'),"Unknown launch profile")
    cmd=re.findall(r'LogInit: Command Line: (.*)',log)
    require(len(cmd)==1,"Missing launch arguments")
    words=cmd[0].split()
    require(('-DisablePython' in words)==(profile!='Full'),"Unexpected Python option")
    options=[word for word in words if word.lower().startswith('-assetgathersync')]
    require(options==(['-AssetGatherSync=false'] if profile=='Play' else []),"Unexpected asset scan mode")
    require(re.search(rf'Starting MCP server on port {port}\b', log),"Missing MCP listener")
    require("LogAssetRegistry: Completed OnFilesLoaded.Broadcast:" in log,"Incomplete asset scan")
    require("threading support is disabled" not in log,"Scan fell back to synchronous mode")
    skipped="Python disabled via command-line flag '-DisablePython'" in log
    scripts="LogPython: Display: Running start-up script" in log
    require(skipped==(profile!='Full') and scripts==(profile=='Full'),"Python startup mode mismatch")


def report(base,name):
    log=(base/(name+'.log')).read_text(errors='replace')
    verify_profile(log,name[:-2])
    # Same pipeline setting, walk geometry, nine pools and camera across all runs.
    _,startup,peak,total,late,median,full,_=check(base,name,False)
    with (base/(name+'.window.csv')).open(newline='') as stream:
        rows=list(csv.DictReader(stream))
    # Frame zero can precede possession. Reject traces of the old follow view.
    require(all(abs(float(r['View/PosX'])+30620)<.1 for r in rows[2:]),"Incorrect journey camera")
    frames=[float(r['FrameTime']) for r in rows]
    return startup,frames[1],peak,total-startup,total,late,median,full


if __name__=='__main__':
    label,=sys.argv[1:]
    require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,60}',label),"Expected a study label")
    base=Path(__file__).resolve().parents[1]/'Saved/Chujian'/label
    print('sample initial frame1 peak1-20 sum1-20 sum0-20 peak21-219 median21-219 total (ms)')
    for sample in ('Full01','Sync01','Play01','Play02','Sync02','Full02'):
        print(sample,*[round(x,2) for x in report(base,sample)])

"""Replay the west stairs, three-second timeout and receding water on the deck."""
import argparse
import re
from pathlib import Path
import check_playtest as qa

parser=argparse.ArgumentParser()
version=parser.add_mutually_exclusive_group()
version.add_argument('--qianjie',action='store_true',help='Compare refraction on both sets of stairs')
version.add_argument('--huitan',action='store_true',help='Compare recessed bank, backwash and stair reflection')
args=parser.parse_args()
refract=args.qianjie or args.huitan
series='Huitan' if args.huitan else 'Qianjie' if refract else 'Tabo'
base=Path(__file__).resolve().parents[1]/'Saved'/series
paths=[]
for side in (('before','after') if refract else ('before','pond','after')):
    log=(base/(side+'.log')).read_text(errors='replace')
    active=refract or side!='before'
    sheets=refract or side=='after'
    qa.require(f'JC_TABO_END frames=270 active={int(active)}' in log,side+' 缺少结束标记')
    qa.require('JC_LIGHT region=court sun=9.05 yaw=34.0 csm=13800 ao=68' in log,side+' 日照异常')
    qa.require(not any(s in log for s in ('JC_FAIL',': Error:','Fatal error:','Failed to compile Material')),side+' 运行报错')
    qa.inspect_bank(log,huitan=args.huitan and side=="after")
    qa.inspect_stairs(side,log,enabled=sheets)
    qa.inspect_qianjie(side,log,enabled=(args.qianjie and side=='after') or (args.huitan and side=='before'))
    shallow=re.findall(r'JC_TABO slot=[123] warning=1 wet=0 tide=125.00 x=(-[\d.]+)',log)
    contacts=[float(x) for x in shallow if -3250<float(x)<=-3000]
    qa.require(len(contacts)==(2 if sheets else 0), side+' 浅水步痕异常')
    qa.inspect_wake(side,log,rendered=active)
    qa.inspect_grove(side,log)
    qa.inspect_court_shadows(side,log)
    rows=re.findall(r'JC_TABO_VIEW frame=(\d+) x=([-\d.]+) z=([-\d.]+) warning=(\d) wet=([\d.]+) drain=([\d.]+)',log)
    qa.require([int(r[0]) for r in rows]==list(range(270)),side+' 时间轴不连续')
    cameras=re.findall(r'JC_ART_CAMERA eye=([^\r\n]+)',log)
    qa.require(len(cameras)==2,side+' 机位数量异常')
    if refract:
        qa.require('X=-2600.000 Y=-307.000 Z=418.000' in cameras[0] and
                   'X=2660.000 Y=375.000 Z=452.000' in cameras[1],side+' 东西两处机位异常')
    paths.append((rows,cameras))
    warned=[int(r[0]) for r in rows if int(r[3])]
    qa.require(len(warned)>=12 and all(float(rows[i][4])==0 and float(rows[i][1])<=-3000
               for i in warned),side+' 岸上预警提前计时或缺失')
    first=next(i for i,r in enumerate(rows) if float(r[4])>0)
    qa.require(warned[-1]==first-1 and -3000<float(rows[first][1])<-2950,side+' 台阶预警中断')
    qa.require(float(rows[first+89][4])==3 and float(rows[first+90][1])<-4000 and
               float(rows[first+90][4])==0,side+' 三秒边界异常')
    qa.require(log.count('JC_RETURN phase=0')==1 and log.count('JC_DRAINED')==1,side+' 返回或开闸异常')
    for _,x,z,warn,wet,drain in rows[153:]:
        t=float(drain)/3.5
        level=125.-955.*t*t*(3.-2.*t)
        qa.require((float(z)-85.<level)==(float(wet)>0) and float(x)>-3000,side+' 水线和浸水状态不一致')
    qa.require(float(rows[-1][-1])==3.5 and float(rows[-1][-2])==0,side+' 退水未完成')
    qa.PROOF=base/side
    start=(qa.PROOF/'started').stat().st_mtime_ns
    hashes={qa.inspect_frame(f'{series}_{i:04d}',start,(1280,800)) for i in range(270)}
    qa.require(len(hashes)==270,side+' 重复帧')
    print(side,'warning',warned[0],warned[-1],'wet',first,'rescue',first+90)
qa.require(all(p==paths[0] for p in paths[1:]),'各次录制的机位、位置、警告或水位不一致')
print(f'{series}: 270 matched frames, warning, landing, rescue, falling tide')

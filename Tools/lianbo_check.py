"""Check the local gate reflection against the real pond and portal states."""
import re
import argparse
from pathlib import Path
import check_playtest as qa

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--shoulan', action='store_true')
deferred=parser.parse_args().shoulan
series='Shoulan' if deferred else 'Lianbo'
base=Path(__file__).resolve().parents[1]/'Saved'/series
records=[]
for side in ('before','after'):
    log=(base/(side+'.log')).read_text(errors='replace')
    qa.require(f'JC_{series.upper()}_END frames=270' in log and 'LogExit: Exiting.' in log,side+' 缺结束标记')
    qa.require(not any(tag in log for tag in ('JC_FAIL','Fatal error:',': Error:','Failed to compile Material')),
               side+' 引擎报告错误')
    qa.require('JC_READY 13 linked pieces' in log and
               'JC_LIGHT region=court sun=9.05 yaw=34.0 csm=13800 ao=68' in log,side+' 机关或日照异常')
    qa.inspect_fengsui(side,log)
    qa.inspect_garden(side,log,('court',),taijing=True)
    qa.inspect_yindeng(side,log)
    qa.inspect_fenting(side,log)
    qa.inspect_zhijin(side,log,hud=[])
    qa.inspect_yurun(side,log)
    qa.inspect_zemai(side,log)
    qa.inspect_baijie(side,log)
    qa.inspect_tingpu(side,log)
    qa.inspect_yingui(side,log)
    qa.inspect_shixi(side,log)
    qa.inspect_chulan(side,log)
    has_film=deferred or side=='after'
    qa.inspect_lianbo(side,log,enabled=has_film,deferred=deferred and side=='after')
    qa.inspect_grove(side,log)
    qa.inspect_court_shadows(side,log)
    qa.inspect_bank(log,huitan=True)
    qa.inspect_stairs(side,log)
    views=re.findall(r'JC_ART_CAMERA eye=([^\r\n]+)',log)
    qa.require(views==['X=2060.000 Y=1680.000 Z=-390.000 target=X=1660.000 Y=2130.000 Z=-640.000 fov=61.0',
                       'X=1675.000 Y=1345.000 Z=235.000 target=X=1450.000 Y=2210.000 Z=-450.000 fov=58.0'],
               side+' 灯座或退水机位异常')
    rows=re.findall(r'JC_CHULAN_VIEW frame=(\d+) tide=([-\d.]+) gate=(\d) lights=(\d) '
                    r'camera=(\d) open=(\d) mark=(\d)',log)
    qa.require(len(rows)==270 and log.count('JC_DRAINED')==1,side+' 复拍缺帧或退水异常')
    film=re.findall(r'JC_LIANBO_VIEW frame=(\d+) active=(\d) z=([-\d.]+) yaw=([-\d.]+)',log)
    qa.require(len(film)==270,side+' 缺反射采样')
    poses=[]
    for i,(at,tide,gate,lights,camera,opened,marker) in enumerate(rows):
        t=min(1,(i-180+24)/105) if i>=180 else (.72 if i>=90 else .61)
        expected=125-955*t*t*(3-2*t)
        # Use completion of the actual gameplay action, not a rounded tide.
        unlocked=log.index('JC_DRAINED')<log.index(f'JC_CHULAN_VIEW frame={i} ')
        visible=expected<=-214.13
        lit=int(expected<-562)+2*int(expected<-594)
        qa.require(int(at)==i and abs(float(tide)-expected)<.02,f'{side} 水位异常 {i}')
        qa.require(int(gate)==visible and int(lights)==lit and int(opened)==int(marker)==unlocked
                   and int(camera)==unlocked,f'{side} 门楼、灯光或通行状态异常 {i}')
        frame,active,z,yaw=film[i]
        enabled=has_film and -700<expected<-219
        height=expected+.75 if has_film else -9999.
        f=min(i/89,1.)
        angle=78+24*f*f*(3-2*f)
        qa.require(int(frame)==i and int(active)==enabled and abs(float(z)-height)<.025
                   and abs(float(yaw)-angle)<.01,f'{side} 倒影、水位或观察角异常 {i}')
        poses.append((tide,opened,marker,yaw))
    qa.require(poses[260][1]=='0' and poses[263][1]=='1',side+' 退水完成时机异常')
    records.append((views,poses))
    qa.PROOF=base/side
    start=(qa.PROOF/'started').stat().st_mtime_ns
    frames={qa.inspect_frame(f'{series}_{i:04d}',start,(1280,800)) for i in range(270)}
    qa.require(len(frames)==270,side+' 画面重复')
    print(side,'270 frames, water, reflection, lamps, camera and unlock')
qa.require(records[0]==records[1],'两组机位或水位不同')

"""Check the real winch drain and the separate gate, lamp and marker states."""
import re
from pathlib import Path
import check_playtest as qa

base=Path(__file__).resolve().parents[1]/'Saved/Chulan'
records=[]
for side in ('before','after'):
    log=(base/(side+'.log')).read_text(errors='replace')
    qa.require('JC_CHULAN_END frames=270' in log and 'LogExit: Exiting.' in log,side+' 缺结束标记')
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
    qa.inspect_chulan(side,log,enabled=side=='after')
    qa.inspect_grove(side,log)
    qa.inspect_court_shadows(side,log)
    qa.inspect_bank(log,huitan=True)
    qa.inspect_stairs(side,log)
    views=re.findall(r'JC_ART_CAMERA eye=([^\r\n]+)',log)
    qa.require(views==['X=1880.000 Y=1840.000 Z=-91.000 target=X=1450.000 Y=2225.000 Z=-315.000 fov=64.0',
                       'X=1675.000 Y=1345.000 Z=235.000 target=X=1450.000 Y=2210.000 Z=-450.000 fov=58.0'],
               side+' 瓦顶或退水机位异常')
    rows=re.findall(r'JC_CHULAN_VIEW frame=(\d+) tide=([-\d.]+) gate=(\d) lights=(\d) '
                    r'camera=(\d) open=(\d) mark=(\d)',log)
    qa.require(len(rows)==270 and log.count('JC_DRAINED')==1,side+' 复拍缺帧或退水异常')
    poses=[]
    for i,(at,tide,gate,lights,camera,opened,marker) in enumerate(rows):
        t=min(1,(i-180+24)/105) if i>=180 else 1.
        expected=125-955*t*t*(3-2*t)
        # Use completion of the actual gameplay action, not a rounded tide.
        unlocked=i<180 or log.index('JC_DRAINED')<log.index(f'JC_CHULAN_VIEW frame={i} ')
        visible=expected<=-214.13 if side=='after' else unlocked
        lit=int(expected<-562)+2*int(expected<-594) if side=='after' else 0
        qa.require(int(at)==i and abs(float(tide)-expected)<.02,f'{side} 水位异常 {i}')
        qa.require(int(gate)==visible and int(lights)==lit and int(opened)==int(marker)==unlocked
                   and int(camera)==(unlocked or side=='before'),f'{side} 门楼、灯光或通行状态异常 {i}')
        poses.append((tide,opened,marker))
    qa.require(poses[260][1]=='0' and poses[263][1]=='1',side+' 退水完成时机异常')
    records.append((views,poses))
    qa.PROOF=base/side
    start=(qa.PROOF/'started').stat().st_mtime_ns
    frames={qa.inspect_frame(f'Chulan_{i:04d}',start,(1280,800)) for i in range(270)}
    qa.require(len(frames)==270,side+' 画面重复')
    print(side,'270 frames, gate emergence, lamps, camera and unlock')
qa.require(records[0]==records[1],'两组机位或水位不同')

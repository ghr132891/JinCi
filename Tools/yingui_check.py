"""Check the side gate, two E presses and the walk back onto the bridge."""
import re
from pathlib import Path
import check_playtest as qa

base=Path(__file__).resolve().parents[1]/'Saved/Yingui'
records=[]
for side in ('before','after'):
    log=(base/(side+'.log')).read_text(errors='replace')
    qa.require('JC_YINGUI_END frames=270' in log and 'LogExit: Exiting.' in log,side+' 缺结束标记')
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
    qa.inspect_yingui(side,log,enabled=side=='after')
    qa.inspect_grove(side,log)
    qa.inspect_court_shadows(side,log)
    qa.inspect_bank(log,huitan=True)
    qa.inspect_stairs(side,log)
    views=re.findall(r'JC_ART_CAMERA eye=([^\r\n]+)',log)
    qa.require(views==['X=1900.000 Y=1560.000 Z=-433.000 target=X=1380.000 Y=2190.000 Z=-537.000 fov=67.0'],side+' 侧洞机位异常')
    uses=re.findall(r'JC_YINGUI_USE step=(\d+) floor=(\d) enter=(\d) leave=(\d)',log)
    qa.require(uses==[('9','0','1','0'),('49','1','0','1')],side+' E 键或交互目标异常')
    qa.require(re.findall(r'JC_PASSAGE (\d) -> (\d)',log)==[('0','1'),('1','0')],side+' 通行顺序异常')
    route=re.findall(r'JC_YINGUI_ROUTE step=(\d+) floor=(\d) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) '
                     r'grounded=(\d) enter=(\d) leave=(\d)',log)
    landing=1450 if side=='after' else 1445
    qa.require([int(row[0]) for row in route]==[24,44,74,177,249,314],side+' 路线采样不完整')
    for step,floor,x,y,z,ground,enter,leave in route:
        x,y,z=map(float,(x,y,z))
        expected_enter=step=='314' and side=='after'
        qa.require(floor==str(int(step in ('24','44'))) and (ground=='1' or step=='249')
                   and enter==str(int(expected_enter)) and leave==str(int(step=='44')),
                   side+' 落地或交互状态异常 '+step)
        if step=='74':
            qa.require(abs(x-landing)<1 and abs(y-1890)<1 and abs(z+608)<2,side+' 侧洞回程落点异常')
        if step=='177':
            qa.require(abs(x-landing)<1 and abs(y)<140 and 90<z<95,side+' 未回到桥面')
        if step=='249':
            qa.require(abs(x-landing)<1 and 850<y<1250 and -420<z<-100,side+' 下行未经过白阶中段')
        if step=='314':
            # Stop on the approach side, inside the aligned prompt volume.
            qa.require(abs(x-landing)<1 and y<=2130 and abs(z+608)<2 and
                       (x-1450)**2+(y-2130)**2+(z+610)**2 < 174**2,
                       side+' 未沿中线走进侧洞交互区')
            if side=='before':
                qa.require((x-1240)**2+(y-1890)**2+(z+610)**2 >= 194**2,side+' 原侧洞位置异常')
    rows=re.findall(r'JC_YINGUI_VIEW frame=(\d+) shot=(\d) floor=(\d) x=([-\d.]+) y=([-\d.]+) '
                    r'z=([-\d.]+) yaw=([-\d.]+)',log)
    qa.require(len(rows)==270,side+' 复拍缺帧')
    for i,(at,shot,floor,x,y,z,yaw) in enumerate(rows):
        f=(i%90)/89
        angle=78+24*f*f*(3-2*f) if i<90 else 90 if i<180 else -90
        qa.require(int(at)==i and int(shot)==i//90 and floor=='0' and abs(float(yaw)-angle)<.01,
                   f'{side} 机位或楼层异常 {i}')
        if i>=180:
            qa.require(abs(float(x)-landing)<1 and float(y)<=float(rows[max(i-1,180)][4])+.1,
                       f'{side} 回桥偏离中线或倒退 {i}')
    records.append((views,rows[:180]))
    qa.PROOF=base/side
    start=(qa.PROOF/'started').stat().st_mtime_ns
    frames={qa.inspect_frame(f'Yingui_{i:04d}',start,(1280,800)) for i in range(270)}
    qa.require(len(frames)==270,side+' 画面重复')
    print(side,'270 frames, both E prompts and both directions on the stairs')
qa.require(records[0]==records[1],'两组前两镜机位不同')

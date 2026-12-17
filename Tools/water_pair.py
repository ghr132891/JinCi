"""Paired captures from the same material slot and camera in a single UE session."""
import csv
import math
import re
import sys
from pathlib import Path
from statistics import fmean, median

from frame_report import WARMUP, read_view, view_drift

ORDER = (0, 1, 1, 0, 1, 0, 0, 1)
FIELDS = ('FrameTime', 'GPUTime', 'GameThreadTime', 'RenderThreadTime')


def verify_switches(text):
    match = re.search(r'LogInit: Command Line: (.*)', text)
    assert match, 'Missing UE command line'
    command = match[1].split()
    shadows = '-JinCiShadowPair' in command
    track = '-JinCiTrackPair' in command
    canopy = '-JinCiCanopyPair' in command
    paper = '-JinCiPaperPair' in command
    roof = '-JinCiRoofPair' in command
    mirror = '-JinCiMirrorPair' in command
    bed = '-JinCiBedPair' in command
    bank = '-JinCiBankPair' in command
    xilan = '-JinCiXilanPair' in command
    trimmed = '-JinCiYinlinPair' in command
    assert not trimmed or ('-JinCiOldYinlin' not in command and '-JinCiDongbaiPair' not in command)
    east = trimmed or '-JinCiDongbaiPair' in command
    assert not east or '-JinCiOldDongbai' not in command
    wind = '-JinCiQingwuPair' in command
    assert not wind or '-JinCiOldQingwu' not in command
    crest = '-JinCiWangchiPair' in command
    assert not crest or '-JinCiOldWangchi' not in command
    vines = '-JinCiChuimanPair' in command
    assert not vines or (xilan and '-JinCiOldChuiman' not in command)
    assert not xilan or '-JinCiOldXilan' not in command
    margin = xilan or (bank and '-JinCiTaitingBench' in command)
    genpan = '-JinCiGenpanPair' in command
    xiye = '-JinCiXiyePair' in command
    zhiya = '-JinCiZhiyaPair' in command
    assert not zhiya or (xiye and '-JinCiOldZhiya' not in command)
    assert not xiye or (genpan and '-JinCiOldXiye' not in command)
    yunbai = '-JinCiYunbaiPair' in command
    assert not yunbai or '-JinCiOldYunbai' not in command
    west = '-JinCiWestPair' in command
    assert not genpan or '-JinCiOldGenpan' not in command
    cezhi = '-JinCiCezhiPair' in command
    assert not cezhi or (west and '-JinCiOldCezhi' not in command)
    assert sum((east, wind, crest, xilan, yunbai, genpan, west, bank, bed, mirror, shadows, canopy, paper, roof, '-JinCiWaterPair' in command)) == 1
    assert track == ('JC_TRACK paper frames=100' in text) and (not track or shadows or canopy or paper or roof)
    assert all(k in command for k in ('-ResX=1920','-ResY=1080','-novsync'))
    frame_only = '-JinCiFrameOnly' in command
    assert (not frame_only or bed or bank or west or genpan or yunbai or xilan or crest or wind or east) and ('-csvGpuStats' in command) != frame_only
    assert 't.MaxFPS 0' in text
    if wind or east:
        if east:
            visible=re.findall(r'JC_WEST_PAIR whole=(\d+) sectors=(\d+) shadows=(\d+)',text)
            assert visible==[(str(2*(1-m)),str(2*m),'6') for m in ORDER],visible
        assert 'JC_BENCH point=court pitch=-10 yaw=0 input=0 save=0' in text
        assert 'JC_CREST_PAIR ' not in text
    elif crest:
        assert 'JC_BENCH point=court pitch=-10 yaw=0 input=0 save=0' in text
        visible=re.findall(r'JC_CREST_PAIR full=(\d) high=(\d) near=(\d) ready=(\d)',text)
        assert visible==[(str(1-m),str(m),'0','1') for m in ORDER],visible
    elif genpan:
        if xiye:
            point='zhiya' if zhiya else 'xiye'
            assert f'JC_BENCH point={point} input=0 save=0' in text
            assert ('JC_ART_CAMERA eye=X=-4090.000 Y=-4300.000 Z=246.000 '
                    'target=X=-4340.000 Y=-4515.000 Z=238.000 fov=41.0') in text
        else:
            assert 'JC_BENCH point=genpan input=0 save=0' in text
            assert ('JC_ART_CAMERA eye=X=-4070.000 Y=-4120.000 Z=267.000 '
                    'target=X=-4358.000 Y=-4435.000 Z=177.000 fov=52.0') in text
        visible=re.findall(r'JC_WEST_PAIR whole=(\d+) sectors=(\d+) shadows=(\d+)',text)
        assert visible==[(str(3*(1-m)),str(3*m),'6') for m in ORDER],visible
    elif west or yunbai:
        if yunbai:
            assert 'JC_BENCH point=yunbai input=0 save=0' in text
            assert ('JC_ART_CAMERA eye=X=-5350.000 Y=-3400.000 Z=964.000 '
                    'target=X=-7090.000 Y=-3550.000 Z=1360.000 fov=65.0') in text
        elif cezhi:
            assert 'JC_BENCH point=cezhi input=0 save=0' in text
            # The 48-degree fork shot starts in near range. RefreshPond
            # only logs a transition if the initial near state changes.
            assert 'JC_CHENGTING bank=SM_ChengtingBank lilies=SM_ChengtingLilies shared_wet=1' in text
            assert not re.search(r'JC_CHENGTING_RANGE (?:bank=1|bank=0 pads=1)',text)
            assert ('JC_ART_CAMERA eye=X=-3840.000 Y=-1780.000 Z=868.000 '
                    'target=X=-4140.000 Y=-2402.000 Z=1080.000 fov=48.0') in text
        else:
            assert 'JC_BENCH point=court pitch=-10 yaw=0 input=0 save=0' in text
        visible=re.findall(r'JC_WEST_PAIR whole=(\d+) sectors=(\d+) shadows=(\d+)',text)
        assert visible==[(str(2*(1-m)),str((2 if cezhi or yunbai else 6)*m),'6') for m in ORDER],visible
    elif margin:
        if xilan: assert 'JC_BENCH point=xilan input=0 save=0' in text
        assert '-JinCiZesuiBench' not in command
        assert ('JC_ART_CAMERA eye=X=-2370.000 Y=-2625.000 Z=213.500 '
                'target=X=-2046.000 Y=-2950.000 Z=171.000 fov=56.0') in text
    elif bed or bank:
        assert '-JinCiZesuiBench' in command and '-JinCiTingpuBench' in command
        assert ('JC_ART_CAMERA eye=X=1925.000 Y=-1792.000 Z=-650.000 '
                'target=X=1713.000 Y=-1582.000 Z=-671.000 fov=60.0') in text
    elif mirror:
        assert '-JinCiLianboBench' in command
        assert ('JC_ART_CAMERA eye=X=2060.000 Y=1680.000 Z=-390.000 '
                'target=X=1660.000 Y=2130.000 Z=-640.000 fov=61.0') in text
    elif not track:
        assert ('JC_ART_CAMERA eye=X=-20125.000 Y=-244.000 Z=3710.000 '
                'target=X=-19785.000 Y=15.000 Z=3613.000 fov=65.0') in text
    switches = re.findall(r'JC_WATER_PAIR block=(\d+) mode=(\d+) bound=1 material=(\S+)',text)
    assert [(int(i),int(m)) for i,m,_ in switches] == list(enumerate(ORDER))
    if bank:
        visible=re.findall(r'JC_BANK_PAIR whole=(\d+) shown=(\d+) far=(\d+)',text)
        assert visible==[(str(1-m),str(8*m),'0') for m in ORDER],visible
        assert len({name for _,_,name in switches})==1
    if vines:
        visible=re.findall(r'JC_VINE_PAIR old=(\d+) new=(\d+) far=(\d+)',text)
        assert visible==[(str(8*(1-m)),str(8*m),'0') for m in ORDER],visible
        assert len({name for _,_,name in switches})==1
    if crest: assert len({name for _,_,name in switches})==1
    for _,mode,name in switches:
        if genpan:
            assert name=='M_Limestone'
        elif west or yunbai or east:
            assert name=='M_Bark'
        elif wind:
            assert name==('M_QingwuPool' if int(mode) else 'M_XilanPool')
        elif vines or crest:
            assert name.startswith('MID_M_TaitingStone_')
        elif xilan:
            assert name==('M_XilanPool' if int(mode) else 'M_HuitanPool')
        elif bank:
            assert name.startswith('MID_M_TaitingStone_')
        elif bed:
            assert name.startswith('MID_M_QianhenBed_' if int(mode) else 'MID_M_ZemaiBed_')
        elif mirror:
            assert name == ('M_Shoulan' if int(mode) else 'M_Lianbo')
        elif paper or roof:
            assert name.startswith('MID_M_YinglingWater_' if roof or int(mode) else 'MID_M_JianboWater_')
        elif shadows or canopy or int(mode):
            assert name.startswith('MID_M_JianboWater_')
        else:
            assert name=='M_Spring'
    # An adjacent pair with the same mode deliberately retains its previous state.
    changes = re.findall(r'JC_LIANJING trim=(\d+) casts=(\d+) total=40 changed=\d+ reset=(\d+)',text)
    for trimmed, count, _ in changes:
        assert (0 < int(count) < 40) if trimmed == '1' else (int(count) == 40)
    if paper or roof:
        assert changes and all(t == '1' for t, _, _ in changes)
        assert 'JC_YUANCUI enabled=1' in text and 'JC_YUANCUI enabled=0' not in text
        from check_playtest import inspect_paper_motion
        inspect_paper_motion('paired', text)
        if roof:
            assert re.findall(r'JC_YANYING groups=(\d+) instances=(\d+)', text) == [('2', '9')]
            blocks = text.split('JC_WATER_PAIR ')[1:]
            assert len(blocks) == len(ORDER)
            active = None
            for mode, block in zip(ORDER, blocks):
                for state, sources in re.findall(r'JC_ROOF_PAIR proxy=(\d+) sources=(\d+)', block):
                    active = int(state)
                    assert active == mode and sources == '2'
                assert active == mode
    elif canopy:
        assert changes and all(t == '1' for t, _, _ in changes)
        blocks = text.split('JC_WATER_PAIR ')[1:]
        assert len(blocks) == len(ORDER)
        active = None
        for mode, block in zip(ORDER, blocks):
            rows = re.findall(r'JC_YUANCUI enabled=(\d+) far=(\d+) beds=(\d+) saved=(\d+)', block)
            for enabled, far, beds, saved in rows:
                active = int(enabled)
                assert active == mode and beds == '9'
                if mode:
                    assert 0 < int(far) <= 9 and int(saved) % 4480 == 0
                    assert int(far) <= int(saved) // 4480 <= 13
                else:
                    assert far == saved == '0'
            assert active == mode
    elif shadows:
        assert changes and len(text.split("JC_WATER_PAIR ")) == len(ORDER) + 1
        # Check the state at the end of each block, including consecutive
        # blocks with no new toggle. Warm-up can reset more than once.
        active=None
        for mode,block in zip(ORDER,text.split('JC_WATER_PAIR ')[1:]):
            new_states=re.findall(r'JC_LIANJING trim=([01]) ',block)
            if new_states:
                assert set(new_states)=={str(mode)}
                active=int(new_states[-1])
            assert active==mode
    else:
        assert all(t == '0' for t, _, _ in changes)
    return track


def verify_crown(text):
    match=re.search(r'LogInit: Command Line: (.*)',text)
    assert match
    cmd=match[1].split()
    assert all(k in cmd for k in ('-JinCiQuantingBench','-JinCiQiuzhiBench','-JinCiXingmuPair','-JinCiBench'))
    assert ('-JinCiFrameOnly' in cmd)!=('-csvGpuStats' in cmd)
    assert not any(k.startswith('-JinCiOld') or (k.endswith('Pair') and k!='-JinCiXingmuPair') for k in cmd)
    modes=re.findall(r'JC_WATER_PAIR block=(\d+) mode=(\d) bound=(\d) material=(\w+)',text)
    assert len(modes)==8
    assert modes==[(str(i),str(mode),'1',modes[0][-1]) for i,mode in enumerate(ORDER)],modes
    bound=re.findall(r'JC_XINGMU_PAIR block=(\d+) material=(\w+) bound=(\d+) far=(\d+)',text)
    assert bound==[(str(i),'M_XingmuGrove' if mode else 'M_LintingGrove','20','6')
                   for i,mode in enumerate(ORDER)],bound


def verify_tiles(text):
    match=re.search(r'LogInit: Command Line: (.*)',text)
    assert match
    cmd=match[1].split()
    assert all(k in cmd for k in ('-JinCiQuantingBench','-JinCiTingwaBench','-JinCiTingwaPair','-JinCiBench'))
    assert ('-JinCiFrameOnly' in cmd)!=('-csvGpuStats' in cmd)
    aged='-JinCiTongqinBench' in cmd
    assert not any((k.startswith('-JinCiOld') and k!=('-JinCiOldXingshao' if aged else '-JinCiOldTongqin')) or
                   (k.endswith('Pair') and k!='-JinCiTingwaPair') for k in cmd)
    modes=re.findall(r'JC_WATER_PAIR block=(\d+) mode=(\d) bound=(\d)',text)
    visible=re.findall(r'JC_TINGWA_PAIR plain=(\d+) detailed=(\d+)',text)
    assert modes==[(str(i),str(mode),'1') for i,mode in enumerate(ORDER)],modes
    count='20' if aged else '60'
    assert visible==[('0','20') if mode else (count,'0') for mode in ORDER],visible
    return aged


def load(path):
    text = path.with_suffix('.log').read_text(errors='replace')
    mirror = '-JinCiMirrorPair' in text
    bed = '-JinCiBedPair' in text
    bank = '-JinCiBankPair' in text
    xilan = '-JinCiXilanPair' in text
    margin = xilan or (bank and '-JinCiTaitingBench' in text)
    west = '-JinCiWestPair' in text
    cezhi = '-JinCiCezhiPair' in text
    genpan = '-JinCiGenpanPair' in text
    xiye = '-JinCiXiyePair' in text
    yunbai = '-JinCiYunbaiPair' in text
    crest = '-JinCiWangchiPair' in text
    wind = '-JinCiQingwuPair' in text
    trimmed = '-JinCiYinlinPair' in text
    east = trimmed or '-JinCiDongbaiPair' in text
    tiles='-JinCiTingwaPair' in text
    crown='-JinCiXingmuPair' in text
    if crown:
        from check_playtest import inspect_garden,inspect_range,inspect_xingying
        verify_crown(text)
        inspect_garden('paired',text,('walk',),anpu=True)
        inspect_range('paired',text)
        inspect_xingying('paired',text,anpu=True)
        assert 'JC_BENCH point=springs input=0 save=0' in text
        assert 'JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=14600 ao=68' in text
        assert 'JC_LIANJING trim=1 casts=16 total=40' in text
        assert 'JC_ART_CAMERA eye=X=-15759.000 Y=5510.000 Z=3841.000 target=X=-15058.000 Y=4740.000 Z=4047.000 fov=60.0' in text
    elif tiles:
        from check_playtest import inspect_tingwa,inspect_garden,inspect_range
        aged=verify_tiles(text)
        inspect_tingwa('paired',text,tongqin=aged)
        inspect_range('paired',text)
        inspect_garden('paired',text,('walk',),yeju=True,baishao=True,rongtai=True)
        assert 'JC_BENCH point=springs input=0 save=0' in text
        assert 'JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=14600 ao=68' in text
        assert 'JC_ART_CAMERA eye=X=-16308.000 Y=5600.000 Z=3784.000 target=X=-16100.000 Y=5900.000 Z=3604.000 fov=58.0' in text
    elif crest or wind or east:
        from check_playtest import inspect_bank,inspect_stairs,inspect_court_shadows
        if east:
            from check_playtest import inspect_grove,inspect_outer_crowns
            inspect_grove('court',text)
            inspect_outer_crowns('court',text,True,east=True,yinlin=trimmed)
            if trimmed:
                states=re.findall(r'JC_YINLIN_RANGE visible=(\d) hide=(\d) low=(\d)',text)
                assert states and states[-1]==('1','1','0'),states
        inspect_bank(text,huitan=True,split=True,xilan=True,chuiman=True,wangchi=True,qingwu=wind or east)
        inspect_stairs('wangchi',text)
        inspect_court_shadows('wangchi',text)
        assert 'JC_LIGHT region=court sun=9.05 yaw=34.0 csm=13800 ao=68' in text
        assert 'JC_CHENGTING_RANGE bank=1 pads=1' in text
    elif west or genpan or yunbai:
        from check_playtest import inspect_bank,inspect_west,inspect_grove,inspect_fenting,inspect_outer_crowns
        inspect_outer_crowns('court',text,yunbai)
        inspect_fenting('court',text,genpan=genpan,xiye=xiye,zhiya=yunbai or '-JinCiZhiyaPair' in text)
        inspect_west('court',text,cezhi=cezhi or genpan or yunbai)
        inspect_grove('court',text)
        inspect_bank(text,huitan=True,split=True)
        assert 'JC_LIGHT region=court sun=9.05 yaw=34.0 csm=13800 ao=68' in text
        if genpan:
            assert 'JC_CHENGTING_RANGE bank=0 pads=1' in text
        elif not cezhi:
            assert 'JC_CHENGTING_RANGE bank=1 pads=1' in text
    elif xilan:
        from check_playtest import inspect_bank,inspect_stairs
        inspect_bank(text,huitan=True,split=True,xilan=True,chuiman='-JinCiChuimanPair' in text)
        inspect_stairs('xilan',text)
        assert 'JC_LIGHT region=court sun=9.05 yaw=34.0 csm=13800 ao=68' in text
        assert not re.search(r'JC_CHENGTING_RANGE (?:bank=1|bank=0 pads=1)',text)
    elif bank:
        from check_playtest import inspect_bank
        inspect_bank(text,huitan=True,split=True)
        assert 'JC_LIGHT region=court sun=9.05 yaw=34.0 csm=13800 ao=68' in text
        assert ('JC_BENCH point=margin input=0 save=0' if margin else
                'JC_BENCH point=bed open=1 input=0 save=0') in text
    elif bed:
        from check_playtest import inspect_zemai, inspect_tingpu
        inspect_zemai('bed',text,contact=True)
        inspect_tingpu('bed',text,ranges=True)
        assert 'JC_BENCH point=bed open=1 input=0 save=0' in text
        assert 'JC_BED_PAIR level=-830.00 control=-830.00' in text
        assert 'JC_LIGHT region=court sun=9.05 yaw=34.0 csm=13800 ao=68' in text
    elif mirror:
        from check_playtest import inspect_lianbo
        inspect_lianbo('paired',text)
        assert 'JC_BENCH point=mirror open=0 input=0 save=0' in text
        assert 'JC_LIGHT region=court sun=9.05 yaw=34.0 csm=13800 ao=68' in text
        assert re.findall(r'JC_LIANBO_SHOW active=(\d) tide=([-\d.]+)',text)==[('1','-647.31')]
    else:
        assert 'JC_BENCH point=springs input=0 save=0' in text
        mat = "M_YinglingWater" if "-JinCiPaperPair" in text or "-JinCiRoofPair" in text else "M_JianboWater"
        assert f'JC_JIANBO material={mat} size=796x1008 collision=0' in text
        assert 'JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=14600 ao=68' in text
    assert 'LogExit: Exiting.' in text and not re.search(r'JC_FAIL|: Error:|Failed to compile Material',text)
    track = False if tiles or crown else verify_switches(text)
    csv.field_size_limit(32*1024*1024)
    with path.open(encoding='utf-8-sig', newline='') as stream:
        header,*rows=csv.reader(stream)
    footer=rows.pop()
    assert footer[:2] == ['[HasHeaderRowAtEnd]','1']
    assert dict(zip(footer[::2],footer[1::2])).get('[csvmaxfilebytesreached]','0') == '0'
    columns=rows.pop()
    assert columns[:len(header)]==header and len(rows)==928
    names=FIELDS+('JinCiWater/Block','JinCiWater/Mode','JinCiWater/Phase')
    if '-JinCiFrameOnly' not in text:
        names+=('GPU/ShadowDepths','GPU/Basepass')
    assert all(columns.count(k)==1 for k in names)
    indices={k:columns.index(k) for k in names}
    markers = [indices['JinCiWater/' + key] for key in ('Block', 'Mode', 'Phase')]
    tagged = [(i, row) for i, row in enumerate(rows)
              if len(row) > max(markers) and float(row[markers[0]]) > 0]
    assert len(tagged) == len(ORDER) * 100, 'Expected eight complete blocks'
    start = tagged[0][0]
    assert start >= WARMUP
    data = [[] for _ in ORDER]
    for n, (index, row) in enumerate(tagged):
        block, phase = divmod(n, 100)
        assert index == start + n, 'Gap in capture'
        assert [float(row[j]) for j in markers] == [block + 1, ORDER[block] + 1, phase]
        # Skip 24 settling frames and the last four near the next switch.
        if 24 <= phase < 96:
            assert all(0 < float(row[indices[k]]) < math.inf for k in FIELDS)
            data[block].append(row)
    # Check pose at each measured phase against all seven other camera passes.
    views = [read_view(columns, rows[:WARMUP] + block) for block in data]
    verify_views(views, track, mirror, bed or bank, margin, west or crest or wind or east, cezhi, genpan, xiye, yunbai,tiles,crown)
    return columns, data


def verify_views(views,track,mirror=False,bed=False,margin=False,west=False,cezhi=False,genpan=False,xiye=False,yunbai=False,tiles=False,crown=False):
    assert len(views) == len(ORDER) and all(len(block) == 72 for block in views)
    for phase, poses in enumerate(zip(*views)):
        assert not view_drift(poses), (phase,view_drift(poses))
        pose=poses[0]
        if crown:
            expected=(-15759.,5510.,3841.)
            assert math.dist(pose[3:6],(.6604,-.7254,.1941))<.001
        elif tiles:
            expected=(-16308.,5600.,3784.)
            assert math.dist(pose[3:6],(.511,.7371,-.4422))<.001
        elif track:
            expected=(-20651.924+8*phase,-49,3863.609)
        elif yunbai:
            expected=(-5350,-3400,964)
        elif genpan:
            expected=(-4090,-4300,246) if xiye else (-4070,-4120,267)
        elif west:
            expected=(-3840,-1780,868) if cezhi else (-4593.9233,84.,673.6093)
        elif margin:
            expected=(-2370,-2625,213.5)
        else:
            expected=(1925,-1792,-650) if bed else (2060,1680,-390) if mirror else (-20125,-244,3710)
        assert math.dist(pose[:3],expected)<0.01, pose
    assert not view_drift([[0, 0, 0]+pose[3:] for pose in views[0]])


def gpu_samples(columns,blocks,*,mirror=False):
    # Metal may omit per-pass timestamps. Discard that phase for all eight
    # blocks for pass means only. Preserve every frame in whole-frame metrics.
    counters=('GPU/ShadowDepths','GPU/Basepass')
    if mirror:
        counters+=('GPU/Translucency',)
    fields=[columns.index(k) for k in counters]
    keep=[]
    for i,rows in enumerate(zip(*blocks)):
        values=[float(r[k]) for r in rows for k in fields]
        assert all(0<=v<math.inf for v in values)
        if min(values)>0:
            keep.append(i)
    if mirror and len(keep)<0.9*len(blocks[0]):
        return None
    assert len(keep)>=0.9*len(blocks[0]), 'Too many missing GPU pass timestamps'
    return [[block[i] for i in keep] for block in blocks]


def report(path):
    cols,blocks = load(path)
    text=path.with_suffix('.log').read_text(errors='replace')
    mirror='-JinCiMirrorPair' in text
    passes=None if '-JinCiFrameOnly' in text else gpu_samples(cols,blocks)
    # Metal can omit translucency timestamps independently of the other
    # passes. Do not thin whole-frame samples or substitute zero for a gap.
    transparency=None
    if mirror:
        if 'GPU/Translucency' in cols:
            transparency=gpu_samples(cols,blocks,mirror=True)
        if transparency is None:
            print('GPU/Translucency unavailable (insufficient matched Metal timestamps)')
    if passes is not None:
        print(path.stem,'GPU pass samples per mode',len(passes[0])*4)
    def stats(key, data):
        pos=cols.index(key)
        return [float(r[pos]) for group in data for r in group]
    def summary(key):
        data=passes if key.startswith("GPU/") else blocks
        if key=='GPU/Translucency':
            data=transparency
        return [fmean(stats(key,[b])) for b in data]
    keys=FIELDS+('GPU/ShadowDepths','GPU/Basepass','GPU/Lights','GPU/Prepass','GPU/SSAO','GPU/Postprocessing')
    if transparency is not None:
        print('Matched translucency samples per mode',len(transparency[0])*4)
        keys+=('GPU/Translucency',)
    print('metric,mode0,mode1,difference,block_means')
    for key in keys:
        if key not in cols or (passes is None and key.startswith("GPU/")): continue
        if key=='RenderThreadTime' and len(set(stats(key,blocks)))==1:
            print('RenderThreadTime unavailable (constant across all phases)')
            continue
        means = summary(key)
        a,b=[fmean(m for m,k in zip(means,ORDER) if k==v) for v in (0,1)]
        print(f'{key},{a:.3f},{b:.3f},{b-a:+.3f},'+' '.join(f'{m:.2f}' for m in means))
    for mode in (0,1):
        rows=[block for block,k in zip(blocks,ORDER) if k==mode]
        times=sorted(stats('FrameTime',rows))
        print('Mode',mode,'samples',len(times),'FPS',round(1000/fmean(times),2),
              'P95',round(times[math.ceil(len(times)*.95)-1],2),
              'median',round(median(times),2),'slow',sum(x>1000/60 for x in times),'max',round(times[-1],2))


if __name__=='__main__':
    if not __debug__ or len(sys.argv)<2:
        sys.exit('Run python3 -B Tools/water_pair.py <capture.csv> [...] with assertions enabled')
    for f in sys.argv[1:]:
        report(Path(f))

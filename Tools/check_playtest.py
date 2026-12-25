"""Read-only UE detail-map checks. --scene covers the nine scene and gameplay processes."""
from pathlib import Path
import hashlib
import sys
import re
import struct
import zlib

ROOT = Path(__file__).resolve().parents[1]
PROOF = ROOT / "Saved" / "DetailProof"
BINARY = ROOT / "Binaries" / "Mac" / "libUnrealEditor-JinCi.dylib"
DETAIL = ROOT / "Content" / "Maps" / "L_JinCi_Detail.umap"
LEGACY_GARDEN = {"walk": (40, 291218), "court": (8, 23132)}
QINGBO_GARDEN = {"walk": (40, 822994), "court": (8, 62932)}
SUHEN_GARDEN = {"walk": (40, 915378), "court": (8, 75156)}
LIANJING_GARDEN = {"walk": (40, 1041522), "court": (8, 75156)}
SHUYING_GARDEN = {"walk": (40, 1080444), "court": (8, 75156)}
YUANCUI_GARDEN = {"walk": (40, 1153244), "court": (8, 75156)}
GARDEN = {"walk": (40, 1173524), "court": (8, 75156)}
QINGLU_GARDEN = {"walk": (40, 1012130), "court": (8, 75156)}
TAIGEN_GARDEN = {"walk": (40, 938658), "court": (8, 75156)}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def inspect_xiyin(name, text):
    # Earlier court recordings predate the joined strip of west bank plants.
    if 'JC_XIYIN ' not in text:
        return 126108
    mark = re.findall(r'JC_XIYIN plants=(\d+) tris=(\d+) east=([-.\d]+) invalid=(\d+)', text)
    require(len(mark) == text.count('JC_XIYIN ') == 1 and
            not any(old in text for old in ('-JinCiOldXiyin', '-JinCiOldDiaojie', '-JinCiOldTaijing',
                                            '-JinCiOldYinpu')), f'{name} 西岸植物版本或生成次数异常')
    count, tris, east, bad = mark[0]
    require(count == '10' and tris == '44796' and -3650. < float(east) <= -3522. and bad == '0',
            f'{name} 西岸林缘超出步道边界或网格异常')
    return 126108 + int(tris)


def inspect_wanting(name, text):
    base = inspect_xiyin(name, text)
    if 'JC_WANTING ' not in text:
        return base
    marks = re.findall(r'JC_WANTING joints=(\d+) tris=(\d+) west=([-.\d]+) east=([-.\d]+) invalid=(\d+)', text)
    require(base == 170904 and len(marks) == text.count('JC_WANTING ') == 1
            and '-JinCiOldWanting' not in text, f'{name} 砌岸版本或生成次数异常')
    joints, tris, west, east, invalid = marks[0]
    require(joints == '9' and tris == '11388' and invalid == '0' and
            -3070. <= float(west) < -3000. and -2940. < float(east) <= -2870.,
            f'{name} 西岸石缝数量或植物范围异常')
    return base + int(tris)


def inspect_shuguang(name, text, active=True):
    rows = re.findall(r'JC_SHUGUANG [^\r\n]+', text)
    expected = '3.18' if active else '2.36'
    fine = f'JC_SHUGUANG cascades=3 range=14600 exponent={expected} fast=0'
    fast = 'JC_SHUGUANG cascades=2 range=9800 exponent=1.85 fast=1'
    lights = re.findall(r'JC_LIGHT region=approach sun=9.05 yaw=34.0 csm=(\d+) ao=68', text)
    require(('-JinCiOldShuguang' in text) != active and lights and
            lights.count('14600')+lights.count('9800') == len(lights) == text.count('JC_LIGHT region=approach') and
            rows == [fine if r == '14600' else fast for r in lights],
            f'{name} 前院日光、阴影范围或级联分布异常')


def inspect_baiwan(name, text):
    if 'JC_BAIWAN ' not in text:
        return 0
    rows = re.findall(r'JC_BAIWAN bank=(-?1) tris=22074 nearest=([\d.]+) gap=([\d.]+) '
                      r'height=([\d.]+) invalid=0\s*$', text, re.M)
    walks = text.count('JC_GARDEN_ZONE zone=walk ')
    require(walks and len(rows) == text.count('JC_BAIWAN ') and
            sorted(int(r[0]) for r in rows) == [-1]*walks+[1]*walks and
            '-JinCiOldBaiwan' not in text and '-JinCiOldChiwen' not in text and
            all(1500 <= float(y) < 1650 and 100 <= float(gap) <= 300 and 90 <= float(h) < 180
                for _, y, gap, h in rows), f'{name} 西池柏下植被批次、几何或通道异常')
    return 44148


def inspect_xinggen(name, text, *, active=None):
    count = text.count('JC_XINGGEN ')
    guards = re.findall(r'JC_GINKGO trees=[^\r\n]+',text)
    if active is False or (active is None and not count):
        require(not count and not guards, f'{name} 旧版出现杏根或树干碰撞')
        return 0
    rows = re.findall(r'JC_XINGGEN x=(-?\d+) y=(-?\d+) tris=1630 radius=([\d.]+) '
                      r'peak=([\d.]+) invalid=0\s*$',text,re.M)
    sites = [('-9945','-4650'), ('-8520','-7120')]
    walks = text.count('JC_GARDEN_ZONE zone=walk ')
    require(count and count==2*walks==len(rows) and '-JinCiOldXinggen' not in text and
            sorted((x,y) for x,y,_,_ in rows)==sorted(sites*walks) and
            all(100. < float(r) < 147. and 40. < float(h) < 90. for _,_,r,h in rows),
            f'{name} 南院银杏根部缺失或越出树池')
    require(guards and guards==['JC_GINKGO trees=2 guards=8 camera=0']*text.count('JC_QUANBAI trees='),
            f'{name} 南院银杏碰撞或镜头通行异常')
    return 3260


def inspect_xingwan(name, text, *, active=None):
    count = text.count('JC_XINGWAN ')
    if active is False or (active is None and not count):
        require(not count, f'{name} 旧版出现南院新树冠')
        return 0
    walks = text.count('JC_GARDEN_ZONE zone=walk ')
    rows = re.findall(r'JC_XINGWAN x=(-?\d+) y=(-?\d+) bark=17226 grove=26540 sprays=6720 '
                      r'low=([\d.]+) high=([\d.]+) axes=0 invalid=0\s*$', text, re.M)
    sites = [('-9945','-4650'), ('-8520','-7120')]
    require(count and count==walks*2==len(rows) and '-JinCiOldXingwan' not in text and
            sorted((x,y) for x,y,_,_ in rows)==sorted(sites*walks) and
            all(250. < float(z) < 330. and 880. < float(h) < 970. for _,_,z,h in rows),
            f'{name} 南院银杏的枝叶、净空或位置异常')
    return 50708


def inspect_tingyu(name, text, *, active=None):
    count = text.count('JC_TINGYU sites=')
    if active is False or (active is None and not count):
        require(not count, f'{name} 旧版出现池角浅滩')
        return 0
    walks = text.count('JC_GARDEN_ZONE zone=walk ')
    rows = re.findall(r'JC_TINGYU sites=8 tris=5060 low=(-?[\d.]+) high=([\d.]+) front=(-?[\d.]+) invalid=0\s*$', text, re.M)
    require(count and count==walks==len(rows) and '-JinCiOldTingyu' not in text and
            all(-3. <= float(z) < 3.2 and 90. < float(h) < 110. and -6040. < float(y) < -5988.
                for z,h,y in rows), f'{name} 第三池水线、地被高度或池岸边界异常')
    return 5060


def inspect_tongxiu(name, text, *, active=True):
    count = text.count('JC_TEMPLE_WALK pieces=')
    materials = 'stone=M_TongxiuStone bronze=M_TongxiuBronze carving=M_TongxiuCarving lacquer=M_TongxiuLacquer'
    expected = [f'SM_Taimu{shape} {materials}' for shape in ('Stele', 'Arch')]
    require(count and ('-JinCiOldTongxiu' in text) != active and
            re.findall(r'JC_TONGXIU mesh=([^\r\n]+)', text) == (expected*count if active else []) and
            not re.search(r'Failed to compile Material|Error compiling shader|Failed to load .*Tongxiu', text),
            f'{name} 两院石座、铜饰、刻纹或漆面异常')


def inspect_taimu(name, text, *, active=True):
    count = text.count('JC_TEMPLE_WALK pieces=')
    stem, lods = ('SM_Taimu', 3) if active else ('SM_', 1)
    shapes = [('Stele', 4, 5), ('Arch', 1, 7)]
    expected = [f'{stem}{shape} pieces={n} slots={slots} lods={lods} collision=0 shadow=1'
                for shape, n, slots in shapes]
    require(count and ('-JinCiOldTaimu' in text) != active and
            re.findall(r'JC_TAIMU mesh=([^\r\n]+)', text) == expected*count,
            f'{name} 两院石碑或拱门的网格、材质槽、投影或碰撞异常')


def inspect_qupan(name, text, *, active=None):
    count = text.count('JC_QUPAN ')
    if active is False or (active is None and not count):
        require(not count, f'{name} 旧版出现渠畔植被')
        return 0
    rows = re.findall(r'JC_QUPAN x=(-?\d+) bank=(-?1) tris=6942 nearest=([\d.]+) gap=([\d.]+) '
                      r'height=([\d.]+) invalid=0\s*$', text, re.M)
    walks = text.count('JC_GARDEN_ZONE zone=walk ')
    sites = [(x, s) for x in (-25330, -24452) for s in (-1, 1)]
    require(walks and '-JinCiOldQupan' not in text and
            len(rows) == count == walks*4 and
            sorted((int(x), int(s)) for x, s, *_ in rows) == sorted(sites*walks) and
            all(920 < float(y) < 1160 and 20 < float(gap) < 90 and 44 < float(h) < 76
                for _, _, y, gap, h in rows), f'{name} 渠畔植被根床、地面净空或面数异常')
    return 4*6942


def first_ford(text, quchi=None):
    # Historical route logs predate the new graph. Live acceptance explicitly
    # pins the requested version and must reject the fallback when enabled.
    if quchi is None:
        quchi = 'marks=2 material=M_QuchiWater' in text
    return 'M_QuchiWater' if quchi else 'M_ShequFanWater'


def inspect_mohui(name, text, *, active=True, quchi=None, yingqu=None, huiguang=None):
    builds = text.count('JC_TEMPLE_WALK pieces=')
    third = 'M_MohuiWater' if active else 'M_ShequWater'
    require(not quchi or (active and '-JinCiOldQuchi' not in text), f'{name} 第一渠版本错误')
    if yingqu is None:
        yingqu = 'marks=5 material=M_YingquWater' in text
    if yingqu:
        require(active and '-JinCiOldYingqu' not in text and first_ford(text,quchi)=='M_QuchiWater',
                f'{name} 第二渠版本错误')
    if huiguang is None:
        huiguang = 'marks=9 material=M_HuiguangWater' in text
    if huiguang:
        require(yingqu and '-JinCiOldHuiguang' not in text, f'{name} 第三渠版本错误')
        third = 'M_HuiguangWater'
    second = 'M_YingquWater' if yingqu else 'M_ShequWater'
    expected = [f'-27900 marks=2 material={first_ford(text, quchi)}', f'-26400 marks=5 material={second}',
                f'-24900 marks=9 material={third}']
    require(builds and ('-JinCiOldMohui' in text) != active and
            re.findall(r'JC_MOHUI x=([^\r\n]+)', text) == expected*builds,
            f'{name} 三渠水面绑定或逆流墨痕数量异常')


def inspect_shixia(name, text, *, active=True):
    builds = text.count('JC_TEMPLE_WALK pieces=')
    rims = re.findall(r'JC_SHIXIA y=([^\r\n]+)', text)
    expected = [f'{y} stones=100 vertices=3300 triangles=5600 material=M_ShixiaBank'
                for y in (-1110, 1110)]
    require(builds and ('-JinCiOldShixia' in text) != active and
            rims == expected*(builds if active else 0) and
            text.count('JC_XILI pools=9 stones=714 triangles=39984 bank=M_XiliBank') == builds,
            f'{name} 东池压顶石分组、材质或面数异常')


def inspect_baiyi(name, text, *, active=True):
    count = text.count('JC_BAIYIN_TREES count=20 nonblocking=20')
    mask = sum(1 << i for i in (4, 5, 14, 15))
    binding = f'mask={mask} material=M_BaiyiSpray' if active else 'mask=0 material=None'
    require(count and ('-JinCiOldBaiyi' in text) != active and
            text.count('JC_QINGBO_TREES model=SM_BaiyinCypress') == count and
            re.findall(r'JC_BAIYI mask=[^\r\n]+', text) == [f'JC_BAIYI {binding} lods=3']*count,
            f'{name} 东池四株大柏材质、网格层级或碰撞异常')


def inspect_shilu(name, text, *, active=True, beds=False):
    walks = text.count('JC_TEMPLE_WALK pieces=')
    material = 'M_ShiluCourt' if active else 'M_QingjieCourt'
    if beds:
        from qingjie_mask import gate_mounds
        material = 'M_JieyinCourt'
        runs = text.count('JC_GARDEN_ZONE zone=walk ')
        markers = re.findall(r'JC_JIEYIN bank=(-?1) east=(\d) mound=(\d) x=([-.\d]+) y=([-.\d]+)',text)
        require(active and runs and '-JinCiOldJieyin' not in text and
                len(markers)==text.count('JC_JIEYIN ')==20*runs, f'{name} 阶荫根床数量或开关异常')
        for bank,east,j,x,y,_ in gate_mounds():
            require(sum((int(b),int(e),int(i))==(bank,east,j) and
                        abs(float(px)-x)<.03 and abs(float(py)-y)<.03 for b,e,i,px,py in markers)==runs,
                    f'{name} 阶荫根床位置偏离遮罩 {bank} {east} {j}')
    else:
        require('JC_JIEYIN ' not in text, f'{name} 地坪对照组不一致')
    require(walks and ('-JinCiOldShilu' in text) != active and
            text.count('JC_SHILU court=') == walks == text.count('JC_TAIGEN_ANCHORS materials=3') and
            re.findall(r'JC_SHILU court=(\w+) count=6 bound=1\s*$', text, re.M) == [material]*walks,
            f'{name} 前院石材、六处铺地或树根遮罩异常')


def inspect_tinglu(name, text):
    if 'JC_TINGLU ' not in text:
        return 0
    rows = re.findall(r'JC_TINGLU bank=(-?1) tris=23337 nearest=([\d.]+) gap=([\d.]+) '
                      r'height=([\d.]+) invalid=0\s*$', text, re.M)
    walks = text.count('JC_GARDEN_ZONE zone=walk ')
    require(walks and len(rows) == text.count('JC_TINGLU ') and
            sorted(int(r[0]) for r in rows) == [-1]*walks+[1]*walks and
            '-JinCiOldTinglu' not in text and '-JinCiOldLianqu' not in text and
            all(1620 <= float(y) < 1710 and 140 <= float(gap) <= 300 and 90 <= float(h) < 180
                for _, y, gap, h in rows), f'{name} 东池植被几何、池岸线或树间开口异常')
    return 46674


def inspect_lianqu(name, text):
    builds = text.count('JC_TEMPLE_WALK pieces=')
    rows = re.findall(r'JC_LIANQU x=(-?\d+) y=(-?\d+) id=(\d+) dx=(-?[\d.]+) dy=(-?[\d.]+) '
                      r'scale=([\d.]+) match=1\s*$', text, re.M)
    require(builds and '-JinCiOldLianqu' not in text and
            len(rows) == text.count('JC_LIANQU ') == builds*20 and
            text.count('JC_QUANTING_LILIES count=45 mesh=SM_QuantingLily collision=0') == builds,
            f'{name} 长池浮花绑定异常')
    for start in range(0, len(rows), 20):
        block = rows[start:start+20]
        for x, side, w, h in ((-12650, 1110, 2205, 422.5), (-22600, 1020, 1390, 305)):
            for y in (side, -side):
                bed = [tuple(map(float, r[2:])) for r in block if (int(r[0]), int(r[1])) == (x, y)]
                require([v[0] for v in bed] == list(range(5)) and
                        all(.5 < s < 1.3 and min(w-abs(a), h-abs(b)) > 59*s+43.5 for _, a, b, s in bed) and
                        min(b[1]-a[1] for a, b in zip(bed, bed[1:])) > 216 and
                        len({b[1]-a[1] for a, b in zip(bed, bed[1:])}) > 2,
                        f'{name} 花距、叶缘或倒影边界异常 {x} {y}')


def inspect_lushi(name, text, active=True):
    builds = text.count('JC_TEMPLE_WALK pieces=')
    material = 'M_LushiRoad' if active else 'M_QingjieRoad'
    sizes = (157, 59, 59, 787, 97, 97, 192, 97, 97, 192)
    expected = [f'JC_LUSHI_ROAD strip={i} count={n} material={material} collision=0'
                for i, n in enumerate(sizes)]
    require(builds and re.findall(r'JC_LUSHI_ROAD [^\r\n]+', text) == expected*builds and
            text.count('JC_QINGJIE strips=10 slabs=1834 triangles=73360') == builds and
            (not active or '-JinCiOldLushi' not in text), f'{name} 石板材质、尺寸或碰撞异常')


def inspect_chiwen(name, text, active=True, *, grouped=False, shelf=False, tanwen=False, puze=False):
    if grouped:
        inspect_lianqu(name, text)
    else:
        require('JC_LIANQU ' not in text, f'{name} 对照组不应加载莲曲')
    if shelf:
        require(grouped and active and '-JinCiOldHanan' not in text, f'{name} 涵岸缺少莲曲花位或开关冲突')
    if tanwen:
        require(shelf and '-JinCiOldTanwen' not in text, f'{name} 滩纹缺失浅水材质或开关冲突')
    if puze:
        require(tanwen and '-JinCiOldPuze' not in text, f'{name} 蒲泽与分池开关冲突')
    east = 'M_TanwenWater' if tanwen else 'M_HananWater'
    if inspect_tingjing(name,text):
        require(tanwen and puze,name+' east pool material chain')
        east='M_TingjingWater'
    prior = 'M_LianquWater' if grouped else 'M_ChiwenWater'
    builds = text.count('JC_TEMPLE_WALK pieces=')
    count = builds if active else 0
    require(builds and ('-JinCiOldChiwen' in text) != active and text.count('JC_CHIWEN ') == 4*count,
            f'{name} 中轴长池批次异常')
    for x, side, size in ((-12650, 1110, '4410x845'), (-22600, 1020, '2780x610')):
        for y in (side, -side):
            material = east if shelf and x == -12650 else prior
            if puze and x == -22600:
                material = 'M_PuzeWater'
            line = f'JC_CHIWEN x={x} y={y} size={size} material={material} collision=0'
            require(text.count(line) == count, f'{name} 长池位置、材质或碰撞异常 {x} {y}')
    for line in ('JC_XINGYING pond=1 material=M_YeyingWater',
                 'JC_QUANYI gauges=3 others=6 material=M_LianyaoWater',
                 'JC_QIUYING pools=9 profile=1281x3 material=M_QiuyingWater'):
        require(text.count(line) == builds, f'{name} 分池材质或岸线不足')


def inspect_jinglang(name, text, active=True):
    builds = text.count('JC_TEMPLE_WALK pieces=')
    count = builds if active else 0
    require(builds and ('-JinCiOldJinglang' in text) != active and
            text.count('JC_JINGLANG ') == 2*count, f'{name} 水镜台与回廊批次异常')
    for mesh, pieces, slots, shadow in (('Eaves', 1, 6, 0), ('Gallery', 4, 7, 1)):
        line = f'JC_JINGLANG mesh=SM_Jinglang{mesh} pieces={pieces} slots={slots} collision=0 shadow={shadow}'
        require(text.count(line) == count, f'{name} {mesh} 材质槽、投影或碰撞异常')


def inspect_xianbian(name, text, active=True):
    builds = text.count('JC_TEMPLE_WALK pieces=')
    pieces = 4291 if active else 4303
    board = 'JC_XIANBIAN mesh=SM_Xianbian x=-6932 z=519 slots=2 collision=0 shadow=1'
    require(builds and text.count(f'JC_TEMPLE_WALK pieces={pieces} supports=136 ready=1') == builds and
            text.count('JC_XIANBIAN ') == text.count(board) == (builds if active else 0) and
            ('-JinCiOldXianbian' in text) != active, f'{name} 献殿匾额、碰撞或回访重建异常')
    for site in ('Gate x=-29702 z=519', 'Stage x=-19370 z=587'):
        require(text.count(f'JC_YUNBIAN mesh=SM_Yunbian{site} slots=2 collision=0 shadow=1') == builds,
                f'{name} 山门或水镜台匾额异常')


def inspect_xianhuan(name,text,*,active=None):
    count=text.count('JC_XIANHUAN ')
    if active is None and not count:
        return
    if active is False:
        require('-JinCiOldXianhuan' in text and not count,name+' hardware control')
        return
    stamp=('JC_XIANHUAN plates=2 studs=64 diamonds=14 bronze=18688 timber=600 invalid=0 '
           'materials=M_TongxiuBronze,M_TongxiuLacquer collision=0')
    require('-JinCiOldXianhuan' not in text and count and
            text.count('JC_TEMPLE_WALK pieces=')==count==text.count(stamp),
            name+' door fittings and upper lattice')


def inspect_xianchu(name,text,*,active=None):
    inspect_xianhuan(name,text)
    found='JC_XIANCHU ' in text or 'JC_XIANCHU_FERN ' in text
    if active is None and not found:
        return 0
    walks=text.count('JC_GARDEN_ZONE zone=walk ')
    if active is False:
        require(walks and '-JinCiOldXianchu' in text and not found,name+' pillar control')
        return 0
    bases=re.findall(r'JC_XIANCHU bases=4 faces=10944 radius=([\d.]+) invalid=0 stone=M_XiliBank collision=0\s*$',text,re.M)
    # TempleWalk is rebuilt on re-entry. The garden zone stays resident.
    builds=text.count('JC_TEMPLE_WALK pieces=')
    require(walks and builds and '-JinCiOldXianchu' not in text and len(bases)==text.count('JC_XIANCHU ')==builds and
            all(63.<=float(r)<64. for r in bases),name+' front bases or collision')
    ferns=re.findall(r'JC_XIANCHU_FERN side=(-?1) tufts=3 faces=8310 extent=([\d.]+) high=([\d.]+) wall=([\d.]+) invalid=0\s*$',
                     text,re.M)
    require(len(ferns)==text.count('JC_XIANCHU_FERN ') and sorted(s for s,_,_,_ in ferns)==['-1']*walks+['1']*walks and
            all(6635<float(e)<6700 and 22<float(h)<55 and 1<float(w)<15 for _,e,h,w in ferns),name+' window ferns')
    # Only the ferns contribute to the walk batch. The limestone is a separate section.
    return 2*8310


def inspect_tingjing(name,text,*,active=None):
    marker='JC_TINGJING bank='
    if active is None and marker not in text:
        return 0
    walks=text.count('JC_GARDEN_ZONE zone=walk ')
    if active is False:
        require(walks and '-JinCiOldTingjing' in text and marker not in text and
                'M_TingjingWater' not in text,name+' pond control')
        return 0
    banks=re.findall(r'JC_TINGJING bank=(-?1) sites=8 tris=6320 wet=(\d+) '
                     r'inside=([\d.]+) outside=([\d.]+) high=([\d.]+) invalid=0\s*$',text,re.M)
    require(walks and '-JinCiOldTingjing' not in text and len(banks)==text.count(marker) and
            sorted(b[0] for b in banks)==['-1']*walks+['1']*walks,name+' planted banks')
    for side,wet,inside,outside,high in banks:
        require(int(wet)>80 and 685<=float(inside)<709 and 780<float(outside)<=855 and
                75<float(high)<108,name+' water contact and clearance '+side)
    return 2*6320


def inspect_shuyuan(name,text,*,active=None):
    marker='JC_SHUYUAN '
    if active is None and marker not in text:
        return 0
    walks=text.count('JC_GARDEN_ZONE zone=walk ')
    if active is False:
        require(walks and '-JinCiOldShuyuan' in text and marker not in text and
                'JC_SHUYUAN_WARM ' not in text,name+' stage baseline')
        return 0
    banks=re.findall(r'JC_SHUYUAN side=(-?1) grains=264\s*$',text,re.M)
    require(walks and '-JinCiOldShuyuan' not in text and len(banks)==text.count(marker) and
            sorted(banks)==['-1']*walks+['1']*walks,name+' stage moss grains')
    return 4*11*12*6  # four moss beds, twelve six-sided grains per edge


def inspect_yehu(name, text, *, active=None):
    marker='JC_YEHU bank='
    if active is None and marker not in text:
        return 0
    walks=text.count('JC_GARDEN_ZONE zone=walk ')
    if active is False:
        require(walks and '-JinCiOldYehu' in text and marker not in text,
                f'{name} 叶弧对照组不一致')
        return 0
    rows=re.findall(r'JC_YEHU bank=(-?1) leaves=(\d+) long=(\d+) rows=(\d+) '
                    r'added=(\d+) invalid=0\s*$',text,re.M)
    expected=[(-1,250,138,1388,7104)]*walks+[(1,300,153,1653,8424)]*walks
    require(walks and '-JinCiOldYehu' not in text and len(rows)==text.count(marker) and
            sorted(tuple(map(int,r)) for r in rows)==expected and
            text.count('JC_QUANTING_ZONE zone=walk ')==walks and
            len(re.findall(r'JC_QUANTING_ZONE zone=walk .*material=M_QuantingLeaf\b',text))==walks,
            f'{name} 阔叶弯折、叶脉、材质或三角形数量异常')
    return 15528


def inspect_liyuan(name, text, *, active=None):
    marker='JC_LIYUAN bank='
    if active is None and marker not in text:
        return 0
    walks=text.count('JC_GARDEN_ZONE zone=walk ')
    if active is False:
        require(walks and '-JinCiOldLiyuan' in text and marker not in text,
                f'{name} 砾缘对照组不一致')
        return 0
    rows=re.findall(r'JC_LIYUAN bank=(-?1) arcs=(\d+) tris=(\d+) gap=([\d.]+) axis=([\d.]+) '
                    r'high=([\d.]+) invalid=0\s*$',text,re.M)
    require(walks and '-JinCiOldLiyuan' not in text and len(rows)==text.count(marker) and
            sorted((int(bank),int(arcs),int(n)) for bank,arcs,n,*_ in rows)==
            [(-1,62,8575)]*walks+[(1,68,9643)]*walks and
            all(415<float(gap)<460 and 840<float(axis)<970 and 18<float(high)<26
                for _,_,_,gap,axis,high in rows),f'{name} 根床边缘、石灯留距或通路异常')
    return 18218


def inspect_chijiao(name, text, *, active=None, clustered=None):
    marker='JC_CHIJIAO bank='
    stones='JC_TINGLI bank=' in text
    if clustered is not None:
        require(stones==clustered, f'{name} 汀砾分组不一致')
    tris=8376 if stones else 7040
    if stones:
        runs=text.count('JC_GARDEN_ZONE zone=walk ')
        require(runs and active is not False and '-JinCiOldTingli' not in text and
                text.count('JC_TINGLI ')==2*runs and all(
                    text.count(f'JC_TINGLI bank={bank} groups=8 tris=1336')==runs for bank in (1,-1)),
                f'{name} 汀砾两岸分布或面数异常')
    if active is None and marker not in text:
        return 0
    walks=text.count('JC_GARDEN_ZONE zone=walk ')
    if active is False:
        require(walks and '-JinCiOldChijiao' in text and marker not in text,
                f'{name} 池角对照组不一致')
        return 0
    lower,upper=(615,660) if stones else (510,610)
    rows=re.findall(rf'JC_CHIJIAO bank=(-?1) tris={tris} submerged=(\d+) low=(-?[\d.]+) '
                    r'high=([\d.]+) front=(-?[\d.]+) invalid=0\s*$',text,re.M)
    require(walks and '-JinCiOldChijiao' not in text and len(rows)==text.count(marker) and
            sorted(int(r[0]) for r in rows)==[-1]*walks+[1]*walks and
            all(lower<=int(n)<=upper and -4.1<float(low)<-3. and 85<float(high)<106 and
                -10450<float(front)<-10423 for _,n,low,high,front in rows),
            f'{name} 池角水线、两岸株丛或通路净空异常')
    return 2*tris


def inspect_shicong(name, text, *, active=None):
    if active is None and 'JC_SHICONG bank=' not in text:
        return 0  # archived builds
    rows = re.findall(r'JC_SHICONG bank=(-?1) tris=(\d+) gap=([\d.]+) axis=([\d.]+) '
                      r'height=([\d.]+) invalid=0\s*$',text,re.M)
    walks = text.count('JC_GARDEN_ZONE zone=walk ')
    if active is False:
        require(walks and '-JinCiOldShicong' in text and 'JC_SHICONG bank=' not in text,
                f'{name} 石丛对照组不一致')
        return 0
    require(walks and '-JinCiOldShicong' not in text and len(rows)==text.count('JC_SHICONG bank=') and
            sorted((int(bank),int(n)) for bank,n,*_ in rows)==[(-1,22486)]*walks+[(1,22286)]*walks and
            all(410<=float(gap)<480 and 800<float(axis)<980 and 110<float(h)<165
                for _,_,gap,axis,h in rows),f'{name} 石丛缺失、占用门道或高度异常')
    return 44772


def inspect_xianfang(name, text, *, active=True):
    starts = text.count('JC_TEMPLE_WALK pieces=')
    rows = re.findall(r'JC_XIANFANG x=([^\r\n]+)',text)
    expected = '-6530 beams=4 flowers=212 faces=2626 invalid=0 material=M_Scroll collision=0 shadow=0 cores=4'
    require(starts and ('-JinCiOldXianfang' in text)!=active and
            rows==([expected]*starts if active else []),
            f'{name} 献殿彩枋、材质或梁芯投影异常')


def inspect_dengsha(name, text, *, active=True):
    starts = text.count('JC_TEMPLE_WALK pieces=')
    rows = re.findall(r'JC_DENGSHA groups=([^\r\n]+)',text)
    expected = '8 slot=2 material=M_DengshaSilk ready=1'
    require(starts and ('-JinCiOldDengsha' in text)!=active and
            rows==([expected]*starts if active else []),
            f'{name} 前院灯罩材质、实例数或绢纱槽异常')


def inspect_mencai(name, text, *, active=True):
    starts = text.count('JC_TEMPLE_WALK pieces=')
    rows = re.findall(r'JC_MENCAI ([^\r\n]+)',text)
    detail = ' beams=2 flowers=66 faces=908 invalid=0 material=M_Scroll collision=0 shadow=0 cores=2'
    expected = [f'x={x} y={y}'+detail for y in (-2500,2500) for x in (-16100,-9200)]
    require(starts and ('-JinCiOldMencai' in text)!=active and
            sorted(rows)==sorted(expected*starts if active else []),
            f'{name} 院门彩枋位置、纹样、碰撞或投影异常')


def inspect_mendao(name, text, *, active=True):
    rows = re.findall(r'JC_MENDAO mesh=([^\r\n]+)',text)
    groups = {'Roof':(8,.66),'Lights':(8,.25),'North':(3,.75),'South':(7,.75)}
    starts = text.count('JC_TEMPLE_WALK pieces=')
    expected = [f'SM_Guihuan{k} pieces={n} scale={scale:.2f} lods=3 ready=1'
                for k,(n,scale) in groups.items()]
    require(starts and ('-JinCiOldMendao' in text)!=active and
            sorted(rows)==sorted(expected*starts if active else []),
            f'{name} 院门屋顶、廊灯或远阁细节距离异常')


def inspect_guihuan(name, text, active=True):
    instances = 4291 if 'JC_XIANBIAN ' in text else 4303
    starts = text.count(f'JC_TEMPLE_WALK pieces={instances} supports=136 ready=1')
    groups = {'North': 3, 'South': 7, 'Roof': 8, 'Lights': 8}
    count = starts if active else 0
    require(starts and ('-JinCiOldGuihuan' in text) != active and
            text.count('JC_YANYING groups=2 instances=9') == starts and
            text.count('JC_GUIHUAN ') == len(groups)*count, f'{name} 前院远景批次或阴影异常')
    for mesh, pieces in groups.items():
        line = f'JC_GUIHUAN mesh=SM_Guihuan{mesh} pieces={pieces} slots=6 collision=0 shadow=0'
        require(text.count(line) == count, f'{name} 远景网格 {mesh} 数目、材质或碰撞异常')


def inspect_chixi(name, text):
    if 'JC_CHIXI ' not in text:
        return 0
    beds = re.findall(r'JC_CHIXI joints=12 stems=48 tris=8460 low=([\d.]+) invalid=0', text)
    require(len(beds) == text.count('JC_CHIXI ') and '-JinCiOldChixi' not in text and
            all(3.5 <= float(low) < 15. for low in beds), f'{name} 南院池沿植株数量或水线异常')
    return 8460


def inspect_quanan(name, text, active=True):
    cups = text.count('JC_LIANGQUAN cups=SM_Liangquan water=M_LiangquanWater_Guanquan')
    stone = 'JC_QUANAN trays=2 tris=21312 invalid=0 collision=0'
    require(cups == text.count('JC_LIANGQUAN cups=') > 0 and
            text.count('JC_QUANAN ') == text.count(stone) == (cups if active else 0) and
            ('-JinCiOldQuanan' in text) != active, f'{name} 南院石案、铜杯、水面或碰撞异常')


def inspect_chengjie(name, text, *, court=True):
    base = inspect_wanting(name, text)
    if 'JC_CHENGJIE_FOOT ' not in text and 'JC_CHENGJIE ' not in text:
        return base
    # Stonework is installed at startup. Ground cover waits for the first court visit.
    wall = 'JC_CHENGJIE steps=8 walls=2 tris=18944 east=-3416.00 invalid=0 collision=0'
    if 'JC_QITAI ' in text:
        require(text.count('JC_QITAI ') == 1 and 'JC_QITAI runs=5 courses=5 blocks=199' in text and
                '-JinCiOldQitai' not in text, f'{name} 献殿台基错缝石数量或版本不符')
        wall = wall.replace('tris=18944', 'tris=32874')
    require('-JinCiOldChengjie' not in text and wall in text and text.count('JC_CHENGJIE ') == 1,
            f'{name} 献殿阶座缺失、重复或碰撞异常')
    if not court:
        require(base == 126108 and 'JC_CHENGJIE_FOOT ' not in text, f'{name} 庭院地被过早加载')
        return base
    marks = re.findall(r'JC_CHENGJIE_FOOT beds=(\d+) tris=(\d+) east=([-.\d]+) invalid=(\d+)', text)
    require(base == 182292 and len(marks) == text.count('JC_CHENGJIE_FOOT ') == 1,
            f'{name} 阶脚地被缺失、重复或版本不符')
    beds, tris, east, invalid = marks[0]
    require(beds == '12' and tris == '6792' and invalid == '0' and -3520. <= float(east) <= -3460.,
            f'{name} 阶脚植物数量或净空异常')
    return base + int(tris)


def wind_litter(text):
    if 'JC_JIYE ' not in text:
        return 0
    rows=re.findall(r'JC_JIYE sites=12 fans=24 tips=72 tris=3504 gap=([\d.]+) height=([\d.]+) invalid=0\s*$',
                    text,re.M)
    require(len(rows)==text.count('JC_JIYE ')==1 and '-JinCiOldJiye' not in text and
            'JC_TAIXI beds=16 tris=4752 invalid=0' in text and
            69.4<float(rows[0][0])<69.8 and 1.80<float(rows[0][1])<1.90,'风盘落叶高度、间距或网格异常')
    return 3504


def inspect_beiyin(name, text, *, court=True):
    base = inspect_chengjie(name, text, court=court)
    leaves = wind_litter(text)
    require(not leaves or (court and 'JC_BEIYIN ' in text),'风盘落叶缺少庭院地表')
    ferns = text.count('JC_JIEJUE ')
    if ferns:
        require(court and ferns == 1 and 'JC_BEIYIN ' in text and 'JC_QITAI ' in text and
                '-JinCiOldJiejue' not in text and 'JC_JIEJUE beds=7 fronds=35 tris=8638 invalid=0' in text,
                f'{name} 阶蕨数量、位置或版本异常')
    if 'JC_BEIYIN ' not in text:
        require('JC_SHUIAN ' not in text, f'{name} 西岸草叶缺少庭院基础层')
        return base
    marks = re.findall(r'JC_BEIYIN beds=(\d+) tris=(\d+) margin=([-.\d]+) low=([-.\d]+) invalid=(\d+)', text)
    require(court and base == 189084 and len(marks) == text.count('JC_BEIYIN ') == 1
            and '-JinCiOldBeiyin' not in text and '-JinCiOldLiuhen' not in text,
            f'{name} 北岸地被版本或生成次数异常')
    beds, tris, margin, low, invalid = marks[0]
    require(beds == '6' and tris == '10956' and invalid == '0' and
            100. <= float(margin) <= 170. and 15. <= float(low) < 100.,
            f'{name} 北岸地被网格、离阶距离或最低点异常')
    seams = text.count('JC_SHUIAN ')
    if seams:
        bank = re.findall(r'JC_SHUIAN seams=6 tris=11700 west=([-.\d]+) east=([-.\d]+) submerged=(\d+) invalid=0\s*$', text, re.M)
        require(ferns == 1 and len(bank) == seams == 1 and '-JinCiOldShuian' not in text and
                -3100. < float(bank[0][0]) < -3000. and -2953. < float(bank[0][1]) < -2860.
                and 0 < int(bank[0][2]) < 100, f'{name} 西岸香蒲根部与水线异常')
    moss = text.count('JC_TAIXI ')
    if moss:
        require(seams == 1 and moss == 1 and '-JinCiOldTaixi' not in text and
                'JC_TAIXI beds=16 tris=4752 invalid=0' in text, f'{name} 南岸石缝苔垫异常')
    return base + int(tris) + 8638 * ferns + 11700 * seams + 4752 * moss + leaves


def inspect_garden(name, text, expected, *, old_tree=False, old_garden=False, old_shrubs=False,
                   old_roots=False, old_grass=False, old_litter=False, old_boughs=False, old_fans=False,
                   old_bark=False, puying=False, qiuzhi=False, yeju=False, taijing=False, baishao=False, rongtai=False, xingshao=False, anpu=False, lianmai=False, puji=False, pusui=False, jiebai=False, jianshi=None, taihen=None, yanjie=None, suifeng=None, qutai=None, yuantai=None, shuxing=False, xingye=False, luoxing=False, qucao=False, yeshao=False, baimai=False, puwen=False, lianpan=False):
    # Replaying an earlier version disables all its successors too.
    versions = ((old_garden, LEGACY_GARDEN), (old_shrubs, QINGBO_GARDEN),
                (old_roots, SUHEN_GARDEN), (old_grass, TAIGEN_GARDEN),
                (old_litter, QINGLU_GARDEN), (old_boughs, LIANJING_GARDEN),
                (old_fans, SHUYING_GARDEN), (old_bark, YUANCUI_GARDEN))
    geometry = next((scene for enabled, scene in versions if enabled), GARDEN)
    # Historical captures lack the gate marker. Live playtests require it explicitly.
    gate = text.count("JC_JIANSHI_BEDS active=1")
    if jianshi is None:
        jianshi = jiebai and gate == 1
    joints = text.count("JC_TAIHEN joints=12")
    if taihen is None:
        taihen = jianshi and joints == 1
    margins = re.findall(r"JC_YANJIE [^\r\n]+",text)
    if yanjie is None:
        yanjie = taihen and bool(margins)
    grains = re.findall(r"JC_SUIFENG [^\r\n]+", text)
    if suifeng is None:
        suifeng = yanjie and bool(grains)
    channel_beds = re.findall(r"JC_QUTAI [^\r\n]+", text)
    if qutai is None:
        qutai = suifeng and bool(channel_beds)
    ranges = re.findall(r"JC_YUANTAI [^\r\n]+", text)
    if yuantai is None:
        yuantai = qutai and bool(ranges)
    if yuantai:
        require(qutai, f"{name} 远景切换缺少渠岸地被")
    drift = re.findall(r"JC_LUOXING [^\r\n]+", text)
    if lianpan:
        require(puwen, f"{name} 量泉浮叶缺少沿岸蒲草")
    if puwen:
        require(baimai, f"{name} 南院蒲草缺少当前木枝")
    if baimai:
        require(yeshao, f"{name} 南院木枝缺少当前渠岸地被")
    if yeshao:
        require(qucao, f"{name} 叶梢缺少渠岸主叶与侧叶")
    if qucao:
        require(luoxing and not yuantai, f"{name} 渠草缺少前置植被或混入远景实验版")
    if luoxing:
        require(xingye, f"{name} 落叶缺少银杏树冠")
    stamp = "JC_LUOXING leaves=480 bank=80 vertices=18720 triangles=24000"
    if xingye:
        require(shuxing, f"{name} 独立扇叶缺少山门银杏枝梢")
    if shuxing:
        require(qutai, f"{name} 银杏树冠缺少当前山门植被")
    if qutai:
        require(suifeng, f"{name} 渠岸地被缺少水镜台前置版本")
    if suifeng:
        require(yanjie and taihen, f"{name} 缺少池沿种植带")
        faces = 1786370 if qutai else 1724954
        if shuxing:
            # 280 new shoot tips, each with a stem and four net extra fans.
            faces += 280*(6 + 4*14)
        if xingye:
            # Two tapered stems and ten fans replace each folded spray.
            faces += 840*(2*6 + 10*12 - 8)
        if luoxing:
            faces += 480*(2 + 16*3)
        if qucao:
            # Four triangles per row. Each tuft had 3*4 + 2*6 + 6*8 rows.
            tuft = 5*8+6*12+6*9 if yeshao else 11*12+6*10
            short = 5 if yeshao else 6
            faces += 4*(132*(tuft-72) + 96*12*(short-4))
        if baimai:
            # One fluted trunk, 14 capped boughs, 70 capped shoots.
            faces += 2*(36*36-24*26) + 14*(33*12-19*9) + 70*(13*6-7*4)
        if puwen:
            # 36 tufts with four sheaths each, plus 27 capped seed heads.
            rows = 4*(8-6) + 3*(12-9) + 4*(16-12) + 4*(6-5)
            faces += 36*rows*8 + 27*(37*12-29*8 + 36*3)
        if lianpan:
            # Six groups of seven pads. Eight radial bands replace the two old rings.
            faces += 42*(72*15-20*3)
        if 'JC_QUANBAI trees=' in text:
            require(lianpan, f"{name} 泉柏与南院植被版本不一致")
            faces += 7994 + 280*2*8  # tapered wood and two extra folded sprays per spur
        if 'JC_MENBAI trees=' in text:
            require('JC_QUANBAI trees=' in text, f"{name} 山门树木缺少南院视线材质")
            faces += 2*(7994 + 280*2*8)
        if 'JC_TINGBAI trees=' in text:
            require('JC_MENBAI trees=' in text, f"{name} 北院树木缺少山门树干")
            faces += 7994 + 280*2*8
        faces += inspect_chixi(name, text) + inspect_baiwan(name, text) + inspect_tinglu(name, text)
        faces += inspect_qupan(name, text) + inspect_tingyu(name, text) + inspect_xingwan(name, text)
        faces += inspect_xinggen(name, text) + inspect_shicong(name, text) + inspect_chijiao(name, text)
        faces += inspect_liyuan(name, text) + inspect_yehu(name, text)
        faces += inspect_shuyuan(name, text) + inspect_tingjing(name, text) + inspect_xianchu(name, text)
        geometry = {**geometry, "walk": (40, faces)}
    elif yanjie:
        require(taihen, f"{name} 缺少前置石缝地被")
        geometry = {**geometry, "walk": (40, 1708954)}
    elif taihen:
        geometry = {**geometry, "walk": (40, 1683866)}
    elif jianshi:
        geometry = {**geometry, "walk": (40, 1673150)}
    elif jiebai:
        geometry = {**geometry, "walk": (40, 1646822)}
    elif pusui:
        geometry = {**geometry, "walk": (40, 1637794)}
    elif puji:
        geometry = {**geometry, "walk": (40, 1635706)}
    elif lianmai:
        geometry = {**geometry, "walk": (40, 1619578)}
    elif anpu:
        geometry = {**geometry, "walk": (40, 1608346)}
    elif xingshao:
        geometry = {**geometry, "walk": (40, 1589658)}
    elif rongtai:
        geometry = {**geometry, "walk": (40, 1572298)}
    elif baishao:
        geometry = {**geometry, "walk": (40, 1559688)}
    elif yeju:
        geometry = {**geometry, "walk": (40, 1555208)}
    elif puying or qiuzhi:
        geometry = {**geometry, "walk": (40, 1453256 if qiuzhi else 1359704)}
    if taijing:
        geometry = {**geometry, "court": (8, inspect_beiyin(name, text, court="court" in expected))}
    # The Mac standalone launch can set daylight before the first pawn tick.
    # Only that explicit frame-zero update moves the expected walk build to frame one.
    pair = "JC_QINIAN baseline original=1" if old_tree else "JC_QINIAN ready=1 meshes=3 collision=0 original=0"
    require(pair in text, f"{name} 古柏加载或碰撞状态异常")
    first, built = {}, []
    # A direct proof processes callbacks without applying approach daylight.
    # The first courtyard light and its garden must both follow on frame one.
    direct = expected[:1] == ("court",) and re.search(
        r"^LogInit: Command Line: .*? -JinCiProof(?:\s|$)", text, re.M)
    prepared = False
    for line in text.splitlines():
        if "JC_CHUGUANG meshes=" in line:
            require(not prepared and first == ({} if direct else {"walk": "0"}) and not built and
                    re.search(r"\[\s*0\]LogTemp: Display: JC_CHUGUANG meshes=\d+ remaining=\d+ ms=\d+\.\d+\s*$", line),
                    f"{name} 启动光照准备顺序或帧号异常")
            prepared = True
            if not direct:
                first["walk"] = "1"
            continue
        if "JC_GARDEN_ZONE" not in line and "JC_LIGHT region=" not in line:
            continue
        frame = re.search(r"\[\s*(\d+)\]LogTemp:", line)
        require(frame, f"{name} 缺少 UE 帧号 {line}")
        if "JC_LIGHT region=" in line:
            # UE recycles the displayed frame numbers. A later visit cannot satisfy an earlier one.
            if direct and prepared and not first:
                require(frame[1] == "1" and re.search(r"JC_LIGHT region=court\b", line),
                        f"{name} 庭院首帧回调后光照顺序异常")
            require(len(first) == len(built), f"{name} 首次显示未创建植被就已切换光照")
            light = re.search(r"JC_LIGHT region=(approach|court)\b", line)
            if light:
                first.setdefault("walk" if light[1] == "approach" else "court", frame[1])
            continue
        event = re.search(r"JC_GARDEN_ZONE zone=(walk|court) batches=(\d+) triangles=(\d+) "
                          r"ready=1 build_ms=\d+\.\d+\s*$", line)
        require(event, f"{name} 植被未就绪或指标不全 {line}")
        zone = event[1]
        require(zone not in built, f"{name} 重复创建 {zone} 植被")
        require(first.get(zone) == frame[1], f"{name} 未在首次显示 {zone} 的帧创建植被")
        require((int(event[2]), int(event[3])) == geometry[zone], f"{name} 植被批次或三角面数不符 {line}")
        built.append(zone)
    require(tuple(first) == expected, f"{name} 室外区域首次进入顺序应为 {expected}，实际为 {list(first)}")
    require(tuple(built) == expected, f"{name} 植被创建顺序应为 {expected}，实际为 {built}")
    require(drift == ([stamp] if luoxing and "walk" in expected else []), f"{name} 银杏落叶数量或网格异常")
    require(ranges == (["JC_YUANTAI pairs=6 full=75936 reduced=22224"] if yuantai and "walk" in expected else []),
            f"{name} 渠岸远近网格配对或面数异常")
    bank_faces = 130176 if yeshao else 148512 if qucao else 75936
    require(channel_beds == ([f"JC_QUTAI beds=96 tufts=132 grains=144 triangles={bank_faces}"] if qutai and "walk" in expected else []),
            f"{name} 浅渠苔土、草簇或几何数量异常")
    require(grains == (["JC_SUIFENG grains=150 tufts=14"] if suifeng and "walk" in expected else []),
            f"{name} 水镜台穗粒或草根苔土数量异常")
    require(margins == (["JC_YANJIE pockets=12"] if yanjie and "walk" in expected else []),
            f"{name} 水镜台池沿地被数量或加载次数异常")
    require(gate == int(jianshi and "walk" in expected), f"{name} 山门地被版本或生成次数异常")
    require(joints == int(taihen and "walk" in expected), f"{name} 山门石缝地被版本或生成次数异常")


def inspect_range(name, text, *, active=True):
    rows = re.findall(r"JC_LANXIU [^\r\n]+", text)
    expected = ["JC_LANXIU ridges=3 triangles=53760 cloud=M_LanxiuVeil ready=1"] if active else []
    require(rows == expected, f"{name} 远山网格、云层或碰撞状态异常")


def inspect_grass(name, text, *, old_litter=False, puying=False, yeju=False, rongtai=False, pusui=False):
    flowers = re.findall(r"JC_YEJU [^\r\n]+", text)
    require(flowers == (["JC_YEJU stems=118 flowers=118 buds=118"] if yeju else []),
            f"{name} 野菊花头、花苞或花梗数量异常")
    reeds = re.findall(r"JC_PUYING [^\r\n]+", text)
    heads = 174 if pusui else 165
    require(reeds == ([f"JC_PUYING tufts=225 blades=2475 sheaths=900 heads={heads}"] if puying or pusui else []),
            f"{name} 浅池水草的茎叶或穗头数量异常")
    litter = re.findall(r"JC_QIYE [^\r\n]+", text)
    require(litter == ([] if old_litter else ["JC_QIYE leaves=1148 seams=36"]), f"{name} 铺石落叶或苔缘异常")
    material = "M_YejuLeaf" if yeju else "M_PuyingLeaf" if puying else "M_QingluGrass" if old_litter else "M_QiyeLeaf"
    rows = re.findall(r"JC_QINGLU [^\r\n]+", text)
    blades = 3010 if rongtai else 2870
    require(rows == [f"JC_QINGLU beds=41 blades={blades} batches=10 material={material}"],
            f"{name} 林下地被数量或草叶材质异常")


def inspect_roots(name, text, *, old_litter=False):
    faces = 23280 if old_litter else 29760
    rows = re.findall(r"JC_TAIGEN [^\r\n]+",text)
    require(text.count("JC_TAIGEN_ANCHORS materials=3")==text.count("JC_TEMPLE_WALK pieces=")>0,
            f"{name} 古柏树位与水面、地坪材质不匹配")
    require(rows == [f"JC_TAIGEN trees=20 faces={faces} invalid=0"], f"{name} 古柏根系、苔垫或几何验证异常")


def inspect_paper_motion(name, text):
    poses = re.findall(r"JC_YINGLING x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) nx=([-\d.]+) ny=([-\d.]+) roll=([-\d.]+)", text)
    require(len(poses) >= 2 and len(poses) == text.count("JC_YINGLING "), f"{name} 纸偶反射姿态缺失")
    for row in poses:
        x, y, z, nx, ny, roll = map(float, row)
        require(x == -19800 and y == 0 and 3605 <= z <= 3617, f"{name} 纸偶反射位置异常")
        require(nx < -.995 and abs(nx*nx + ny*ny - 1) < .0003 and
                abs(roll + (z-3611)*.00581776) < .0002, f"{name} 反射朝向与纸偶动作不符")
    require(len({p[2] for p in poses}) > 1 and len({p[4] for p in poses}) > 1,
            f"{name} 纸偶倒影没有升降或转向")


def inspect_walls(name, text, *, legacy=False):
    count = text.count("JC_TEMPLE_WALK pieces=")
    rows = re.findall(r"JC_YUYUAN [^\r\n]+", text)
    expected = "JC_YUYUAN walls=14 modules=344 lime=M_YuyuanLime collision=0 shadow=0"
    require(count and rows == ([] if legacy else [expected] * count),
            f"{name} 灰泥材质、院墙分段、瓦口碰撞或投影异常")
    require("missing usage flag" not in text and "Failed to compile Material" not in text,
            f"{name} 院墙材质未正常编译或实例化")


def inspect_roofs(name, text):
    count = text.count("JC_TEMPLE_WALK pieces=")
    rows = re.findall(r"JC_YANYING [^\r\n]+", text)
    require(count and rows == ["JC_YANYING groups=2 instances=9"] * count,
            f"{name} 步道屋顶投影组或实例缺失")


def inspect_lamps(name, text, *, legacy=False):
    count = text.count("JC_TEMPLE_WALK pieces=")
    rows = re.findall(r"JC_QUANDENG [^\r\n]+", text)
    lamps = "JC_QUANDENG lamps=51 mesh=SM_Quandeng shadow=51 collision=0"
    require(count and rows == ([] if legacy else [lamps]*count),
            f"{name} 石灯实例、近景投影或非碰撞设置异常")


def inspect_apron(name, text, *, crossing=False, legacy=False, jinglan=False, wenjin=False, zhuzi=False, yishi=False, suiying=False, lianguang=False):
    count = text.count("JC_TEMPLE_WALK pieces=")
    rows = re.findall(r"JC_JIANBO [^\r\n]+", text)
    require(sum((legacy,jinglan,wenjin)) <= 1, f"{name} 水镜台材质版本冲突")
    mat = "M_JinglanWater" if jinglan else "M_JianboWater" if legacy else "M_YinglingWater"
    metal = re.findall(r"JC_WENJIN [^\r\n]+", text)
    cast = re.findall(r"JC_ZHUZI [^\r\n]+", text)
    require(not lianguang or suiying, f"{name} 潋光缺少穗影反射")
    require(not suiying or yishi, f"{name} 穗影缺少漪石池底")
    require(not yishi or zhuzi, f"{name} 漪石浅池缺少铸字版本")
    require(not zhuzi or wenjin, f"{name} 铸字缺少嵌铜石板")
    require(cast == (["JC_ZHUZI faces=456 vertices=264 material=M_ZhuziBrass collision=0"] * count
                     if zhuzi else []), f"{name} 铸字几何、材质或碰撞异常")
    if wenjin:
        mat = ("M_LianguangWater" if lianguang else "M_SuiyingWater" if suiying else
               "M_YishiWater" if yishi else "M_WenjinWater")
        expected = ["JC_WENJIN part=rim count=2 material=M_WenjinBrass collision=0",
                    "JC_WENJIN part=tablet count=1 material=M_WenjinStone collision=0"]
        if not zhuzi:
            expected.append("JC_WENJIN part=glyph count=7 material=M_WenjinBrass collision=0")
        require(metal == expected * count,
                f"{name} 水镜台嵌铜材质、笔画或碰撞异常")
    else:
        require(not metal, f"{name} 旧版水镜台混入嵌铜")
    require(count and rows == [f"JC_JIANBO material={mat} size=796x1008 collision=0"] * count,
            f"{name} 水镜台浅水材质、大小或碰撞异常")
    if crossing:
        steps = re.findall(r"JC_JIANBO_STEP slot=(\d+) x=([-\d.]+) y=([-\d.]+)", text)
        require(len(steps) == text.count("JC_JIANBO_STEP ") and len(steps) >= 2, f"{name} 缺少趟水波纹")
        for i,(slot,x,y) in enumerate(steps):
            require(int(slot)==i%2 and abs(float(x))<=393. and abs(float(y))<=499.,
                    f"{name} 趟水波纹位置或更新顺序异常")


def inspect_channels(name, text, *, quying=False, chengli=False, piaoxing=False, huilan=False, shequ=None):
    count = len(re.findall(r"JC_TEMPLE_WALK pieces=", text))
    rows = re.findall(r"JC_SUHEN [^\r\n]+", text)
    if shequ is None:
        shequ = "material=M_ShequWater" in text
    require(not shequ or huilan, f"{name} 涉渠缺少第一渠漂叶与斜波")
    surface = "M_ShequWater" if shequ else "M_ChengliWater" if chengli else "M_QuyingWater" if quying else "M_SuhenWater"
    require(count and rows == [f"JC_SUHEN channels=3 traces=16 material={surface}"] * count,
            f"{name} 三道浅渠、墨迹数量或水面材质异常")
    leaves = re.findall(r"JC_PIAOXING [^\r\n]+", text)
    require(not huilan or piaoxing, f"{name} 第一渠回澜缺少漂叶")
    water = first_ford(text) if shequ else "M_HuilanWater" if huilan else "M_PiaoxingWater"
    stamp = f"JC_PIAOXING channel=-27900 vertices=468 triangles=600 water={water} leaf=M_PiaoxingLeaf collision=0"
    require((not piaoxing or chengli) and leaves == ([stamp]*count if piaoxing else []),
            f"{name} 第一渠漂叶、水纹或碰撞状态异常")


def inspect_quming(name, text, *, enabled=True):
    count = text.count("JC_TEMPLE_WALK pieces=")
    rows = re.findall(r"JC_QUMING [^\r\n]+", text)
    expected = ["JC_QUMING mesh=SM_Quming slots=2 collision=0 shadow=1"] * count if enabled else []
    require(count and rows == expected, f"{name} 山门渠尺、材质槽、碰撞或投影异常")


def canopy_totals(*, jiebai=False, xingye=False, quanbai=False, menbai=False, tingbai=False):
    # One folded evergreen spray drops four faces, as does a folded gold spray.
    # Each entry is a whole bed, in PlantBed order. Fewer than 2**10 subsets.
    totals = {(0, 0)}
    beds = ((1,1),(1,0),(1,1),(1,1),(0,1),(2,0),(2,1),(2,1),(2,1),(1,1))
    for slot, (pine, gold) in enumerate(beds):
        # The juniper at the south entrance has 560 additional folded sprays.
        reduction = pine*4480 + gold*3360 + (560*4 if slot == 6 else 0)
        if (quanbai and slot == 9) or (menbai and slot in (0,3)) or (tingbai and slot == 7):
            reduction += 560*4
        if xingye and slot == 0:
            # The independent leaves stay in Grove at both distances.
            reduction -= 840*4
        if jiebai and slot == 8:
            reduction += 840*4
        totals |= {(count+1, saved+reduction) for count, saved in totals}
    return totals


def inspect_fan_range(name, text, *, enabled=True, travel=False, distant_only=False):
    meshes = re.findall(r'JC_YUANXING [^\r\n]+', text)
    stamp = 'JC_YUANXING patch=1 full=100800 reduced=33600'
    require(meshes == ([stamp] if enabled else []), f"{name} 山门银杏叶片网格未正确配对")
    rows = re.findall(r'JC_YUANXING_LOD [^\r\n]+', text)
    require(enabled or not rows, f"{name} 旧版意外启用杏叶切换")
    if travel:
        states = []
        for row in rows:
            m = re.fullmatch(r'JC_YUANXING_LOD far=([01]) reset=([01]) x=-?\d+ y=-?\d+ fov=\d+\.\d+', row)
            require(m and (m[2] == '1' or (states and m[1] != states[-1])), f"{name} 银杏切换记录异常")
            states.append(m[1])
        # The stealth traversal stays on the avenue, away from the gauge and tree.
        expected = {'1'} if distant_only else {'0', '1'}
        require(set(states) == expected, f"{name} 银杏远近切换与行走路线不符")


def inspect_canopies(name, text, *, jiebai=False, xingye=False):
    valid = canopy_totals(jiebai=jiebai, xingye=xingye, quanbai='JC_QUANBAI trees=' in text,
                          menbai='JC_MENBAI trees=' in text, tingbai='JC_TINGBAI trees=' in text)
    rows = re.findall(r"JC_YUANCUI enabled=(\d+) far=(\d+) beds=(\d+) saved=(\d+) changed=(\d+) reset=(\d+)", text)
    require(rows and rows[0][-1] == '1', f"{name} 未初始化远景树冠")
    previous = None
    closer = farther = False
    for row in rows:
        enabled, far, beds, saved, changed, reset = map(int, row)
        require(enabled == 1 and beds == 10 and 0 <= far <= beds, f"{name} 树冠分组异常")
        require((far, saved) in valid, f"{name} 柏叶和金叶远景面数异常")
        require(reset in (0, 1) and 0 <= changed <= beds, f"{name} 树冠切换数异常")
        if not reset:
            delta = far - previous
            require(0 < changed and abs(delta) <= changed and (changed - delta) % 2 == 0,
                    f"{name} 树冠变化与实际切换不符")
            closer |= delta < 0
            farther |= delta > 0
        previous = far
    require(closer and farther, f"{name} 未覆盖树冠远近双向切换")


def inspect_gate_visibility(name, text):
    first=text.partition("JC_WALK_COMPLETE")[0]
    start=re.findall(r"JC_YUYIN staged=1 casts=(\d+) deferred=(\d+)",first)
    require(len(start)==1, f"{name} 首次进山门未按视距注册植被")
    active,deferred=map(int,start[0])
    shadow=re.search(r"JC_LIANJING trim=1 casts=(\d+) total=40 changed=0 reset=1\b",first)
    require(shadow and active==int(shadow[1]) and 0<active<40 and 0<deferred<=40-active,
            f"{name} 首次植被阴影范围或延后数量异常")
    wakes=re.findall(r"JC_YUYIN_WAKE count=(\d+) x=(-?\d+) y=(-?\d+)",first)
    require(wakes and all(int(n)>0 for n,_,_ in wakes) and sum(int(n) for n,_,_ in wakes)==deferred,
            f"{name} 步道远景植被未全部启用或被重复启用")


def inspect_walk_shadows(name, text):
    rows = re.findall(r"JC_LIANJING trim=(\d+) casts=(\d+) total=(\d+) changed=(\d+) reset=(\d+)", text)
    require(rows and rows[0][-1] == '1', f"{name} 进场时未建立植被投影范围")
    counts = set()
    for trim, count, total, changed, reset in rows:
        require(trim == '1' and total == '40' and 0 < int(count) <= 40, f"{name} 植被投影数异常")
        require(reset == '1' or changed == '1', f"{name} 移动一帧内重建多个植被投影")
        counts.add(int(count))
    require(len(counts) >= 2, f"{name} 行进时未调整植被投影范围")


def inspect_crossing(name, text):
    # Both routes walk from the gate to the stage. Only the first takes the rubbing.
    travel = text.partition("JC_WALK_COMPLETE")[0]
    steps = list(re.finditer(r"JC_WALK stage=([01]) p=X=([-\d.]+) Y=([-\d.]+) Z=([-\d.]+)", travel))
    require([step[1] for step in steps] == ["0", "1"], f"{name} 缺少山门或水镜台步行记录")
    a,b = steps
    require(float(a[2]) < -28020 and abs(float(b[2])+20160) < 35 and abs(float(b[3])) < 35
            and abs(float(b[4])-float(a[4])) < 3, f"{name} 跨渠后未在水镜台地面到达")
    notes = list(re.finditer(r"JC_RUBBING id=0\b[^\r\n]*", travel))
    if name == "run":
        require(len(notes)==1 and notes[0][0]=="JC_RUBBING id=0 count=1 new=1" and
                notes[0].start()<a.start(), "首渠拓印缺失、重复或时序异常")
    else:
        require(not notes, "绕过渠尺时意外收录了拓片")


def inspect_paving(name, text, *, chentong=False, qushi=False, runpo=False):
    strips = re.findall(r"JC_QINGJIE [^\r\n]+", text)
    ground = re.findall(r"JC_TEMPLE_WALK [^\r\n]+", text)
    require(strips and strips == ["JC_QINGJIE strips=10 slabs=1834 triangles=73360"] * len(ground),
            f"{name} 青阶石道缺失、回退或面数异常")
    require(all(re.fullmatch(r"JC_TEMPLE_WALK pieces=\d+ supports=136 ready=1", line) for line in ground),
            f"{name} 步道支撑或组件注册异常")
    edging = re.findall(r"JC_CHENTONG [^\r\n]+", text)
    stamp = "JC_CHENTONG sections=4 edges=6 pieces=318 triangles=17808 material=M_WenjinBrass invalid=0"
    require(edging == ([stamp] * len(ground) if chentong else []),
            f"{name} 铜条材质、接缝数量或网格检查异常")
    caps = re.findall(r"JC_QUSHI [^\r\n]+", text)
    cap_stamp = "JC_QUSHI sections=4 stones=228 triangles=19152 material=M_XiliBank invalid=0"
    require((chentong or not qushi) and caps == ([cap_stamp] * len(ground) if qushi else []),
            f"{name} 渠岸压顶石数量、材质或网格检查异常")
    slopes = re.findall(r"JC_RUNPO [^\r\n]+", text)
    slope_stamp = "JC_RUNPO slopes=228 triangles=5472 material=M_XiliBank invalid=0"
    require((qushi or not runpo) and slopes == ([slope_stamp] * len(ground) if runpo else []),
            f"{name} 浅渠湿坡与岸石未配对或网格检查异常")


def inspect_xingying(name,text,*,enabled=True,anpu=False,lianmai=False,suibo=False,yeying=False):
    builds=text.count("JC_TEMPLE_WALK pieces=")
    rows=re.findall(r"\bJC_XINGYING [^\r\n]+",text)
    material="Yeying" if yeying else "Suibo" if suibo else "Lianmai" if lianmai else "Anpu" if anpu else "Xingying"
    expected=f"JC_XINGYING pond=1 material=M_{material}Water"
    require(builds>0 and rows==([expected]*builds if enabled else []),
            f"{name} 北池银杏倒影材质或作用范围异常")


def inspect_tingwa(name,text,*,enabled=True,tongqin=False):
    builds=text.count("JC_TEMPLE_WALK pieces=")
    rows=re.findall(r"\bJC_TINGWA [^\r\n]+",text)
    expected=("JC_TINGWA tiles=20 mesh=SM_Tongqin voice=S_Tingwa slots=1 collision=0" if tongqin else
              "JC_TINGWA tiles=20 mesh=SM_Tingwa voice=S_Tingwa slots=3 collision=0")
    require(builds>0 and rows==([expected]*builds if enabled else []),
            f"{name} 北院听瓦的数量、声音、材质槽或碰撞异常")


def inspect_chengyan(name,text,*,enabled=True):
    builds=text.count("JC_TEMPLE_WALK pieces=")
    rows=re.findall(r"\bJC_CHENGYAN [^\r\n]+",text)
    expected="JC_CHENGYAN groups=1 galleries=4 material=M_Timber collision=0 shadow=0"
    require(builds>0 and rows==([expected]*builds if enabled else []),
            f"{name} 回廊承檐的数量、材质、碰撞或投影异常")


def inspect_quanyi(name,text,*,enabled=True,lianxi=False,pujing=False,puqing=False,lianpan=False,lianyao=False):
    builds=text.count("JC_TEMPLE_WALK pieces=")
    gauges=re.findall(r"\bJC_QUANYI [^\r\n]+",text)
    material=("M_LianyaoWater" if lianyao else "M_LianpanWater" if lianpan else "M_PuqingWater" if puqing else "M_PujingWater" if pujing else
              "M_LianxiWater" if lianxi else "M_QuanyiWater")
    expected=f"JC_QUANYI gauges=3 others=6 material={material}"
    require(builds>0 and gauges==([expected]*builds if enabled else []),
            f"{name} 南院量泉池的材质、范围或反射绑定异常")


def inspect_pad_motion(name,text,*,enabled=True):
    rows=re.findall(r"\bJC_LIANYAO [^\r\n]+",text)
    expected="JC_LIANYAO pads=42 material=M_LianyaoLeaf collision=0"
    beds=text.count('JC_GARDEN_ZONE zone=walk ')
    require(beds>0 and rows==([expected]*beds if enabled else []),
            f"{name} 量泉浮叶材质、叶片数量或碰撞异常")


def inspect_springs(name, text, *, edition="Baigu", xingmu=False):
    landscape = edition in ("Yunbo", "Yanbo", "Qiuying")
    shoal = landscape or edition == "Xili"
    profiles = re.findall(r"JC_(?:YUNBO|YANBO|QIUYING) [^\r\n]+", text)
    surface = f"M_{edition}Water"
    expected_profiles = [f"JC_{edition.upper()} pools=9 profile=1281x3 material={surface}"] * text.count("JC_TEMPLE_WALK pieces=")
    require(profiles == (expected_profiles if landscape else []), f"{name} 九池远山反射的轮廓纹理或材质异常")
    if shoal:
        edition = "Baigu"
    bark = "M_BaiguBark" if edition == "Baigu" else "M_LintingBark"
    if edition == "Baigu":
        edition = "Hanfang"
    water = {"Qingbo": "M_Spring", "Quanting": "M_QuantingWater", "Baiyin": "M_BaiyinWater",
             "Linting": "M_LintingWater", "Hanfang": "M_HanfangWater"}[edition]
    edges = re.findall(r"JC_XILI [^\r\n]+", text)
    if shoal:
        water = surface if landscape else "M_XiliWater"
        count = text.count("JC_TEMPLE_WALK pieces=")
        expected = "JC_XILI pools=9 stones=714 triangles=39984 bank=M_XiliBank"
        require(count and edges == [expected] * count and text.count("JC_QUANTING_POOLS ") == count,
                f"{name} 分段岸石、浅池材质或注册次数异常")
    else:
        require(not edges, f"{name} 旧版混入溪砾岸石")
    if edition == "Hanfang":
        edition = "Linting"  # Tree meshes, bark and build order are shared.
    legacy = edition == "Qingbo"
    modern = edition in ("Baiyin", "Linting")
    tree = "SM_BaiyinCypress" if modern else "SM_QingboCypress"
    grove = "M_XingmuGrove" if xingmu else f"M_{edition}Grove" if modern else "M_Spray"
    trees = re.findall(r"JC_QINGBO_TREES model=[^\r\n]+", text)
    placements = re.findall(r"JC_BAIYIN_TREES [^\r\n]+", text)
    require(trees and set(trees) == {f"JC_QINGBO_TREES model={tree}"} and
            placements == ["JC_BAIYIN_TREES count=20 nonblocking=20"] * len(trees),
            f"{name} 柏树模型、数量或碰撞异常")
    require(re.findall(r"JC_BAIYIN_GROVE [^\r\n]+", text) == [f"JC_BAIYIN_GROVE material={grove}"],
            f"{name} 树冠材质异常")
    if edition == "Linting":
        require(re.findall(r"JC_LINTING_BARK [^\r\n]+", text) == [f"JC_LINTING_BARK material={bark}"],
                f"{name} 小树树皮材质异常")
        runs = re.findall(r"JC_LINTING_WALK [^\r\n]+", text)
        require(len(runs) == 1, f"{name} 山门植被预生成次数应为一次")
        run = re.fullmatch(r"JC_LINTING_WALK jobs=10 ready_at_entry=(\d+) lead_ms=(\d+\.\d+) "
                           r"workers_ms=(\d+\.\d+) wall_ms=(\d+\.\d+)", runs[0])
        require(run and int(run[1]) <= 10 and max(float(run[2]), float(run[3])) <= float(run[4]),
                f"{name} 山门植被预生成计时或任务数异常")
    leaf = "M_QingboLeaf" if legacy else "M_QuantingLeaf"
    pools = re.findall(r"JC_QUANTING_POOLS [^\r\n]+", text)
    plants = re.findall(r"JC_QUANTING_LILIES [^\r\n]+", text)
    beds = re.findall(r"JC_QUANTING_ZONE zone=walk [^\r\n]+", text)
    require(pools and set(pools) == {f"JC_QUANTING_POOLS count=9 material={water}"},
            f"{name} 浅池数量或水面材质异常")
    expected = "JC_QUANTING_LILIES count=45 mesh=SM_QuantingLily collision=0"
    require(plants == ([] if legacy else [expected] * len(pools)), f"{name} 睡莲数量、模型或碰撞异常")
    require(beds == [f"JC_QUANTING_ZONE zone=walk workers={int(not legacy)} material={leaf}"],
            f"{name} 山门植被材质或生成方式异常")


def inspect_hero(name, text, model="Mingche"):
    # The class default object and spawned characters must agree, including
    # after traversal or retry. A single matching startup record is insufficient.
    rigs = set(re.findall(r"\bJC_PILGRIM mesh=[^\r\n]+", text))
    require(rigs == {f"JC_PILGRIM mesh=SK_ShenTing{model} collision=0"},
            f"{name} 沈汀模型或显示网格碰撞有误，预期 {model}，实际 {sorted(rigs)}")


def inspect_log(name, *markers, zones=("walk", "court")):
    path = PROOF / (name + ".txt")
    modified = path.stat().st_mtime_ns
    require(modified >= DETAIL.stat().st_mtime_ns, f"{name} 早于当前精细地图，请复测")
    if BINARY.exists():
        require(modified >= BINARY.stat().st_mtime_ns, f"{name} 早于当前游戏模块，请复测")
    text = path.read_text(encoding="utf-8", errors="replace")
    for marker in ("LoadMap(/Game/Maps/L_JinCi_Detail)", "LogExit: Exiting.", *markers):
        require(marker in text, f"{name} 缺少 {marker}")
    for error in ("JC_FAIL", ": Error:", "Fatal error:", "missing usage flag", "Failed to compile Material",
                  "JC_GARDEN unavailable", "JC_GARDEN_LIFE"):
        require(error not in text, f"{name} 出现 {error}")
    require("JC_CHILONG meshes=8 collision=0 original=0 preserved=1" in text, f"{name} 盘龙柱显示或碰撞异常")
    inspect_hero(name, text)
    inspect_range(name, text)
    inspect_garden(name, text, zones, puying=True, qiuzhi=True, yeju=True, taijing=True, baishao=True, rongtai=True, xingshao=True, anpu=True, lianmai=True, puji=True, pusui=True, jiebai=True, jianshi=True, taihen=True, yanjie=True, suifeng=True, qutai=True, yuantai=False, shuxing=True, xingye=True, luoxing=True, qucao=True, yeshao=True, baimai=True, puwen=True, lianpan=True)
    if "walk" in zones:
        guards=re.findall(r"JC_QUANBAI trees=[^\r\n]+",text)
        require(guards and all(row=="JC_QUANBAI trees=2 guards=8 camera=0" for row in guards),
                f"{name} 南院两棵柏树的树干阻挡异常")
        gate=re.findall(r"JC_MENBAI trees=[^\r\n]+",text)
        require(gate==["JC_MENBAI trees=4 guards=16 camera=0"]*len(guards),
                f"{name} 山门树干阻挡或镜头通行异常")
        north=re.findall(r"JC_TINGBAI trees=[^\r\n]+",text)
        require(north==["JC_TINGBAI trees=2 guards=8 camera=0"]*len(guards),
                f"{name} 北院柏树和银杏的树干阻挡或镜头通行异常")
        mature=re.findall(r"JC_RANGBAI trees=[^\r\n]+",text)
        require(mature==["JC_RANGBAI trees=2 guards=8 camera=0"]*len(guards),
                f"{name} 北院两株大柏的树干阻挡或重新入院异常")
        require(re.findall(r"JC_RANGBAI_RIND [^\r\n]+",text)==
                ["JC_RANGBAI_RIND bound=1 slot=0"]*text.count("JC_BAIYIN_TREES count="),
                f"{name} 大柏树皮遮挡材质异常")
        bark=re.findall(r"JC_TOULIN beds=[^\r\n]+",text)
        require(bark==["JC_TOULIN beds=5 base=M_ToulinBark"]*text.count("JC_GARDEN_ZONE zone=walk "),
                f"{name} 山门和南北两院五组树干的视线材质未正确绑定")
        inspect_fan_range(name, text)
        inspect_paving(name, text, chentong=True, qushi=True, runpo=True)
        inspect_channels(name, text, chengli=True, piaoxing=True, huilan=True, shequ=True)
        inspect_quming(name, text)
        inspect_roofs(name, text)
        inspect_lamps(name, text)
        inspect_walls(name, text)
        inspect_apron(name, text, crossing=name in ("run","sneak"), wenjin=True, zhuzi=True, yishi=True,
                      suiying=True, lianguang=True)
        if name in ("run","sneak"):
            inspect_paper_motion(name, text)
        inspect_roots(name, text)
        inspect_grass(name, text, puying=True, yeju=True, rongtai=True, pusui=True)
        inspect_springs(name, text, edition="Qiuying")
        require(re.findall(r"JC_JIANYE active=[^\r\n]+",text)==["JC_JIANYE active=1 beds=10"],
                f"{name} 近景叶簇裁剪或分区数量异常")
        if name in ("run","sneak","proof"):
            inspect_quanyi(name,text,lianyao=True)
            inspect_pad_motion(name,text)
            inspect_chengyan(name,text)
            inspect_tingwa(name,text,tongqin=True)
            inspect_xingying(name,text,lianmai=True,suibo=True,yeying=True)
    if MIRE in markers:
        inspect_newt(name, text)
        inspect_tarn(name, text, levels=name in ("portraits","run","sneak"))
    if LINGGUANG in markers:
        inspect_loft(name, text, puppet=XIANYIN)
    if REGALIA in markers:
        inspect_altar(name, text)
    return text


def inspect_dancai(text):
    """Check the full proof route from the lower chamber to the loft."""
    samples = list(re.finditer(
        r'JC_DANCAI materials=(\d+) missing=(\d+) busy=(\d+) requested=(\d+) ms=([\d.]+) frame=(\d+)', text))
    release = re.search(r'JC_DANCAI_RELEASE pending=(\d+) waited=([\d.]+) delta=([\d.]+) entry=(\d)', text)
    require(len(samples) >= 2 and release is not None, "缺少入廊前后的材质状态")
    *batch, door = samples
    warm = batch[0]
    require(all(int(row[4]) <= min(1, int(row[2])) for row in batch)
            and all(int(a[6]) < int(b[6]) for a,b in zip(batch,batch[1:])),
            "入廊前同一帧请求了多个材质")
    total = sum(int(row[4]) for row in batch)
    peak = max(float(row[5]) for row in batch)
    require(warm.start() < door.start() < text.find("JC_RAFTERS ready=1") < release.start()
            < text.find("JC_LOFT_VIEW "), "梁廊加载和预警顺序错误")
    require(int(door[1]) >= 16 and int(door[3]) == 0,
            "未能检查完整的斗拱、栏板和藻井材质")
    require(int(release[1]) == 0 and float(release[2]) <= 1.5 and int(release[4]) == 1,
            "入廊材质仍在等待或机位已离开入口")
    print(f"梁廊预备 {total}，请求帧峰值 {peak} 毫秒，入场待编译 {door[2]}，预警等待 {release[2]} 秒")


def inspect_gate_paint(folder):
    # The first camera can still have placeholder materials during a cold
    # shader build. Read the two door leaves below the HUD, not the sunlit roof.
    from PIL import Image
    with Image.open(folder / "JinCi_Start.png") as image:
        require(image.size == (1400, 850), "鱼沼入场机位尺寸不匹配")
        counts = []
        for x in (15, 1110):
            patch = image.crop((x,160,x+260,440)).convert("RGB")
            counts.append(sum(n for n, rgb in patch.getcolors(260*280) if max(rgb)-min(rgb)>30))
        require(min(counts)>8000, f"鱼沼门扇仍有占位材质，左右像素数 {counts}")
        # The door textures may finish before the water shader. The red
        # facade should reflect below the far shore, clear of the player.
        water = image.crop((577,365,825,445)).convert("RGB")
        warm = sum(n for n,(r,g,b) in water.getcolors(20000) if r-b>15 and r>g)
        require(warm>700, f"鱼沼入场倒影缺失，暖色像素数 {warm}")
        print(f"鱼沼门扇 {counts}，倒影 {warm}")


def inspect_cistern_paint(folder):
    # The high water surface hides the floor and carries the lamp reflections.
    from PIL import Image
    with Image.open(folder / "JinCi_Cistern.png") as image:
        require(image.size == (1400, 850), "听水潭机位尺寸不匹配")
        surface = image.crop((815,441,963,570)).convert("RGB")
        lights = image.crop((525,334,991,372)).convert("RGB")
        blue = sum(n for n,(r,g,b) in surface.getcolors(20000) if b-r>15 and b>25)
        warm = sum(n for n,(r,g,b) in lights.getcolors(20000) if r-b>15 and r>g)
        require(blue>4000 and warm>650, f"听水潭高水位或灯影缺失，水面 {blue}，灯影 {warm}")
        print(f"听水潭水面 {blue}，灯影 {warm}")


def inspect_hall_paint(folder):
    # Check both red lattice panels and the gold figure, above the prompt.
    from PIL import Image
    with Image.open(folder / "JinCi_Hall.png") as image:
        require(image.size == (1400, 850), "圣母殿机位尺寸不匹配")
        counts = []
        for box in ((404,290,545,390), (850,290,991,390), (636,227,696,338)):
            patch = image.crop(box).convert("RGB")
            counts.append(sum(n for n,(r,g,b) in patch.getcolors(20000) if r-b>30 and r>g))
        require(min(counts)>1000, f"圣母殿门扇或神像仍有占位材质，着色像素数 {counts}")
        print(f"圣母殿门扇与神像 {counts}")


def inspect_mountain_paint(folder):
    # The portal can be ready while the trees and the central paving still
    # show fallback surfaces. Sample the same unoccluded patches every run.
    from PIL import Image, ImageChops
    with Image.open(folder / "JinCi_Mountain.png") as image:
        require(image.size == (1400, 850), "山门机位尺寸不匹配")
        canopy = image.crop((444,238,554,320)).convert("RGB")
        green = sum(n for n,(r,g,b) in canopy.getcolors(110*82) if g>r+6 and g>b+4)
        road = image.crop((650,450,920,550)).convert("RGB")
        edges = ImageChops.difference(road.crop((0,0,269,100)),road.crop((1,0,270,100)))
        grain = sum(n for n,rgb in edges.getcolors(269*100) if sum(rgb)>6)
        print(f"山门树冠 {green}，石板纹理 {grain}")
        require(green>800, f"山门树冠缺少植被颜色，绿色像素 {green}")
        require(grain>5500, f"山门石道缺少材质细节，相邻像素变化 {grain}")


def inspect_loft_paint(folder):
    """Reject a valid PNG captured while the loft still shows grey fallback materials."""
    from PIL import Image

    # Fixed 1400 x 850 proof cameras. Sample both sides away from the HUD,
    # puppet and lantern cores. Keep the standard scene checks Pillow-free.
    for name, top, left, right, minimum in (
            ("Rafters", 185, 25, 1020, 2200),
            ("Rain", 480, 45, 1210, 1500)):
        with Image.open(folder / f"JinCi_{name}.png") as image:
            require(image.size == (1400, 850), f"{name} 机位尺寸不匹配")
            def pigment(box, shaded=False):
                patch = image.crop(box).convert("RGB")
                # The fixed right-hand rails sit in shadow. Ignore neutral
                # fallback grey and require cyan in both painted bands.
                dr, db, green = (10, 5, 26) if shaded else (15, 10, 48)
                return sum(n for n, (r, g, b) in patch.getcolors(patch.width*patch.height)
                           if g-r > dr and b-r > db and g > green)

            counts = [pigment((left, top, left+355, top+145))]
            if name == "Rain":
                # The patrolling wing enters the old sample at x=970. It
                # changes with simulation time and is not part of the rail.
                upper = pigment((right, 450, 1395, 510), True)
                lower = pigment((right, 530, 1395, 650), True)
                require(upper >= 320 and lower >= 970,
                        f"Rain 右侧彩绘分带不完整，上下像素数 {[upper, lower]}")
                counts.append(upper+lower)
            else:
                counts.append(pigment((right, top, right+355, top+145)))
            require(min(counts) >= minimum, f"{name} 梁廊彩绘不完整，左右像素数 {counts}")
            print(f"{name} 梁廊彩绘 {counts}")


def inspect_frame(name, started, size=(1400, 850)):
    path = PROOF / f"{name}.png"
    require(path.stat().st_mtime_ns > started, f"{name} 为旧截图")
    data = path.read_bytes()
    require(data[:8] == b"\x89PNG\r\n\x1a\n", f"{name} 的文件头损坏")
    require(struct.unpack(">II", data[16:24]) == size, f"{name} 的分辨率不符")
    pos, payload = 8, False
    while pos + 12 <= len(data):
        size = int.from_bytes(data[pos:pos+4], "big")
        kind = data[pos+4:pos+8]
        end = pos + 8 + size
        require(end + 4 <= len(data), f"{name} 的数据被截断")
        crc = int.from_bytes(data[end:end+4], "big")
        require(zlib.crc32(data[pos+4:end]) == crc, f"{name} 的 PNG 校验失败")
        payload |= kind == b"IDAT" and size > 0
        pos = end + 4
        if kind == b"IEND":
            require(pos == len(data) and payload, f"{name} 缺图像或有未读数据")
            return hashlib.sha256(data).digest()
    raise ValueError(f"{name} 缺少 PNG 结束标记")


FAR_BANK = "JC_CHENGTING bank=SM_ChengtingBank lilies=SM_ChengtingLilies shared_wet=1"
DEW = "JC_DILU mesh=SM_Dilu material=M_DiluBead collision=0"
POND = "JC_YUZHAO meshes=5 water=M_DiluWater leaves=12.00 scale=1.00"
BANK = "JC_TINGYING bank=SM_TaitingBank lilies=SM_YiheLilies wet=1"
MIRE = "JC_MIRE mesh=SK_Futan bones=25 limbs=4 collision=0 faces=317476"
CHENYUAN = "JC_MIRE mesh=SK_Chenyuan bones=25 limbs=4 collision=0 faces=324640"
DEEP = "JC_MIRE mesh=SK_Deep bones=25 limbs=4 collision=0 faces=314108"
WELL = "JC_WELL original=0 ready=1 bents=14 lamps=14 water=-860"
XIANYIN = "JC_XIANYIN body=SM_XianyinBody mask=SM_XianyinMask link=SM_XianyinLink votive=SM_XianyinVotive"
LINGGUANG = "JC_LINGGUANG original=0 ready=1 bays=22 bents=22 rails=2 friezes=22 solid=65 camera=42"
LANGYING = "JC_LANGYING original=0 ready=1 long=2 short=2 edges=28 posts=22 solid=65 camera=42"
JIETAI = "JC_JIETAI shelves=2 depth=224 steps=6"
XISUO = "JC_XISUO gap=320 drop=210 steps=6 strip=120"
OLD_DECK = "JC_LANGYING original=1 solid=40 camera=42"
REGALIA = "JC_REGALIA ready=1 meshes=8 radius=205 source=/Game/Chengyi/"


def inspect_loft(name, text, *, old_loft=False, old_well=False, old_deck=False, puppet=None):
    # The gallery is rebuilt on resume. A correct first visit must not mask
    # wrong woodwork, a stale puppet or extra collision boxes on a retry.
    loft = "JC_LINGGUANG original=1 solid=40 camera=42" if old_loft else LINGGUANG
    well = "JC_WELL original=1" if old_well else WELL
    # Earlier benchmark runs can select a historical cast explicitly.
    expected = [loft, well, "JC_RAFTERS ready=1"]
    marker = r"JIETAI shelves=|XISUO gap=|LINGGUANG |WELL original=|RAFTERS ready=|LANGYING original="
    if not old_loft:
        expected.insert(0, OLD_DECK if old_deck else LANGYING)
    if puppet:
        expected.insert(0, puppet)
        # Court shadow pairs also log their visible body. Keep unfamiliar
        # puppet builds visible to the stale-model check.
        marker += r"|(?!XIANJING )[A-Z]+ body=SM_"
    if old_deck or '-JinCiOldXisuo' in text:
        expected = [line.replace('solid=65 ', 'solid=40 ') for line in expected]
    elif not old_loft:
        expected[:0] = [JIETAI, XISUO]
    events = re.findall(rf"\bJC_(?:{marker})[^\r\n]*", text)
    size = len(expected)
    require(events and len(events) % size == 0, f"{name} 梁廊装配记录不完整")
    for i in range(0, len(events), size):
        require(events[i:i+size] == expected,
                f"{name} 木伶、梁廊构件、碰撞、镜头阻挡或井台异常 {events[i:i+size]}")


def inspect_tarn(name, text, *, water="M_HanguangWater", levels=False):
    carved = water in ("M_HanguangWater", "M_TarnWater")
    flags = "original=0 piers=20 screens=16 supports=51 wet=5" if carved else "original=1 piers=0 screens=0 supports=0 wet=0"
    marker = f"JC_TARN {flags} water={water}"
    rooms = set(re.findall(r"\bJC_TARN original=[^\r\n]+", text))
    require(rooms == {marker}, f"{name} 听水潭构件、湿痕或水面不符 {sorted(rooms)}")
    if levels:
        seen = set(re.findall(r"\bJC_TARN_LINE level=(-?\d+)\b", text))
        require(seen == {"240","110","-30"}, f"{name} 听水潭未覆盖三档水位 {sorted(seen)}")


def inspect_newt(name, text, model="SK_Futan"):
    expected = {"SK_Futan": MIRE, "SK_Chenyuan": CHENYUAN, "SK_Deep": DEEP, "SK_Abyss": "JC_MIRE mesh=SK_Abyss bones=25 limbs=4 collision=0 faces=309158"}
    rigs = set(re.findall(r"\bJC_MIRE mesh=[^\r\n]+", text))
    require(rigs == {expected[model]}, f"{name} 巨鲵模型、骨骼、碰撞或面数不符 {sorted(rigs)}")


def inspect_altar(name, text, *, old_altar=False, old_regalia=False, old_lotus=False, old_zhaoying=False, old_xuanbo=False, old_qiguang=False):
    # Retries rebuild the hall. Match each set in order, including the absence
    # of spill meshes in the original hall, even if lighting stays active.
    events = re.findall(r"\bJC_(?:ALTAR_POST|QIGUANG|ZHAOYING|ALTAR|SANCTUM_HALL|REGALIA|SILL) [^\r\n]*", text)
    altar = ("JC_ALTAR original=1 niche=0 corbels=0 grilles=0" if old_altar else
             "JC_ALTAR original=0 niche=1 corbels=32 grilles=16")
    edition = "Regalia" if old_regalia else "Lotus" if old_lotus else "Xuanbo" if old_xuanbo else "Chengyi"
    idol = REGALIA.replace("/Chengyi/", f"/{edition}/")
    painted = not old_altar and not old_zhaoying
    stone = painted and not old_qiguang
    pieces, batches = ((2975, 25) if old_altar else (834, 28) if stone else
                       (962, 24) if painted else (965, 23))
    expected = []
    if stone:
        expected.append("JC_ALTAR_POST lacquer=18")
        expected.append("JC_QIGUANG steps=80 landings=20 bases=18 dado=18 collision=0")
    if painted:
        expected.append("JC_ZHAOYING beams=28 lamps=14 collision=0")
    expected.extend((altar, f"JC_SANCTUM_HALL pieces={pieces} batches={batches} supports=24 ready=1", idol))
    if not old_altar:
        room = "Qiguang" if stone else "Zhaoying" if painted else "Altar"
        expected.append(f"JC_SILL spill=2 collision=0 tide=/Game/{room}/M_InkPool.M_InkPool")
    require(events and len(events) % len(expected) == 0, f"{name} 内殿装配记录不完整")
    for index, event in enumerate(events):
        target = expected[index % len(expected)]
        require(event == target, f"{name} 内殿装配异常，预期 {target}，实际 {event}")
    require("JC_LIGHT region=sanctuary" in text, f"{name} 缺少内殿光照")


def inspect_court_shadows(name, log, *, legacy=False, travel=False):
    pairs = (("ShengMu_Eaves","YanyingSkirt"), ("ShengMu_Roof","XianjingHall"),
             ("XianDian_Roof","YanyingRoof"), ("North_Pavilion","XianjingNorth"),
             ("South_Pavilion","XianjingSouth"))
    rows = re.findall(r"\bJC_XIANJING [^\r\n]*",log)
    expected = [f"JC_XIANJING body=SM_{body} caster=SM_{shade} collision=0 hidden=1 original=0"
                for body,shade in pairs]
    require(not rows if legacy else sorted(rows)==sorted(expected),f"{name} 庭院投影装配异常")
    if travel:
        states = re.findall(r"\bJC_COURT_SHADE [^\r\n]*",log)
        off, on = "JC_COURT_SHADE visible=0 active=0", "JC_COURT_SHADE visible=1 active=5"
        require(on in states and all(s==(off,on)[i%2] for i,s in enumerate(states)),
                f"{name} 庭院投影离场或恢复异常")


def inspect_west(name,log,*,enabled=True,cezhi=False):
    meshes=re.findall(r"\bJC_XIBAI [^\r\n]+",log)
    keys=[f"Cezhi_0_{side}" if cezhi and i==0 else f"Xibai_0_{side}_{i}"
          for side in (0,1) for i in range(3)]
    south=re.findall(r"\bJC_LANGBAI [^\r\n]+",log)
    if south:
        first="Xizhen_0_0" if any('mesh=SM_Xizhen_0_0 ' in row for row in south) else "Langbai_0_0"
        tips="M_Zhenye" if first=="Xizhen_0_0" and any("tips=M_Zhenye " in row for row in south) else "M_BaixiTips"
        require(enabled and cezhi and sorted(south)==sorted(
            f"JC_LANGBAI mesh=SM_{key} tips={mat} cast=0 collision=0"
            for key,mat in ((first,tips),("Langbai_1_0","M_BaixiTips"))),
            f"{name} 南廊柏林组合异常")
        keys[keys.index("Xibai_0_0_2")]=first
    expected=sorted(f"JC_XIBAI mesh=SM_{key} cast=0 collision=0" for key in keys)
    require(sorted(meshes)==(expected if enabled else []),f"{name} 西柏分区、投影或碰撞异常")


def inspect_outer_crowns(name,log,enabled,*,east=False,yinlin=False,travel=False,cengbai=False):
    expected=[f"JC_YUNBAI mesh=SM_Yunbai_West_{i} tips=M_BaixiTips shadow=1 collision=0" for i in range(2)]
    rows=re.findall(r"\bJC_YUNBAI [^\r\n]+",log)
    require(sorted(rows)==(expected if enabled else []),f"{name} 西墙树冠分区、材质、投影或碰撞异常")
    if travel and yinlin:
        states=re.findall(r"\bJC_YINLIN_RANGE ([^\r\n]+)",log)
        require(set(states)=={"visible=0 hide=0 low=0","visible=1 hide=1 low=0","visible=1 hide=0 low=1"},
                f"{name} 离开庭院、入口遮挡或低枝恢复异常")
    require(not cengbai or (east and not yinlin), f"{name} 层柏分区与隐林版本冲突")
    series="Cengbai" if cengbai else "Yinlin" if yinlin else "Dongbai"
    low=[f"JC_YINLIN low=SM_Yinlin_Ridge_E{i}_Low shadow=0 collision=0" for i in range(2)]
    rows=re.findall(r"\bJC_YINLIN [^\r\n]+",log)
    require(sorted(rows)==(low if yinlin else []) and (east or not yinlin),f"{name} 低枝分区、投影或碰撞异常")
    ridge=[f"JC_DONGBAI mesh=SM_{series}_Ridge_E{i} tips=M_BaixiTips shadow=0 collision=0" for i in range(2)]
    if 'JC_DONGBAI mesh=SM_Lingcui_Ridge_E1 ' in log:
        require(cengbai and '-JinCiOldLingcui' not in log,f"{name} 东岭前排版本不符")
        ridge[1]=ridge[1].replace("SM_Cengbai_","SM_Lingcui_")
    rows=re.findall(r"\bJC_DONGBAI [^\r\n]+",log)
    require(sorted(rows)==(ridge if east else []),f"{name} 殿后柏林分区、材质、投影或碰撞异常")


def inspect_grove(name, log, *, legacy=False, travel=False):
    keys = [f"{i}_{j}" for i in range(3) for j in range(2)]
    expected = [f"JC_BAIXI tile={k} tips=M_BaixiTips shade=SM_BaixiShade_{k} collision=0 old=0"
                for k in keys]
    if 'JC_LINGLAN_GROVE ' in log:
        mesh='SM_Taibai' if 'JC_LINGLAN_GROVE visible=SM_Taibai ' in log else 'SM_Linglan'
        require(not legacy and '-JinCiOldLinglan' not in log and
                not (mesh=='SM_Taibai' and '-JinCiOldTaibai' in log) and
                log.count('JC_LINGLAN_GROVE ')==log.count(f'JC_LINGLAN_GROVE visible={mesh} shade=SM_LinglanShade')==1,
                f"{name} 高台柏树或投影装配异常")
        expected[-1]=expected[-1].replace('SM_BaixiShade_2_1','SM_LinglanShade')
    rows = re.findall(r"\bJC_BAIXI [^\r\n]+",log)
    require(not rows if legacy else sorted(rows)==expected, f"{name} 柏林分区、材质或碰撞异常")
    border = [f"JC_XIUZHI tile={k} collision=0 shadow={int(not k.startswith('Ridge_'))} old=0"
              for k in ("Ridge_E0","Ridge_E1","Ridge_N","South","West_0","West_1")]
    outside = re.findall(r"\bJC_XIUZHI [^\r\n]+",log)
    require(not outside if legacy else sorted(outside)==border, f"{name} 外圈柏林修枝、投影或碰撞异常")
    if travel:
        states = re.findall(r"\bJC_GROVE_SHADE [^\r\n]+",log)
        wanted = [s.replace("JC_COURT_SHADE","JC_GROVE_SHADE").replace("active=5","active=6")
                  for s in re.findall(r"\bJC_COURT_SHADE [^\r\n]+",log)]
        require(states and states==wanted, f"{name} 柏林投影与庭院分区不同步")


HUITAN_POND=POND.replace("M_DiluWater","M_HuitanPool")
HUITAN="JC_HUITAN material=M_HuitanSteps pool=M_HuitanPool wake=M_HuitanWake"


XILAN_POND=POND.replace("M_DiluWater","M_XilanPool")
XILAN=HUITAN.replace("M_HuitanPool","M_XilanPool").replace("M_HuitanWake","M_XilanWake")


QINGWU_POND=XILAN_POND.replace('M_XilanPool','M_QingwuPool')
QINGWU=XILAN.replace('M_Xilan','M_Qingwu')
YINGBO_POND=QINGWU_POND.replace('M_QingwuPool','M_YingboPool')
YINGBO=QINGWU.replace('M_Qingwu','M_Yingbo')


def inspect_bank(log, *, huitan=None, split=False, travel=False, xilan=False, chuiman=False, wangchi=False, qingwu=False, shuihen=None, yingbo=False, shenqing=False, pingshi=False, jiaodun=False, beidun=False, beipu=False, xidun=False, xiyi=False, xijue=False):
    parts = re.findall(r"\bJC_(?:TINGYING|DILU|CHENGTING|YUZHAO) [^\r\n]*", log)
    shoreline=re.findall(r"\bJC_HUITAN [^\r\n]*",log)
    require(not shenqing or shuihen, "渗青需要岸墙水位材质")
    require(not pingshi or (shenqing and '-JinCiOldPingshi' not in log), "平石需要渗青和新版岸墙")
    if shuihen is not None:
        stone = "M_PingshiStone" if pingshi else "M_ShenqingStone" if shenqing else "M_ShuihenStone" if shuihen else "M_TaitingStone"
        loads = re.findall(r"\bJC_SHUIHEN stone=[^\r\n]+", log)
        require(loads == [f"JC_SHUIHEN stone={stone} dynamic=1"] * (len(parts)//4), "鱼沼岸墙水位材质异常")
    if huitan is None:
        huitan=bool(shoreline)
    require(not xilan or huitan,"细澜缺少浅阶衔接")
    require(not qingwu or (xilan and wangchi),"轻舞缺少细澜或望池")
    require(not yingbo or qingwu,"映波缺少轻舞风纹")
    pond=YINGBO_POND if yingbo else QINGWU_POND if qingwu else XILAN_POND if xilan else HUITAN_POND if huitan else POND
    expected_water=YINGBO if yingbo else QINGWU if qingwu else XILAN if xilan else HUITAN
    if yingbo and 'JC_HUITAN material=M_HuitanSteps_Jielan ' in log:
        require('JC_PUZHAO pair=1' in log and '-JinCiOldJielan' not in log, '阶澜水面与版本不一致')
        expected_water=expected_water.replace('M_HuitanSteps','M_HuitanSteps_Jielan')
    elif yingbo and 'JC_HUITAN material=M_HuitanSteps_Jierong ' in log:
        require('JC_TINGZHAO pair=1' in log and not any(flag in log for flag in
                ('-JinCiOldJierong','-JinCiOldChengjie','-JinCiOldZhaojie')), '融阶材质版本异常')
        expected_water=expected_water.replace('M_HuitanSteps','M_HuitanSteps_Jierong')
    elif yingbo and 'JC_HUITAN material=M_HuitanSteps_Zhaojie ' in log:
        require('-JinCiOldZhaojie' not in log,'照阶回退无效')
        expected_water=expected_water.replace('M_HuitanSteps','M_HuitanSteps_Zhaojie')
    require(not chuiman or (split and xilan),"垂蔓缺少分岸或细澜")
    crest=re.findall(r"\bJC_WANGCHI [^\r\n]+",log)
    require(crest==(['JC_WANGCHI mesh=SM_WangchiBank wet=1 cast=1 collision=0']*(len(parts)//4) if wangchi else []),
            "望池模型、水位或碰撞异常")
    layers=re.findall(r"\bJC_WANGCHI_RANGE visible=(\d) high=(\d) full=(\d) near=(\d)",log)
    require(bool(layers)==wangchi and all(sum(map(int,row[1:]))==int(row[0]) for row in layers),
            "池岸重复显示或完全缺失")
    if wangchi and travel:
        require(any(r[1]=='1' for r in layers) and any(r[2]=='1' for r in layers) and
                any(r[3]=='1' for r in layers) and any(r[0]=='0' for r in layers),"缺少池岸切换记录")
    family='Chuiman' if chuiman else 'Fenan'
    bank=BANK.replace('SM_TaitingBank',f'SM_{family}0') if split else BANK
    vines=re.findall(r"\bJC_CHUIMAN [^\r\n]+",log)
    require(vines==([f'JC_CHUIMAN tile={i} leaf=M_ChuimanLeaf' for i in range(8)]*(len(parts)//4) if chuiman else []),"垂蔓叶材质或分段不匹配")
    tiles=re.findall(r"\bJC_FENAN [^\r\n]+",log)
    expected=[f"JC_FENAN mesh=SM_{family}{i} wet=1 cast=1 collision=0" for i in range(8)]
    if any('SM_Puxian' in row for row in tiles):
        require(chuiman and '-JinCiOldPuxian' not in log and 'JC_QIBO pair=1' in log,
                "蒲弦岸段与水面版本不符")
        expected[4]="JC_FENAN mesh=SM_Puxian4 wet=1 cast=1 collision=0"
    if jiaodun or any('SM_Jiaodun' in row for row in tiles):
        require(pingshi and 'SM_Puxian4' in expected[4] and '-JinCiOldJiaodun' not in log and
                'JC_NANLAN pair=1' in log and '-JinCiOldYanan' not in log, "角墩岸段与水位版本不符")
        expected[1]="JC_FENAN mesh=SM_Jiaodun1 wet=1 cast=1 collision=0"
    elif any('SM_Yanan' in row for row in tiles):
        require('SM_Puxian4' in expected[4] and '-JinCiOldYanan' not in log and 'JC_NANLAN pair=1' in log,
                "岩岸分区与鱼沼版本不符")
        expected[1]="JC_FENAN mesh=SM_Yanan1 wet=1 cast=1 collision=0"
    rush=beipu or any('SM_Beipu' in row for row in tiles)
    if rush or beidun or any('SM_Beidun' in row for row in tiles):
        require('SM_Jiaodun1' in expected[1] and '-JinCiOldBeidun' not in log and
                '-JinCiOldDonggen' not in log, "东北岸砌石与角墩版本不符")
        expected[3]="JC_FENAN mesh=SM_Beidun3 wet=1 cast=1 collision=0"
    if rush:
        require('-JinCiOldBeipu' not in log,"北蒲版本不符")
        for i in (3,7):
            expected[i]=f"JC_FENAN mesh=SM_Beipu{i} wet=1 cast=1 collision=0"
    if xiyi or "JC_XIYI pair=" in log:
        require("-JinCiOldXiyi" not in log and "SM_Xidun0" in log and
                re.findall(r"\bJC_XIYI pair=(\d+)", log)==["1"]*(len(parts)//4),
                "西漪静水或脚步水材质缺失")
    if xidun or any('SM_Xidun' in row for row in tiles):
        require(rush and '-JinCiOldXidun' not in log,"西墩版本不符")
        bank=bank.replace("SM_Chuiman0","SM_Xidun0")
        for i in (0,2):
            expected[i]=f"JC_FENAN mesh=SM_Xidun{i} wet=1 cast=1 collision=0"
    if xijue or any('SM_Xijue' in row for row in tiles):
        require("SM_Xidun0" in log and "JC_XIYI pair=1" in log and '-JinCiOldXijue' not in log,
                "西蕨分区版本不符")
        for i in (2,5):
            expected[i]=f"JC_FENAN mesh=SM_Xijue{i} wet=1 cast=1 collision=0"
    require(tiles==(expected*(len(parts)//4) if split else []),"鱼沼岸段缺件、水位或投影异常")
    states=re.findall(r"\bJC_FENAN_RANGE visible=(\d) far=(\d) shown=(\d+)",log)
    for visible,far,count in states:
        require(split and count==('8' if visible=='1' and far=='0' else '0'),"鱼沼岸段显隐异常")
    if travel:
        require(any(s[0]=='0' for s in states) and any(s[0]=='1' for s in states),"鱼沼岸段缺少出入记录")
    require(parts and parts == [bank, DEW, FAR_BANK, pond] * (len(parts)//4) and
            shoreline==([expected_water]*(len(parts)//4) if huitan else []) and
            not (huitan and "JC_QIANJIE " in log),
            "鱼沼模型、水线或水面材质装配异常")

def inspect_qianjie(name,log, *, enabled=True):
    event="JC_QIANJIE material=M_QianjieWater pool=M_DiluWater"
    rows=re.findall(r"\bJC_QIANJIE [^\r\n]+",log)
    require(rows==([event] if enabled else []),f"{name} 浅水折射材质或主池异常")


def inspect_stairs(name,log, *, enabled=True):
    actual = re.findall(r"\bJC_TABO_STAIR [^\r\n]+",log)
    wanted = [f"JC_TABO_STAIR x={x}.0 half=125.0 width=840.0 collision=0" for x in (-3125,3125)]
    require(actual==(wanted if enabled else []),f"{name} 鱼沼踏步水面缺失、尺寸或碰撞异常")


def inspect_lianbo(name, log, *, enabled=True, travel=False, deferred=True):
    layer=re.findall(r"\bJC_LIANBO [^\r\n]+",log)
    variant="Shoulan" if deferred else "Lianbo"
    expected=[f"JC_LIANBO sheet=M_{variant} x=1450.0 y=1925.0 lift=0.75 collision=0"] if enabled else []
    require(layer==expected,f"{name} 入水倒影位置、材质或碰撞异常")
    if travel:
        changes=re.findall(r"\bJC_LIANBO_SHOW active=(\d) tide=([-\d.]+)",log)
        require(len(changes)>=2 and len(changes)%2==0,f"{name} 缺少倒影启停")
        for i,(active,height) in enumerate(changes):
            in_water=-700<float(height)<-219
            require(int(active)==in_water==(i%2==0),f"{name} 局部倒影与水位不符")


def inspect_chulan(name, log, *, enabled=True):
    roofs=re.findall(r"\bJC_CHULAN [^\r\n]+",log)
    expected=["JC_CHULAN roof=SM_Chulan top=-214.13 collision=0"] if enabled else []
    require(roofs==expected,f"{name} 侧洞瓦顶数量、高度或碰撞异常")


def inspect_shixi(name, log, *, enabled=True):
    groups = re.findall(r"\bJC_SHIXI [^\r\n]+",log)
    require(len(groups)==(8 if enabled else 0),f"{name} 岸脚网格装配数量异常")
    tops=[]
    for i,row in enumerate(groups):
        match=re.fullmatch(rf"JC_SHIXI mesh=SM_Shixi{i} top=(-\d+\.\d+) collision=0",row)
        require(match and -680<float(match[1])<-605,f"{name} 岸脚高度、顺序或碰撞异常")
        tops.append(float(match[1]))
    return tops


def inspect_yingui(name, log, *, enabled=True):
    groups = re.findall(r"\bJC_YINGUI [^\r\n]+",log)
    layout = ("JC_YINGUI entry=X=1450.000 Y=2130.000 Z=-700.000 "
              "exit=X=1450.000 Y=1890.000 Z=-700.000 range=174 "
              "arch=X=1450.000 Y=2225.000 Z=-700.000 lamps=2")
    require(groups==([layout] if enabled else []),f"{name} 侧洞门位、回程落点或交互范围异常")


def inspect_tingpu(name, log, *, enabled=True, flowers=False, ranges=False, shuye=False):
    mesh="Shuye" if shuye else "Suijing" if ranges else "Zesui" if flowers else "Tingpu"
    groups = re.findall(r"\bJC_TINGPU [^\r\n]+",log)
    require(len(groups)==(4 if enabled else 0),f"{name} 阶脚水草装配数量异常")
    tops=[]
    for i,row in enumerate(groups):
        match=re.fullmatch(rf"JC_TINGPU mesh=SM_{mesh}{i} top=(-\d+\.\d+) collision=0",row)
        require(match and -680<float(match[1])<-605,f"{name} 水草高度、顺序或碰撞异常")
        tops.append(float(match[1]))
    return tops


def inspect_liumo(name,log,*,collect=False):
    assets=re.findall(r"\bJC_LIUMO [^\r\n]+",log)
    require(assets==["JC_LIUMO atlas=1 plates=6 silk=3"],f"{name} 拓印图集或纸面材质未完整装配")
    if collect:
        record=log.partition("JC_POSTSCRIPT pages=6 replay=0")[0]
        for i in range(6):
            hit=record.find(f"JC_RUBBING id={i} count={i+1} new=1")
            ink=record.find(f"JC_LIUMO_PAPER id={i} ink=1 visible=1")
            require(0<=hit<ink,f"{name} 第 {i+1} 处拓印缺失、未显示或早于收集")
            if i<5:
                require(ink<record.find(f"JC_RUBBING id={i+1} "),f"{name} 纸面印迹延迟到下一处")


def inspect_liumo_restore(log):
    inspect_liumo("archive-Resume",log)
    events=re.findall(r"\bJC_LIUMO_PAPER id=(\d+) ink=(\d+) visible=(\d+)",log)
    # Load the two-page auto slot, then the older one-page manual slot, then F9.
    require(events[:4]==[('0','1','1'),('1','1','1'),('1','0','1'),('1','1','1')],
            "自动档、手动档与 F9 切换时纸面印迹未跟随旅程")


def inspect_gongji(name, log, *, enabled=True, revisit=False):
    installed=re.findall(r"\bJC_GONGJI [^\r\n]+",log)
    expected=["JC_GONGJI mesh=SM_GongjiFlight flights=4 aligned=100 collision=0"] if enabled else []
    require(installed==expected,f"{name} 白阶拱基、踏步对齐或碰撞异常")
    if revisit:
        # The isolated return test places the runner 95 cm west of the stand.
        # Check both uses and the actual landing against NearPage's 175 cm range.
        uses=list(re.finditer(r"\bJC_RUBBING id=3 count=(\d+) new=(\d+)\b",log))
        require([m.groups() for m in uses]==[('4','1'),('4','0')],f"{name} 飞梁桥墩拓印缺失或重复计数")
        step=re.search(r"\bJC_STEP 28 X=([-\d.]+) Y=([-\d.]+) Z=([-\d.]+)",log)
        require(step and 0<=log.find('JC_DRAINED')<uses[0].start()<uses[1].start()<step.start(),
                f"{name} 飞梁桥墩回访时序异常")
        x,y,z=map(float,step.groups())
        require((x-1720)**2+(y+1900)**2+(z+610)**2<175**2 and abs(z+610)<5,
                f"{name} 白阶拓印落点偏离池底或超出交互范围")


def inspect_south_grass(log,old):
    inspect_cap_grass(log,False)
    require('-JinCiNanxiStudy' in log and ('-JinCiOldNanxi' in log)==old,'south grass variant')
    rows=re.findall(r'JC_NANXI i=(\d+) x=(\S+) y=(\S+) roots=(\d+) tips=(\d+) low=(\S+) '
                    r'high=(\S+) gap=(\S+) rim=(\S+) bad=(\d+)',log)
    require('JC_NANXI_BLOCK' not in log and log.count('JC_NANXI ')==len(rows)==(0 if old else 11),
            'south grass count or stone penetration')
    sites=((-2977.75,-452,40),(-2991.5,-662,30),(-3046,-478.6,20),(-3017,-478.6,20),
           (-2977.75,-578,30),(-3046,-785.5,20),(-3017,-785.5,20),(-2969.25,-1019.5,30),
           (-2991.5,-993,20),(-2969.25,-1211.26,30),(-3032,-1092.5,20))
    for i,(row,site) in enumerate(zip(rows,sites)):
        j,x,y,roots,tips,low,high,gap,rim,bad=map(float,row)
        require(i==j and (x,y,roots)==site and roots==tips and bad==0,'south reeds at '+str(i))
        width=1.75 if x==-2977.75 else 1. if x==-2991.5 else 1.44 if x==-2969.25 else 1.4
        require(130<low<152 and 158<high<225 and 130<gap<560 and 0<rim<width,
                'socket or stone clearance at '+str(i))
    if rows:
        print('south pockets',len(rows),'blades',sum(int(r[3]) for r in rows),
              'wind clearance',min(float(r[7]) for r in rows))


def inspect_cap_grass(log,old):
    require('-JinCiLanxiStudy' in log and ('-JinCiOldLanxi' in log)==old,'cap variant')
    require(log.count('JC_YINPU material=')==1 and
            'JC_YINPU material=M_YejuLeaf tris=27424 roots=375 tips=360 invalid=0 collision=0' in log,
            'west reed mesh or collision')
    rows=re.findall(r'JC_LANXI x=(\S+) y=(\S+) roots=(\d+) tips=(\d+) rim=(\S+) '
                    r'stem=(\S+) spread=(\S+) half=(\S+)',log)
    require(log.count('JC_LANXI ')==len(rows)==(0 if old else 3),'cap pocket count')
    # Each strip lies between opposite vertical faces. The final strip
    # runs beside beveled pavers that reach 153 cm at the highest point.
    sites=((-2998,662,30,1.,151.5),(-3037,662,20,1.,151.5),(-3061.25,526,20,.75,153.))
    for row,(cx,cy,n,width,top) in zip(rows,sites):
        x,y,roots,tips,rim,stem,spread,half=map(float,row)
        require((x,y)==(cx,cy) and roots==tips==n,'cap site or blade count')
        require(0<stem<rim<width and top+.3<spread<top+1.1 and 10<half<32,'cap clearance')
    if rows:
        print('cap reed pockets',len(rows),'blades',sum(int(row[2]) for row in rows))


def inspect_west_grass(log,old):
    rows=re.findall(r'JC_XIWEI i=(\d+) x=(\S+) y=(\S+) size=(\S+) vertices=(\d+) '
                    r'dx=(\S+) low=(\S+) high=(\S+) invalid=(\d+)',log)
    if old:
        require(not rows,'new roots on old course')
        return
    sites=(623.,758.,795.,929.,1118.,1164.,1307.,1483.,1524.,1646.)
    require(len(rows)==len(sites),'west seam count')
    for j,row in enumerate(rows):
        index,x,y,size,count,dx,low,high,bad=map(float,row)
        require(index==j and y==sites[j] and x==(-3061.25 if j<4 else -3074.70),
                'off joint '+str(j))
        require(count==(264 if j%3==1 else 132) and 10<size<27 and 0<dx<.55 and
                153.4<low<154 and 157<high<185 and bad==0,'invalid stems '+str(j))
    print('west seam',len(rows),sum(int(r[4]) for r in rows),'vertices')


def inspect_baijie(name, log, *, enabled=True, jiaopu=False, xiguang=None):
    installed = re.findall(r"\bJC_BAIJIE [^\r\n]+",log)
    expected = ["JC_BAIJIE flights=4 aligned=100"] if enabled else []
    require(installed==expected, f"{name} 四处白阶装配或原碰撞对齐异常")
    pair=re.findall(r"\bJC_JIAOPU [^\r\n]+",log)
    if xiguang is None:
        xiguang='JC_JIAOPU walk=SM_XiguangWalkways ' in log
    if jiaopu or pair or xiguang:
        walk='Xiguang' if xiguang else 'Jiaopu'
        stone='Shouyan' if 'JC_JIAOPU stone=SM_ShouyanStone ' in log else 'Jiaopu'
        require(stone!='Shouyan' or (xiguang and '-JinCiOldShouyan' not in log),
                f"{name} 收沿石台与西阶不配套")
        require(not xiguang or '-JinCiOldXiguang' not in log,f"{name} 西阶对照组混用")
        require(enabled and '-JinCiOldJiaopu' not in log and pair==[
            f"JC_JIAOPU stone=SM_{stone}Stone collision=0",
            f"JC_JIAOPU walk=SM_{walk}Walkways collision=0 aligned=100"],
            f"{name} 角铺石台与步道不成对或碰撞异常")


def inspect_zemai(name, log, *, enabled=True, contact=False, arch=False, tracks=False):
    bound = re.findall(r"\bJC_ZEMAI [^\r\n]+",log)
    material = "M_NizongBed" if tracks else "M_GongyingBed" if arch else "M_QianhenBed" if contact else "M_ZemaiBed"
    if 'JC_JIEYI bed=' in log:
        require(tracks and log.count('JC_JIEYI bed=')==log.count('JC_JIEYI bed=M_JieyiBed')==1 and
                'JC_CHIHEN bed=' not in log and '-JinCiOldChihen' not in log and
                '-JinCiOldJieyi' not in log and '-JinCiOldJiechu' not in log,
                f"{name} 阶下浅水材质未正确挂接")
        material="M_JieyiBed"
    elif 'JC_CHIHEN bed=' in log:
        require(tracks and log.count('JC_CHIHEN bed=M_ChihenBed')==1 and
                '-JinCiOldChihen' not in log, f"{name} 柱脚浅水未正确挂接")
        material="M_ChihenBed"
    expected = [f"JC_ZEMAI bed={material} top=-700.0 walkable=1 bound=1"] if enabled else []
    require(bound==expected, f"{name} 鱼沼池底材质、高度或碰撞查询异常")


def inspect_yurun(name, log, *, enabled=True):
    bound = re.findall(r"\bJC_YURUN [^\r\n]+",log)
    expected = ["JC_YURUN surfaces=3 material=M_YurunStone"] if enabled else []
    require(bound==expected, f"{name} 飞梁石材实例绑定异常")


def inspect_zhijin(name, log, *, enabled=True, travel=False, hud=None):
    signs = re.findall(r"\bJC_ZHIJIN [^\r\n]+", log)
    expected = ["JC_ZHIJIN seals=3 triangles=2728 collision=0"] if enabled else []
    require(signs == expected, f"{name} 桥心铜嵌缺失或碰撞异常")
    states = re.findall(r"\bJC_ZHIJIN_SHOW [^\r\n]+", log)
    for i, state in enumerate(states):
        valid = ["visible=0 open=0","visible=0 open=1"] if i%2 else ["visible=1 open=1"]
        require(enabled and state.partition(" ")[2] in valid, f"{name} 水位或桥面显示顺序异常")
    if travel:
        require(len(states)>=3 and 0<=log.find("JC_DRAINED")<log.find("JC_ZHIJIN_SHOW"),
                f"{name} 退水和支线折返时铜嵌状态异常")
    if hud is not None:
        panels = re.findall(r"\bJC_ZHIJIN_HUD [^\r\n]+",log)
        require(panels==[f"JC_ZHIJIN_HUD mask={i}" for i in hud],f"{name} 桥心任务栏状态异常")
        if hud:
            # A fixed camera starts in the drained state. Its frame-zero HUD
            # can paint before the first UpdatePieces. Check both before warm-up.
            if "JC_BENCH point=fork open=1 input=0 save=0" in log and not travel:
                initial = re.findall(r"\[\s*([01])\]LogTemp: Display: JC_ZHIJIN_(?:HUD mask=0|SHOW visible=1 open=1)\b", log)
                require(states==["JC_ZHIJIN_SHOW visible=1 open=1"] and len(initial)==2,
                        f"{name} 桥心启动时未就绪")
            else:
                require(states and log.find("JC_ZHIJIN_SHOW")<log.find("JC_ZHIJIN_HUD"),
                        f"{name} 任务栏提前显示")


def inspect_fenting(name, log, *, enabled=True,genpan=False,xiye=False,zhiya=False,genzuo=False,tairang=False,donggen=False):
    if donggen:
        north=re.findall(r"\bJC_DONGGEN [^\r\n]+",log)
        require(tairang and '-JinCiOldDonggen' not in log and
                north==['JC_DONGGEN mesh=SM_Donggen_6 slots=5 collision=0 cast=0'] and
                'JC_LINGLAN_GROVE visible=SM_Taibai ' in log,f"{name} 东北柏根分区异常")
    require(not tairang or (genzuo and '-JinCiOldTairang' not in log),f"{name} 苔壤版本异常")
    if genzuo:
        tile='Tairang' if tairang else "Genzuo"
        east=re.findall(r"\bJC_GENZUO [^\r\n]+",log)
        require(enabled and zhiya and '-JinCiOldGenzuo' not in log and
                east==[f'JC_GENZUO mesh=SM_{tile}_8 slots=5 collision=0 cast=0'],f"{name} 东南根床分区异常")
    beds=re.findall(r"\bJC_GENPAN [^\r\n]+",log)
    series='Zhiya' if zhiya else 'Xiye' if xiye else 'Genpan'
    tiles=[f"JC_GENPAN mesh=SM_{series}_{i} cast=0 collision=0" for i in range(3)]
    require(beds==(tiles if genpan or xiye or zhiya else []),f"{name} 根盘分区、投影或碰撞异常")
    rows = re.findall(r"\bJC_FENTING [^\r\n]+", log)
    expected = ["JC_FENTING tiles=8 collision=0 originals=0"] if enabled else []
    require(rows == expected, f"{name} 庭院地被分区、碰撞或原网格状态异常")


def inspect_yindeng(name, log, *, enabled=True):
    rows = re.findall(r"\bJC_YINDENG(?:_SKIP)? [^\r\n]+", log)
    expected = ["JC_YINDENG lamps=2 arches=2 mouth=39.0 passage=178.0"] if enabled else []
    require(rows == expected, f"{name} 水宫入口灯光或门套异常")


def inspect_cenglu(name,log, *, enabled=True):
    rows=re.findall(r"\bJC_CENGLU [^\r\n]+",log)
    expected=["JC_CENGLU mesh=SM_Cenglu slopes=M_LanxiuHills collision=0 original=0"]
    require(rows==(expected if enabled else []),f"{name} 侧坡显示、材质或碰撞异常")


def inspect_qingdai(name,log, *, enabled=True, travel=False):
    rows=re.findall(r"\bJC_QINGDAI [^\r\n]+",log)
    expected=["JC_QINGDAI tails=3 triangles=6768 collision=0 material=M_Qingdai"]
    require(rows==(expected if enabled else []),f"{name} 献殿青带的数量、材质或碰撞异常")
    visible=re.findall(r"\bJC_QINGDAI_SHOW visible=(\d)",log)
    require(bool(visible)==enabled and (not enabled or visible[0]=='1'),f"{name} 献殿青带显示异常")
    if travel and enabled:
        require('0' in visible and '1' in visible[visible.index('0')+1:],f"{name} 青带离开或回访异常")
        start=log.find('JC_FENGSUI_USE upper=0')
        require(start>=0,f"{name} 未记录首次乘风")
        require(log.rfind('JC_QINGDAI_SHOW visible=1',0,start)>log.rfind('JC_QINGDAI_SHOW visible=0',0,start),
                f"{name} 首次乘风前青带未显示")


def inspect_fengsui(name,log, *, enabled=True, travel=False, socket=False):
    expect=["JC_FENGSUI site=0 triangles=15816 collision=0 material=M_Fengsui",
            "JC_FENGSUI site=1 triangles=14976 collision=0 material=M_Fengsui",
            "JC_FENGSUI_REPLACED discs=6 arrows=10 path=3"]
    if 'JC_FENGJIN site=' in log:
        hems=re.findall(r"\bJC_FENGJIN site=[^\r\n]+",log)
        require(enabled and '-JinCiOldFengjin' not in log and
                hems==[f"JC_FENGJIN site={i} bound=1 invalid=0" for i in (0,1)],
                f"{name} 风眼卷边或材质绑定异常")
        expect[:2]=["JC_FENGSUI site=0 triangles=21640 collision=0 material=M_Fengjin",
                    "JC_FENGSUI site=1 triangles=20800 collision=0 material=M_Fengjin"]
    if socket or "JC_FENGZUO " in log:
        require(enabled and "JC_FENGJIN site=" in log and "-JinCiOldFengzuo" not in log and
                re.findall(r"\bJC_FENGZUO [^\r\n]+",log)==
                ["JC_FENGZUO stones=16 keys=8 leaves=14 tris=5880 invalid=0"],
                f"{name} 风眼石座、铜扣或叶脉异常")
        expect[0]="JC_FENGSUI site=0 triangles=26680 collision=0 material=M_Fengjin"
    parts=re.findall(r"\bJC_FENGSUI(?:_REPLACED|_SKIP)? [^\r\n]+",log)
    require(parts==(expect if enabled else []),f"{name} 风眼装配、碰撞或白盒替换异常")
    if travel:
        events=re.findall(r"\bJC_FENGSUI_USE [^\r\n]+",log)
        require(events==["JC_FENGSUI_USE upper=0 seconds=2.25 signs=2",
                         "JC_FENGSUI_USE upper=1 seconds=2.65 signs=2"],f"{name} 风眼乘风顺序或时长异常")
        require(log.find("JC_FENGSUI_USE upper=0")<log.find("JC_DRAINED")<log.find("JC_FENGSUI_USE upper=1"),
                f"{name} 风眼退水时序异常")


def inspect_yuanjie(name,log):
    near=next((label for label in ('HuitanSteps_Jielan','HuitanSteps_Jierong','HuitanSteps_Zhaojie')
               if f'JC_HUITAN material=M_{label} ' in log), 'HuitanSteps')
    # The two keyboard routes enter from the hall, cross the warning band
    # on foot, fall in and return to the hall. No far material during a wake.
    far=False
    switches=0
    landing=False
    for record in re.findall(r"\bJC_(?:YUANJIE|TABO) [^\r\n]+",log):
        if record.startswith("JC_YUANJIE "):
            if far:
                require(re.fullmatch(rf"JC_YUANJIE far=0 material=MID_M_{near}_\d+ wake=[01]",record),
                        f"{name} 浅水未恢复近景折射")
            else:
                require(record=="JC_YUANJIE far=1 material=M_YuanjieSteps wake=0",
                        f"{name} 浅水远景材质或波纹状态异常")
            far=not far
            switches+=1
        elif "active=1" in record:
            require(switches>=2 and not far,f"{name} 浅水交互前未切回折射")
            landing=landing or "slot=0 " in record
    require(landing and switches>=3,f"{name} 浅水缺少远近切换、入水或返回")


def inspect_wake(name,log, *, rendered=True):
    records=re.findall(r"\bJC_TABO slot=(-?\d+) warning=([01]) wet=([01]) tide=([-\d.]+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) active=([01]) bound=([01])",log)
    require(records and len(records)==log.count("JC_TABO "),f"{name} 鱼沼波纹记录缺失")
    resident='JC_YINPU_WATER material=MID_M_YingboWake_' in log
    if resident:
        counts=re.findall(r'JC_YINPU_POOL rings=([0-4])',log)
        require(len(counts)==len(records) and all((n!='0')==(r[-2]=='1') for n,r in zip(counts,records)),
                f"{name} 常驻水面事件与波纹数量不一致")
    warning=impact=stride=clear=False
    for slot,warn,wet,level,x,y,z,active,bound in records:
        edge=max(abs(float(x)),abs(float(y)))
        require((bound=="1")==(rendered and (resident or active=="1")),f"{name} 鱼沼波纹材质切换异常")
        if warn=="1":
            require(edge>=3000 and wet=="0" and ((slot in ("1","2","3") and active=="1") or
                    (slot=="-1" and active=="0" and warning)),f"{name} 鱼沼岸边提前计时")
            warning=True
        if wet=="1":
            require(edge<3000 and float(z)-85<float(level)+.06,f"{name} 鱼沼离水后仍在计时")
            if slot=="0":
                impact=impact or warning
            elif slot in ("1","2","3"):
                stride=stride or impact
        elif stride and active=="0":
            clear=True
    require(warning and impact and stride and clear,f"{name} 鱼沼缺少预警、入水、行进或复位")


def inspect_pond(log):
    water = re.findall(r"JC_POND tide=(-?[0-9.]+) submerged=(\d+) lilies=(\d+)", log)
    high, low = ("125.00", "3", "1"), ("-830.00", "0", "0")
    require(all(event in (high, low) for event in water), "鱼沼水位与桥体、浮叶显隐不匹配")
    changes = [event for i, event in enumerate(water) if i == 0 or event != water[i-1]]
    require(changes[:3] == [high, low, high], "鱼沼退水或恢复顺序错误")


PORTICO = "JC_PORTICO meshes=6 lotus_proxy=0 blocker=1 lamp=1"


def inspect_portico(log, views):
    keys = ["JinCi_" + s for s in ("Shut", "Ajar", "Passage")]
    require(all(k in views for k in keys) and len({views[k] for k in keys}) == 1,
            "圣母殿门前机位不符")
    require(re.findall(r"JC_DOOR pulls=(\d) lotus=(\d) cloth=(\d)", log) ==
            [("1", "0", "0"), ("0", "1", "1")], "门扇铜饰、莲台或帷幔显隐有误")
    # UE consumes the request after the actor pose. A mask restored on the
    # request frame would put the commander back in front of the altar.
    clear = re.findall(r"JC_DOOR_CLEAR mask=(\d+)", log)
    require(clear == ["7"] and 0 <= log.find('Tracing Screenshot "JinCi_Passage"') <
            log.find("JC_DOOR_CLEAR"), "门洞截图完成前已复位守卫")


def portraits():
    log = inspect_log("portraits", YINGBO_POND, PORTICO, MIRE, "JC_PORTRAIT_STEP", "landed=1",
                      "JC_RAFTERS ready=1", WELL, XIANYIN, LINGGUANG, REGALIA, zones=("court",))
    inspect_bank(log,split=True,xilan=True,chuiman=True,wangchi=True,qingwu=True,shuihen=True,yingbo=True,shenqing=True,pingshi=True)
    inspect_pond(log)
    require("JC_LIGHT region=cistern" in log, "听水潭光照未切换")
    require("JC_LIGHT region=sanctuary" in log, "正殿光照未切换")
    require("JC_LIGHT region=loft" in log, "高阁灯光没有切换")
    require("JC_HERON morphs=2 bones=21 collision=0" in log, "沈汀表情绑定失败")
    require(re.findall(r"JC_HERON_VIEW blink=([\d.]+) resolve=([\d.]+)", log)==
            [('0.00','0.08'), ('1.00','0.08'), ('0.00','1.00')], "眼睑、剑眉形变未按预期采样")
    fall = re.findall(r'JC_PORTRAIT_LOFT mask=7 fall=(\d+\.\d+)', log)
    require(len(fall) == 1 and abs(float(fall[0]) - .7) <= .04, "木伶近景未捕捉到第三索解开后的坠落阶段")
    command = (ROOT / "Tools/jinci.sh").read_text()
    expected = ["JinCi_" + s for s in re.search(r"for portrait in (Reflection Reeds Qinian Furrow Buttress Needles ChiGate ChiHead ChiFang ChiClaw ChiOuter ChiReach Shut Mullions Crossing Lattice Corbel Ajar Treads Dais Votive Passage Glove Invocation Gaze Profile Face [^;]+); do", command)[1].split()]
    shots = re.findall(r'Tracing Screenshot "(JinCi_\w+)"', log)
    require(shots == expected and log.count("JC_ART_CAMERA eye=") == len(shots), "特写机位或截图顺序不符")
    require(shots[2:6] == ["JinCi_" + x for x in ("Qinian","Furrow","Buttress","Needles")],
            "古柏全景、主干、根基与叶梢缺少机位")
    require(shots[6:12] == ["JinCi_Chi" + x for x in ("Gate","Head","Fang","Claw","Outer","Reach")],
            "圣母殿八龙机位不全")
    newt = shots.index("JinCi_NewtRelic")
    require(shots[newt:newt+6] == ["JinCi_Newt" + x for x in ("Relic","Palm","Flood","Hunt","Reach","Pull")],
            "巨鲵机位不全")
    states = re.findall(r"JC_MIRE_VIEW index=(\d+) surface=(-?\d+) time=([\d.]+) pool=(\d)", log)
    require(states == [(str(i), str(z), "0.96" if i==5 else "0.00", str(int(i<4)))
                       for i,z in enumerate((-30,-30,240,110,110,110))], "巨鲵水位或划水取样有误")
    theatre = shots.index("JinCi_Suspended")
    require(shots[theatre:theatre+7] == ["JinCi_"+s for s in
            ("Suspended","Mask","Hook","Unhook","Filigree","Tension","Impact")],
            "缺少木伶倒悬、面具、偏斜或坠落画面")
    require(shots[-8:] == ["JinCi_"+s for s in
            ("Apparition","Diadem","Stillness","Brocade","Undercurl","Descent","Undertow","Absolution")],
            "缺少邑姜之影的闭目、金衣、墨潮、落柱或净水对照")
    strike=re.findall(r"JC_REGALIA_STRIKE t=([.\d]+) z=([.\d]+) bow=([.\d]+)", log)
    require(len(strike)==1 and .45<=float(strike[0][0])<.5 and float(strike[0][1])==548 and
            float(strike[0][2])>7., "盘龙柱接触与俯首时机不符")
    cast = re.findall(r"JC_ART_CAST phase=(-?[\d.]+)", log)
    require(len(cast) == 1 and abs(float(cast[0]) - .20 / .42) < .002, "没有拍到抬手施印的第 0.20 秒")
    phases = re.findall(r"JC_PORTRAIT_VEIL phase=(\d+) used=(\d+) tide=([\d.]+) side=([\d.]+)", log)
    require(phases == [("2", "2", "60.0", "110.0"), ("2", "3", "60.0", "110.0")],
            "破甲和净水对照的阶段、道具或水位不符")
    cameras = re.findall(r"JC_ART_CAMERA eye=([^\r\n]+)", log)
    face = shots.index("JinCi_HeronRest")
    require(shots[face:face+4] == ["JinCi_Heron"+s for s in ("Rest","Blink","Focus","Silk")] and
            cameras[face]==cameras[face+1]==cameras[face+2], "表情和织绣机位不符")
    require(cameras[theatre+2]==cameras[theatre+3] and
            re.findall(r"JC_THEATRE_VIEW time=([\d.]+) ready=1",log)==["0.00","0.75"], "攀梁与松指时间或机位不符")
    require(cameras[newt+3] == cameras[newt+4] == cameras[newt+5], "中水位与划水机位不同")
    require(cameras[shots.index("JinCi_NewtHead")] == cameras[shots.index("JinCi_NewtCall")],
            "盲渊巨鲵闭口、张颌时视角不同")
    require(cameras[0] == cameras[shots.index("JinCi_Crossing")], "鱼沼高低水位机位不符")
    inspect_portico(log, dict(zip(shots, cameras)))
    require(cameras[-1] == cameras[-2], "净水前后取景不符")
    started = (ROOT / "Saved/portraits.started").stat().st_mtime_ns
    hashes = {inspect_frame(frame, started, (1600, 1000)) for frame in shots}
    require(len(hashes) == len(shots), "角色和怪物特写有重复画面")
    print(f"通过    {len(shots)} 张鱼沼、圣母殿、角色与怪物固定机位、沈汀正侧脸、闭眼、凝神与施印手势、跨阶着地、巨鲵三水位与划水、第三索解开后 {fall[0]} 秒的木伶坠落、邑姜闭目、披帛、落柱及第二潮同机位净水对照")


def main(*, scene_only=False, yinlin=False):
    gallery_water="JC_YINQU water=M_JingyiWater collision=0"
    bowls="JC_LIUZHAN bowls=2"
    for name, walk, dive, order, used in (("run", "15 clues=1 pages=7", 0, "012", 3),
                                          ("sneak", "0 clues=2 pages=0", 1, "210", 2)):
        log = inspect_log(name, "JC_CHENGJIE ", YINGBO_POND, PORTICO, "JC_OFFERING reachable=1", MIRE, "JC_WALK_COMPLETE lessons=" + walk,
                          "JC_RAFTERS ready=1", WELL, XIANYIN, LINGGUANG, REGALIA,
                          gallery_water, bowls, "JC_SHRINE 8 turns, cups 4/3",
                          f"JC_PALACE_COMPLETE plunge={dive}", "JC_RAFTERS_COMPLETE order=" + order,
                          f"JC_ENDING_LOAD used={used} prepared=3", "JC_PRIOR_JOURNAL versions=1,2,3",
                          "JC_PASS full court traversal")
        inspect_quanan(name, log)
        inspect_guihuan(name, log)
        inspect_mendao(name, log)
        inspect_mencai(name, log)
        inspect_dengsha(name, log)
        inspect_xianfang(name, log)
        inspect_shicong(name, log, active=True)
        inspect_chijiao(name, log, active=True, clustered=True)
        inspect_liyuan(name, log, active=True)
        inspect_yehu(name, log, active=True)
        inspect_xianbian(name, log)
        inspect_jinglang(name, log)
        inspect_chiwen(name, log, grouped=True, shelf=True, tanwen=True, puze=True)
        inspect_lushi(name, log)
        inspect_shuguang(name, log)
        require(inspect_baiwan(name, log) == 44148, f"{name} 缺少西池柏下植被")
        require(inspect_tinglu(name, log) == 46674, f"{name} 缺少东池树下植被")
        inspect_shilu(name, log, beds=True)
        inspect_baiyi(name, log)
        inspect_shixia(name, log)
        inspect_mohui(name, log, quchi=True, yingqu=True, huiguang=True)
        inspect_qupan(name, log, active=True)
        inspect_taimu(name, log)
        inspect_tongxiu(name, log)
        inspect_tingyu(name, log, active=True)
        inspect_xingwan(name, log, active=True)
        inspect_xinggen(name, log, active=True)
        require(inspect_chixi(name, log) == 8460, f"{name} 缺少南院池缝地被")
        steps=re.findall(r"JC_LIUZHAN_STEP key=(\d) large=(\d) small=(\d) solved=(\d)",log)
        require([''.join(step) for step in steps]==['1500','5230','4200','5020','1520','5431'],
                f"{name} 双杯水量、结算时机或次数异常 {steps}")
        tablet=re.findall(r"\bJC_RUBBING id=1 count=(\d+) new=(\d+)\b",log)
        require(tablet==([("2","1")] if name=="run" else []),
                f"{name} 水镜台倒字应在主路线上拓印一次，潜行绕过时不自动收录")
        if name=="sneak":
            start = log.find("JC_LIANGQUAN_START large=5")
            stop = log.find("JC_LIANGQUAN_STOP large=2 small=3")
            require(0 < start < stop < log.index("JC_WALK_COMPLETE") and
                    log.count("JC_LIANGQUAN_START")==log.count("JC_LIANGQUAN_STOP")==1,
                    "南院引泉未正常停流，或离开双杯后反复触发")
        inspect_crossing(name, log)
        inspect_gate_visibility(name, log)
        inspect_walk_shadows(name, log)
        inspect_canopies(name, log, jiebai=True, xingye=True)
        inspect_fan_range(name, log, travel=True, distant_only=name=="sneak")
        inspect_west(name,log,cezhi=True)
        inspect_bank(log,huitan=True,split=True,travel=True,xilan=True,chuiman=True,wangchi=True,qingwu=True,shuihen=True,yingbo=True,shenqing=True,pingshi=True,jiaodun=True,beidun=True,beipu=True,xidun=True,xiyi=True,xijue=True)
        inspect_court_shadows(name,log,travel=True)
        inspect_grove(name,log,travel=True)
        inspect_outer_crowns(name,log,True,east=True,yinlin=yinlin,travel=True,cengbai=not yinlin)
        inspect_wake(name,log)
        inspect_yuanjie(name,log)
        inspect_fengsui(name,log,travel=True,socket=True)
        inspect_qingdai(name,log,travel=True)
        inspect_cenglu(name,log)
        inspect_yindeng(name,log)
        inspect_fenting(name,log,zhiya=True,genzuo=True,tairang=True,donggen=True)
        inspect_zhijin(name,log,travel=True)
        inspect_yurun(name,log)
        inspect_zemai(name,log,arch=True,tracks=True)
        inspect_baijie(name,log,jiaopu=True,xiguang=True)
        inspect_gongji(name,log,revisit=name=="run")
        inspect_liumo(name,log,collect=name=="run")
        inspect_tingpu(name,log,shuye=True)
        inspect_yingui(name,log)
        inspect_shixi(name,log)
        inspect_chulan(name,log)
        inspect_lianbo(name,log,travel=True)
        inspect_stairs(name,log)
        arrivals = re.findall(r"JC_WELL splash=1 t=(\d+\.\d+)", log)
        require(len(arrivals) == 1 and 1.244 <= float(arrivals[0]) <= 1.28 and
                log.index(WELL) < log.index("JC_WELL splash=1") < log.index("JC_RAFTERS_COMPLETE"),
                f"{name} 木伶入水时间异常或恢复旅程后重复触发")
        pool = log.find("JC_LIGHT region=cistern sun=2.03 yaw=28.0 csm=17100 ao=68")
        reward = log.find("JC_REWARD wedge and cloak", pool)
        back = log.find("JC_LIGHT region=court", pool)
        require(0 <= pool < reward < back < log.index("JC_PALACE_COMPLETE"),
                f"{name} 听水潭灯光、遗物拾取或返庭顺序不符")
        require(log[pool:reward].count("JC_PLUNGE foe=5") == dive, f"{name} 巨鲵落印次数不符")
        if name == "run":
            for check in ("JC_PRACTICE_RESET entries=3 launch_preserves=1 future_guard=1",
                          "JC_BOOKS slots=3 manual_fallback=1 overwrite=guarded empty_path=1",
                          "JC_POSTSCRIPT pages=6 replay=0"):
                require(check in log, f"缺少 {check}")
    inspect_log("archive-Write", "JC_CHENGJIE ", "JC_ARCHIVE Write keyboard=1 migrated=3 auto=2 manual=1", zones=("walk",))
    archive=inspect_log("archive-Resume", "JC_CHENGJIE ", "JC_ARCHIVE Resume keyboard=1 migrated=1,2,3",
                        "manual=1 auto=2 isolated=1 f9_after_manual=1")
    inspect_liumo_restore(archive)
    for mask in range(4):
        log = inspect_log(f"end-{mask}", "JC_CHENGJIE ", REGALIA, f"JC_SANCTUM_PASS mask={mask} used={mask}",
                          f"JC_ENDING_LOAD used={mask} prepared={mask}", "JC_REPLAY_RETURN",
                          f"JC_PASS sanctum traversal mask={mask}", zones=("court",))
        if mask == 0:
            require("JC_SANCTUM_RETRY" in log, "未验证无准备重试")
    if not scene_only:
        pad = inspect_log("controller", REGALIA, "JC_PAD move=", "JC_PAD_PASS journal=1 sticks=2 lesson=15",
                          "jump=1 pause=1 cups=1 hall=3 keys=1 settings=5 hold=1 resume=1 exit=1 tower=7", "JC_LIGHT region=approach",
                          "JC_LIGHT region=original", "JC_PAD_DISCONNECTED fight=1 keyboard=1",
                          "JC_PAD_FOCUS airborne=1 inactive=1 explicit=1",
                          "JC_PAD_DEVICE reconnected=1 neutral=1 fallback=1 seal=1",
                          "focus=1 device=1 release=1 fallback=1")
        require(pad.split("JC_PAD_FOCUS", 1)[1].count("JC_MOTION 3 aim=-1") == 1,
                "手柄恢复后旧扳机误触或新施印未生效")
        for stage in ("old=0 learned=1", "old=1 learned=3", "old=3 learned=7"):
            require("JC_TOWER_LESSON " + stage in pad, "北钟楼补课未完成 " + stage)
        require(pad.count("JC_MOTION 3 aim=23") == 1, "持续扣扳机时施印次数异常")
    # TakeProof starts in the court and enters the mountain gate at stage 53.
    proof = inspect_log("proof", "JC_CHENGJIE ", gallery_water, bowls, WELL, XIANYIN, LINGGUANG, REGALIA, "JC_LOCK_LOTUS id=13 pitch=2.", "JC_LIGHT region=approach", "JC_LIGHT region=court",
                        "JC_LIGHT region=original", "JC_LIGHT region=loft", "JC_LIGHT region=cistern", MIRE, zones=("court", "walk"))
    inspect_yindeng("proof",proof)
    inspect_fenting("proof",proof,zhiya=True,genzuo=True,tairang=True,donggen=True)
    inspect_zhijin("proof",proof,hud=[0])
    inspect_yurun("proof",proof)
    inspect_west("proof",proof,cezhi=True)
    inspect_bank(proof,huitan=True,split=True,travel=True,xilan=True,chuiman=True,wangchi=True,qingwu=True,shuihen=True,yingbo=True,shenqing=True,pingshi=True,jiaodun=True,beidun=True,beipu=True,xidun=True,xiyi=True,xijue=True)
    inspect_zemai("proof",proof,arch=True,tracks=True)
    inspect_baijie("proof",proof,jiaopu=True,xiguang=True)
    inspect_gongji("proof",proof)
    inspect_liumo("proof",proof)
    inspect_tingpu("proof",proof,shuye=True)
    inspect_yingui("proof",proof)
    inspect_shixi("proof",proof)
    inspect_chulan("proof",proof)
    inspect_lianbo("proof",proof)
    inspect_court_shadows("proof",proof,travel=True)
    inspect_grove("proof",proof,travel=True)
    inspect_outer_crowns("proof",proof,True,east=True,yinlin=yinlin,cengbai=not yinlin)
    inspect_qingdai("proof",proof)
    inspect_cenglu("proof",proof)
    view = re.search(r"JC_LOFT_VIEW eye_x=([\d.]+) player_x=([\d.]+)", proof)
    require(view and 1496 < float(view[1]) < float(view[2])-100, "入场机位被高阁外墙遮挡或过于接近沈汀")
    require(proof.index("JC_LIGHT region=loft") < view.start() <
            proof.find("JC_LIGHT region=sanctuary",view.end()), "退出梁廊后未恢复内殿光照")
    paper = proof.split('Tracing Screenshot "JinCi_Paper"', 1)[0].rsplit('Tracing Screenshot "', 1)[-1]
    require("JC_MOTION 3 aim=23" in paper and
            re.findall(r"JC_LESSON learned=(\d+) life=(\d+)", paper) == [("1", "100"), ("3", "100")],
            "水镜台截图缺少纸偶锁定、无伤施印或回响教学")
    shots = re.findall(r'Tracing Screenshot "(JinCi_\w+)"', proof)
    command = (ROOT / "Tools/jinci.sh").read_text()
    expected = ["JinCi_" + s for s in re.search(r"for image in (Start [^;]+); do", command)[1].split()]
    require(len(shots) == len(set(expected)) and set(shots) == set(expected), "截图清单与实机输出不符")
    started = (ROOT / "Saved/proof.started").stat().st_mtime_ns
    hashes = {inspect_frame(frame, started) for frame in shots}
    require(len(hashes) == len(shots), "存在重复画面，请检查取景或载入")
    extra = "" if scene_only else "模拟手柄、"
    print(f"通过    {extra}两条路线、两次存档进程、四种终战、植被按区首次创建、{len(shots)} 张独立实机截图")


if __name__ == "__main__":
    if sys.argv[1:] == ["--portraits"]:
        portraits()
    elif sys.argv[1:] in (["--scene"],["--scene","--yinlin"],["--scene","--paint"]):
        if "--paint" in sys.argv:
            inspect_gate_paint(PROOF)
            inspect_cistern_paint(PROOF)
            inspect_hall_paint(PROOF)
            inspect_mountain_paint(PROOF)
            inspect_loft_paint(PROOF)
            log = (PROOF/"proof.txt").read_text(errors="replace")
            if "-JinCiOldDancai" not in log:
                inspect_dancai(log)
        main(scene_only=True,yinlin="--yinlin" in sys.argv)
    elif not sys.argv[1:]:
        main()
    else:
        raise SystemExit("Usage: python3 Tools/check_playtest.py [--portraits|--scene [--yinlin|--paint]]")

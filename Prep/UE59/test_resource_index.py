"""Offline checks for the project's skill and routing table. No UE process needed."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "Tools/Skills/game-3d-pipeline/scripts/resource_index.py"


class IndexTest(unittest.TestCase):
    def invoke(self, *args, cwd=ROOT, success=True):
        result = subprocess.run([sys.executable, "-B", str(TOOL), *args], cwd=cwd,
                                capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode == 0, success, result.stderr or result.stdout)
        return result.stdout if success else result.stderr

    def test_project_references(self):
        self.assertIn("已核对", self.invoke("check"))

    def test_routing(self):
        for query, target in [
            ("南院浮叶", "SouthPads.h"), ("水面反射", "pujing_rays.py"),
            ("浮叶漂移", "lianyao_wave.py"), ("双杯引水", "Resonance.h"),
            ("涉水脚步", "Undercurrent.h"), ("行澜复测", "xinglan_check.py"),
            ("献殿匾额", "SM_Xianbian.uasset"), ("云匾", "yunbian_import.py"),
            ("中轴长池", "chiwen_water.py"), ("石灯绕行", "test_chiwen.cpp"),
            ("池纹复测", "chiwen_check.py"),
            ("西池柏下", "GardenLife.cpp"), ("池边转身", "Xianbian.h"),
            ("柏湾复测", "baiwan_check.py"),
            ("前院级联", "Daylight.cpp"), ("面朝东侧回程", "test_shuguang.cpp"),
            ("疏光复测", "shuguang_check.py"),
            ("阶荫", "qingjie_mask.py"), ("地坪湿痕", "jieyin_import.py"),
            ("金环转身", "Guihuan.h"), ("阶荫复测", "chijiao_check.py"),
            ("梁廊彩绘", "check_playtest.py"), ("丹彩", "HighRoute.cpp"),
            ("山门树冠", "TempleWalk.cpp"), ("空位提示", "Expedition.cpp"),
            ("山门切换计时", "yingcui_check.py"),
            ("第一渠墨痕", "quchi_water.py"), ("绕开渠尺", "FirstSteps.cpp"),
            ("第二渠墨痕", "M_YingquWater.uasset"), ("两渠间回中", "Shequ.h"),
            ("西池蒲草", "GardenLife.cpp"), ("西池绕灯", "Shequ.h"),
            ("东南转角石", "jiaodun.py"),
            ("四角撤离", "jiaodun_check.py"),
            ("东岸扇形地被", "tairang.py"),
            ("池角转向", "tairang_check.py"),
            ("东南柏根", "genzuo.py"),
            ("东岸撤离", "genzuo_check.py"),
            ("石顶条纹", "shuihen_import.py"),
            ("归风盘待机", "pingshi_check.py"),
            ("岸石缺口", "yanan.py"),
            ("归风盘提前交互", "yanan_check.py"),
            ("蒲根苔垫", "GardenLife.cpp"),
            ("北台退水预告", "tingdian_check.py"),
            ("南岸回波", "nanlan.py"),
            ("临水转向", "nanlan_check.py"),
            ("南墙蕨丛", "qiangyin.py"),
            ("斜行避水", "qiangyin_check.py"),
            ("南廊草叶", "qinggen.py"),
            ("绕柱折返", "qinggen_check.py"),
            ("南廊柏根", "fenting.py"),
            ("绕柱横移", "bailuo_check.py"),
            ("南廊柱础", "Fengsui.cpp"),
            ("贴柱镜头", "shigu_check.py"),
            ("南岸根土", "GardenLife.cpp"),
            ("开桥折返", "genxi_check.py"),
            ("南岸蒲穗", "GardenLife.cpp"),
            ("南岸折返", "suigan_check.py"),
            ("归廊重柱", "chengfang_stone.py"),
            ("断廊梁架", "Fengsui.cpp"), ("阵卫方位", "chengfang_check.py"),
            ("鱼沼东岸回波", "langyi.py"), ("锁定落空", "langyi_check.py"),
            ("东廊踏板", "Fengsui.cpp"), ("踏板锁定", "lvmu_check.py"),
            ("廊下斜撑", "Fengsui.cpp"), ("沿廊回台", "tuoliang_check.py"),
            ("柏树尖梢", "SM_Shushao_1_1.uasset"), ("东西阵卫", "shushao_check.py"),
            ("南台机关", "Fengsui.cpp"), ("开桥北行", "nanjian_check.py"),
            ("压顶石苔垫", "tingying_shore.py"), ("南台返回", "taixi_check.py"),
            ("鱼沼池壁", "shuihen_import.py"), ("斜向回台", "shenqing_check.py"),
            ("离岸白沫", "suimo_check.py"), ("高水位等待", "guiting_study.sh"),
            ("石缝垂蕨", "shijue_check.py"), ("桥沿横移", "BridgeGuide.h"),
            ("梁廊预加载对照", "nanpu_check.py"),
            ("南岸垂叶", "nanpu_check.py"), ("莲心转向", "BridgeGuide.h"),
            ("远景河砾", "liying_check.py"), ("白阶转向", "Tinggen.h"),
            ("柱脚河砾", "lisheng_check.py"), ("柱间转向", "Chihen.h"),
            ("庭院天光", "GateSky.cpp"), ("石墩横移", "tingguang_check.py"),
            ("柱脚苔垫", "Fengsui.cpp"), ("柱间斜退", "chutai_check.py"),
            ("水下阶沿", "zhaojie_import.py"), ("斜向折返", "jielan_check.py"),
            ("香蒲倒影", "tingzhao.py"), ("靠水退回", "shuian_check.py"),
            ("香蒲根部", "GardenLife.cpp"), ("西岸水界", "shuian_check.py"),
            ("门环铜饰", "Xianhuan.h"), ("内柱背面", "xianchu_check.py"),
            ("窗下苔蕨", "GardenLife.cpp"), ("绕柱入殿", "xianchu_check.py"),
            ("铜嵌莲纹", "TempleWalk.cpp"), ("金环误提示", "huanwen_check.py"),
            ("长池内岸", "tingjing_water.py"), ("两院岔路", "tingjing_check.py"),
            ("苔粒接缝", "test_shuyuan.py"), ("石灯后停顿", "taiyin_check.py"),
            ("台门地被", "GardenLife.cpp"), ("北柱出门", "taiyin_check.py"),
            ("石纹穿缝", "lushi_road.py"), ("三渠全程", "lushi_check.py"),
            ("北柱引导", "FirstSteps.cpp"), ("蒲汀复测", "puting_check.py"), ("西池倒影", "M_PuzeWater.uasset"),
            ("浅渠长帧", "puze_check.py"), ("湿脚印预热", "Shiyin.cpp"),
            ("第三渠浊水", "M_HuiguangWater.uasset"), ("第三渠绕灯", "Shequ.h"),
            ("第三渠复测", "huiguang_study.sh"),
            ("第二渠复测", "yingqu_check.py"),
            ("第一渠复测", "quchi_check.py"),
            ("山门材质预载", "FirstSteps.cpp"), ("第一把渠尺", "yingcui_study.sh"),
            ("门扇灰格", "check_playtest.py"), ("献殿门洞", "Yinpu.h"),
            ("开场倒影", "qiming_check.py"), ("全景驻留", "qiming_check.py"),
            ("汀砾", "GardenLife.cpp"), ("灯后转身", "Guihuan.h"),
            ("水岸计时", "chijiao_check.py"),
            ("滩纹", "tanwen_water.py"), ("沿池去石灯", "Guihuan.h"),
            ("滩纹复测", "chijiao_check.py"),
            ("叶弧", "GardenLife.cpp"), ("灯侧通行", "Guihuan.h"),
            ("叶弧复测", "chijiao_check.py"), ("灯旁嫩叶", "GardenLife.cpp"),
            ("灯后金环", "Guihuan.h"), ("山门灰树", "check_playtest.py"),
            ("砾缘", "GardenLife.cpp"), ("绕过石灯", "Guihuan.h"),
            ("砾缘复测", "chijiao_check.py"),
            ("池角", "GardenLife.cpp"), ("看水回中轴", "Guihuan.h"),
            ("池角复测", "chijiao_check.py"),
            ("石丛", "GardenLife.cpp"), ("绕开石丛", "Guihuan.h"),
            ("石丛复测", "shicong_check.py"),
            ("献枋", "TempleWalk.cpp"), ("走过金环", "Guihuan.h"),
            ("献枋复测", "xianfang_check.py"),
            ("灯纱", "dengsha_import.py"), ("北院石道远端", "Chixi.h"),
            ("灯纱复测", "dengsha_check.py"),
            ("门彩", "TempleWalk.cpp"), ("北院穿门", "Chixi.h"),
            ("门彩复测", "mencai_check.py"),
            ("门道", "TempleWalk.cpp"), ("石道纠偏", "Chixi.h"),
            ("门道复测", "mendao_check.py"),
            ("杏根", "GardenLife.cpp"), ("南院银杏碰撞", "TempleWalk.cpp"),
            ("杏根复测", "xinggen_check.py"),
            ("杏弯", "GardenLife.cpp"), ("灯笼院门", "Chixi.h"),
            ("杏弯复测", "xingwan_check.py"),
            ("汀隅", "GardenLife.cpp"), ("门柱避让", "Chixi.h"),
            ("汀隅复测", "tingyu_check.py"),
            ("铜锈材质", "tongxiu_import.py"), ("双杯转向", "Quanan.h"),
            ("铜锈复测", "tongxiu_check.py"),
            ("两院石碑", "guihuan_import.py"), ("石道转向", "FirstSteps.cpp"),
            ("水镜台退行", "taimu_check.py"),
            ("渠旁根床", "GardenLife.cpp"), ("第二渠重试", "FirstSteps.cpp"),
            ("两岸绕行", "qupan_check.py"),
            ("第三渠逆流", "mohui_ink.py"), ("原岸方向", "TempleWalk.cpp"),
            ("逆流复测", "mohui_check.py"),
            ("东池压顶石", "shixia_bank.py"), ("第三渠缓坡", "test_shixia.cpp"),
            ("石罅复测", "shixia_check.py"),
            ("东池浅滩", "hanan_water.py"), ("纸偶读档", "ArchiveRoute.cpp"),
            ("东池俯视", "hanan_check.py"),
            ("东池大柏", "baiyi_spray.py"), ("回响暂停", "test_prologue.cpp"),
            ("东池仰看", "baiyi_check.py"),
            ("铺石高光", "shilu_court.py"), ("纸偶施印", "test_shilu.cpp"),
            ("石露复测", "shilu_check.py"),
            ("东池树下", "GardenLife.cpp"), ("纸偶锁定", "FirstSteps.cpp"),
            ("汀麓复测", "tinglu_check.py"),
            ("长池睡莲", "Lianqu.h"), ("台门分路", "FirstSteps.cpp"),
            ("莲曲复测", "lianqu_check.py"),
            ("水镜台逆光", "lianguang_water.py"), ("拓印回波", "TempleWalk.cpp"),
            ("潋光复测", "lianguang_check.py"),
            ("回廊远景", "guihuan_import.py"), ("倒字引路", "Xianbian.h"),
            ("镜廊复测", "jinglang_check.py"),
            ("回访两院", "Xianbian.h"), ("献匾复测", "xianbian_check.py"),
            ("院门帧耗", "guihuan_import.py"), ("金环引路", "Guihuan.h"),
            ("归环复测", "guihuan_check.py"),
            ("池缝地被", "GardenLife.cpp"), ("沿池返程", "Chixi.h"),
            ("池隙复测", "chixi_check.py"),
            ("量泉石案", "MeasureFlow.cpp"), ("南院试水引路", "Quanan.h"),
            ("泉案复测", "quanan_check.py"),
            ("南院量泉", "guanquan_water.py"), ("观泉复测", "guanquan_check.py"),
            ("桥心莲纹", "Fengsui.cpp"), ("归莲复测", "guilian_check.py"),
            ("山门柏叶", "GardenLife.cpp"), ("银杏碰撞", "TempleWalk.cpp"),
            ("门柏复测", "menbai_check.py"),
            ("北院柏树", "GardenLife.cpp"), ("北院银杏碰撞", "TempleWalk.cpp"),
            ("亭柏复测", "menbai_check.py"),
            ("北院大柏", "CypressSites.h"), ("大柏遮挡", "RiverNotes.cpp"),
            ("让柏复测", "menbai_check.py"),
            ("树干遮挡", "toulin_bark.py"), ("绕树转身", "menbai_check.py"),
            ("盲影红圈", "Undercurrent.h"), ("祭台灯影", "M_JingyiWater.uasset"),
            ("惊漪复测", "jingyi_check.py"),
            ("浅渠水纹", "shequ_import.py"), ("浅渠上岸", "Shequ.h"),
            ("三渠连过", "shequ_check.py"),
            ("浅渠湿印", "Shiyin.h"), ("渠间指路", "FirstSteps.cpp"),
            ("余湿复测", "shequ_check.py"),
            ("浅渠脚步", "PilgrimVisual.cpp"), ("浅渠折返", "Shequ.h"),
            ("履波复测", "shequ_check.py"),
            ("渠尺墨迹", "huimo_import.py"), ("长按观尺", "Huimo.h"),
            ("洄墨复测", "huimo_check.py"),
            ("落叶落点", "Luodi.h"), ("叶迹材质", "luodi_import.py"),
            ("叶迹折返", "xinglu_check.py"),
            ("石道落叶", "Tingqiu.cpp"), ("山门缓行", "Xinglu.h"),
            ("杏路复测", "xinglu_check.py"),
            ("脚步扬叶", "Tingqiu.cpp"), ("缓行练习", "TileEcho.h"),
            ("听秋复测", "tingqiu_check.py"),
            ("飞梁石缝", "yurun_import.py"), ("西桥口对正", "Zhuji.h"),
            ("积露复测", "jilu_check.py"),
            ("北岸地被", "GardenLife.cpp"), ("风盘折返", "Linglan.h"),
            ("北荫复测", "beiyin_check.py"),
            ("风眼卷边", "Fengsui.cpp"), ("提前乘风", "Fengjin.h"),
            ("风襟复测", "fengjin_check.py"),
            ("西岸回波", "qibo.py"), ("西岸南段", "Xiyin.h"),
            ("砌波复测", "qibo_check.py"),
            ("献殿阶蕨", "GardenLife.cpp"), ("北段视角纠偏", "Xiyin.h"),
            ("阶蕨复测", "qitai_check.py"),
            ("献殿台基", "Fengsui.cpp"), ("台基绕行", "Xiyin.h"),
            ("砌台复测", "qitai_check.py"),
            ("西岸香蒲", "puxian.py"), ("南段视角纠偏", "Xiyin.h"),
            ("蒲弦复测", "puxian_check.py"),
            ("莲纹湿铜", "guilian_import.py"), ("莲心返回区", "BridgeGuide.h"),
            ("退水卡顿", "liuhen_check.py"),
            ("南廊梁端", "Fengsui.cpp"), ("西阶引路", "Yinpu.h"),
            ("望水复测", "wangshui_check.py"),
            ("东阶镜头", "Rangzhu.h"), ("渊将遮挡", "rangzhu_import.py"),
            ("让柱复测", "rangzhu_check.py"),
            ("水阶暗带", "zhaojie_import.py"), ("融阶复测", "jierong_check.py"),
            ("献殿台阶", "Fengsui.cpp"), ("承阶复测", "chengjie_check.py"),
            ("西岸草叶倒影", "tingzhao.py"), ("汀照复测", "PondWake.h"),
            ("西岸石缝", "tingying_shore.py"), ("湾汀复测", "xiyin_check.py"),
            ("献殿林缘", "GardenLife.cpp"), ("西荫复测", "xiyin_check.py"),
            ("木梯收放", "Diaojie.h"), ("借风回桥", "diaojie_check.py"),
            ("柱脚浅水", "jieyi.py"), ("阶漪复测", "jieyi_check.py"),
            ("阶下双柱", "Jiechu.h"), ("阶础复测", "jiechu_check.py"),
            ("折阶", "Zhejie.h"), ("折阶复测", "zhejie_check.py"),
            ("龙础", "Fengsui.cpp"), ("侧闸回程", "longchu_check.py"),
            ("岭翠", "cengbai.py"), ("岭翠网格", "taibai_import.py"),
            ("风铃折返", "Lingcui.h"), ("周柏叶冠", "lingcui.py"),
            ("台柏", "baixi.py"), ("台柏导入", "taibai_import.py"),
            ("风铃补拓", "taibai_check.py"),
            ("梁荫", "Daylight.cpp"), ("风痕材质", "liangyin_import.py"),
            ("风痕闪避", "liangyin_check.py"),
            ("翎隙材质", "lingxi_import.py"), ("翎隙复测", "lingxi_check.py"),
            ("垂绶织锦", "chuishou_import.py"), ("解索指路", "Chuishou.h"),
            ("垂绶复测", "chuishou_check.py"),
            ("余铃水钵", "yuling_import.py"), ("风铃回声", "Yuling.h"),
            ("余铃复测", "yuling_check.py"),
            ("翎栏建模", "Fengsui.cpp"), ("高台柏树", "linglan_fbx.py"),
            ("北臂登梁", "Linglan.h"), ("翎栏复测", "linglan_check.py"),
            ("楔阶建模", "Fengsui.cpp"), ("水宫下阶", "Xiejie.h"),
            ("楔阶复测", "xiejie_check.py"),
            ("栏莲建模", "Fengsui.cpp"), ("桥心按键", "Lanlian.h"),
            ("栏莲复测", "lanlian_check.py"),
            ("池痕浅水", "chihen.py"), ("穿过柱间", "Chihen.h"),
            ("池痕复测", "chihen_check.py"),
            ("柱矶建模", "yuzhao_piers.py"), ("阶顶转向", "Zhuji.h"),
            ("柱矶复测", "zhuji_check.py"),
            ("钟柏建模", "baixi.py"), ("施印距离", "Zhongbai.h"),
            ("钟柏复测", "zhongbai_check.py"),
            ("梁彩建模", "Fengsui.cpp"), ("背后解缚", "Liangcai.h"),
            ("梁彩复测", "liangcai_check.py"),
            ("澄波倒影", "yingbo.py"), ("留桥返程", "Chengbo.h"),
            ("澄波复测", "chengbo_check.py"),
            ("林影建模", "Linying.h"), ("日光预览", "Intermission.cpp"),
            ("林影复测", "linying_check.py"),
            ("落潮建模", "Fengsui.cpp"), ("退水进度", "Luochao.h"),
            ("落潮复测", "luochao_check.py"),
            ("汀根建模", "GardenLife.cpp"), ("池底寻拓", "Tinggen.h"),
            ("汀根复测", "tinggen_check.py"),
            ("归汀建模", "Fengsui.cpp"), ("乘风回桥", "BridgeGuide.h"),
            ("归汀复测", "guiting_check.py"),
            ("听阵建模", "Fengsui.cpp"), ("双波预警", "Resonance.h"),
            ("听阵复测", "zhusheng_check.py"),
            ("铸声建模", "Fengsui.cpp"), ("解缚水轮", "Resonance.h"),
            ("铸声复测", "zhusheng_check.py"),
            ("鸣梁建模", "Fengsui.cpp"), ("横桥预警", "Mingliang.h"),
            ("鸣梁复测", "mingliang_check.py"),
            ("廊柏建模", "langbai_import.py"), ("风眼落点", "langbai_fbx.py"),
            ("南廊铜羽", "Fengsui.cpp"), ("南廊起跳", "Guosun.h"),
            ("南廊复拍", "guosun_check.py"),
            ("西阶菖蒲", "GardenLife.cpp"), ("风眼指路", "Yinpu.h"),
            ("首波闪灰", "yinpu_check.py"),
            ("踏面焦散", "zhaojie_import.py"), ("入水距离", "Zhaojie.h"),
            ("照阶复测", "test_zhaojie.cpp"),
            ("贴身尾波", "Feimo.cpp"), ("返阶距离", "Fenshui.h"),
            ("分水复测", "feimo_check.py"),
            ("鱼沼水花", "Feimo.cpp"), ("飞沫复测", "feimo_check.py"),
            ("深水返阶", "Feimo.h"),
            ("石阶湿脚印", "Shiyin.cpp"), ("湿印复测", "shiyin_check.py"),
            ("上岸提示", "Shiyin.h"),
            ("桥心安全点", "Expedition.cpp"),
            ("池底足迹", "SiltTrail.h"), ("泥踪复测", "nizong_check.py"),
            ("树干穿模", "TempleWalk.cpp"), ("泉柏复测", "quanbai_check.py"),
            ("引泉回廊水面", "yinqu_water.py"),
            ("双杯水面", "liuzhan_import.py"), ("流盏复测", "liuzhan_check.py"),
            ("浮叶验收", "quanyi_check.py"), ("水面性能", "puqing_water.py"),
            ("提升植被层次", "GardenLife.cpp"), ("植被性能", "首次注册"),
            ("斗拱", "detail_joinery.py"), ("角色动画", "PilgrimMotion.h"),
            ("主角建模", "PilgrimVisual.cpp"), ("怪物建模", "NewtMotion.h"),
            ("优化存档恢复", "Expedition.cpp"), ("优化场景性能", "benchmark.sh"),
            ("pbr", "surface_materials.py")
        ]:
            with self.subTest(query=query):
                output = self.invoke("find", query)
                self.assertIn(target, output)
                self.assertIn(len(output.splitlines()) - 2, (1, 2, 3))
        self.assertIn("没有匹配", self.invoke("find", "unknown-xyz", success=False))

    def test_isolated_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            doc = root / "notes with spaces.md"
            doc.write_text("```\n## 水\n```\n## 水\n", encoding="utf-8")
            (root / "link.md").symlink_to(doc)
            index = root / "RESOURCE_INDEX.md"

            def write(ref):
                index.write_text(f"| 水 | 测试 | {ref} | 待核 |\n", encoding="utf-8")

            write("`notes with spaces.md#水`")
            self.assertIn("spaces.md:4", self.invoke("find", "水", cwd=root))
            for ref in ["`notes with spaces.md#失效`", "`../notes.md`", "`link.md`",
                        "`missing.md`", "`a` `b` `c` `d`", "`/tmp/outside`"]:
                with self.subTest(ref=ref):
                    write(ref)
                    self.assertIn("RESOURCE_INDEX.md", self.invoke("check", cwd=root, success=False))
            doc.write_text("## 水\n## 水\n", encoding="utf-8")
            write("`notes with spaces.md#水`")
            self.assertIn("匹配 2 次", self.invoke("check", cwd=root, success=False))

    def test_metadata_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for folder in ["Art", "Saved", ".git-test", "Intermediate"]:
                (root / folder).mkdir()
                (root / folder / "sample.blend").write_bytes(b"\xff\x00")
            output = self.invoke("scan", "blend", cwd=root)
            self.assertIn("Art/", output)
            self.assertIn("共 1 个文件", output)


if __name__ == "__main__":
    unittest.main()

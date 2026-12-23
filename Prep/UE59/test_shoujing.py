"""Keep mountain gate preloading aligned with the meshes, materials and audio in use."""
from pathlib import Path
import re
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"Tools"))
import yuyin_check as entry


class ApproachTest(unittest.TestCase):
    def test_asset_targets(self):
        code=ROOT/"Source/JinCi"
        block=(code/"FirstSteps.cpp").read_text().split("void AJinCiMode::InitGame(",1)[1]
        targets=re.findall(r'TEXT\("(/Game/[^"]+)"\)',block.split("RequestAsyncLoad(",1)[0])
        # Both preload sites and the road renderer share a single edition selector.
        selector=(code/"GardenEdition.h").read_text().split("const TCHAR* RoadPath()",1)[1].split("}",1)[0]
        roads=re.findall(r'TEXT\("(/Game/[^"]+)"\)',selector)
        self.assertEqual(roads,["/Game/Lushi/M_LushiRoad.M_LushiRoad",
                                "/Game/Qingjie/M_QingjieRoad.M_QingjieRoad"])
        self.assertIn("Variant().Lushi ?",selector)
        self.assertEqual(block.split("RequestAsyncLoad(",1)[0].count("JinCiGarden::RoadPath()"),1)
        preload=block.split("void AJinCiMode::PrepareApproachFinishes()",1)[1].split("RequestAsyncLoad(",1)[0]
        self.assertEqual(preload.count("JinCiGarden::RoadPath()"),1)
        self.assertIn("JinCiGarden::RoadPath()", (code/"TempleWalk.cpp").read_text())
        targets.extend(roads)
        # One north pond finish per run, including the historical variants.
        north=("Yeying","Suibo","Lianmai")
        # Gate channels select exactly one water material per edition as well.
        channels=("/Game/Chengli/M_ChengliWater.M_ChengliWater","/Game/Quying/M_QuyingWater.M_QuyingWater","/Game/Taigen/M_SuhenWater.M_SuhenWater")
        self.assertEqual(len(targets),18+len(roads)+len(north)+len(channels))
        self.assertIn(f'Variant().Chengli ? TEXT("{channels[0]}") : JinCiGarden::Variant().Quying ? '
                      f'TEXT("{channels[1]}") : TEXT("{channels[2]}")',
                      " ".join(block.split()))
        self.assertEqual(len(set(targets)),len(targets))
        for edition in north:
            self.assertIn(f"/Game/Xingying/M_{edition}Water.M_{edition}Water",targets)
        self.assertIn('Variant().Suibo ? TEXT("/Game/Xingying/M_SuiboWater.',block)
        consumers="\n".join((code/f).read_text() for f in ("TempleWalk.cpp","MeasureFlow.cpp","GardenLife.cpp"))
        consumers+="\n"+selector
        cook=(ROOT/"Config/DefaultGame.ini").read_text()
        for target in targets:
            package,asset=target.rsplit(".",1)
            with self.subTest(asset=asset):
                self.assertEqual(package.rsplit("/",1)[1],asset)
                self.assertIn('"'+target+'"',consumers)
                self.assertNotIn(asset,("M_XiliWater","M_HanfangWater"))
                self.assertIn('DirectoriesToAlwaysCook=(Path="'+package.rsplit("/",1)[0]+'")',cook)
                self.assertTrue((ROOT/"Content"/(package[6:]+".uasset")).is_file())

    def test_pool_loading(self):
        current=("JC_POOL_LOAD legacy=0 shallow=0 fallback=0 material=M_QiuyingWater\n"
                 "JC_QUANTING_POOLS count=9 material=M_QiuyingWater\n")
        entry.check_water(current)
        entry.check_water(current.replace("=0 shallow=0","=1 shallow=1"),old=True)
        for changed in (current.replace("shallow=0","shallow=1"),current.replace("legacy=0","legacy=1"),
                        current.replace("count=9","count=8"),current*2):
            with self.assertRaises(ValueError):
                entry.check_water(changed)
        for level,material in enumerate(("M_XiliWater","M_HanfangWater"),1):
            flag="shallow" if level==1 else "legacy"
            water=current.replace(flag+"=0",flag+"=1").replace("fallback=0",f"fallback={level}")
            water=water.replace("M_QiuyingWater",material)
            water+=f"JC_QIUYING pools=0 profile=0x0 material={material}\n"
            water+="JC_QUANTING_LILIES count=45 mesh=SM_QuantingLily collision=0\n"
            bank="9 stones=714 triangles=39984" if level==1 else "0 stones=0 triangles=0"
            water+=f"JC_XILI pools={bank} bank=M_XiliBank\n"
            entry.check_water(water,fallback=level)
            for changed in (water+"JC_XINGYING pond=1",water.replace("45","44"),water.replace("0x0","1281x3"),
                            water.replace("stones=","stones=3"),water+"JC_QIUYING pools=9 profile=1281x3",
                            water+"JC_QUANTING_LILIES count=0"):
                with self.assertRaises(ValueError):
                    entry.check_water(changed,fallback=level)

    def test_loading_window(self):
        build="JC_TEMPLE_WALK pieces=4419 supports=136 ready=1\n"
        queue="JC_SHOUJING requested=21 completed=21 lead_ms=17.325\n"
        entry.check_approach(build,False)
        entry.check_approach(queue+build,True)
        # A new game can reach the gate immediately. Synchronous fallback
        # is permitted then, but not in the settled transition benchmark.
        pending=queue.replace("completed=21","completed=13")+build
        entry.check_approach(pending,True,settled=False)
        for bad in (pending,build,queue+queue+build,build+queue,
                    queue.replace("lead_ms=17.325","lead_ms=0.000")+build,
                    queue.replace("completed=21","completed=22")+build):
            with self.assertRaises(ValueError):
                entry.check_approach(bad,True)
        with self.assertRaises(ValueError):
            entry.check_approach(queue+build,False)

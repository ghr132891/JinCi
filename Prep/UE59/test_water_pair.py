"""Regression cases for paired UE camera captures and approach shadow selection."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Tools"))
import check_playtest
import water_pair as pair


class PairedCaptureTests(unittest.TestCase):
    def test_crown_slots(self):
        log='LogInit: Command Line: -JinCiBench -JinCiQuantingBench -JinCiQiuzhiBench -JinCiXingmuPair -csvGpuStats\n'
        for i,mode in enumerate(pair.ORDER):
            log+=f'JC_WATER_PAIR block={i} mode={mode} bound=1 material=M_Water\n'
            name='M_XingmuGrove' if mode else 'M_LintingGrove'
            log+=f'JC_XINGMU_PAIR block={i} material={name} bound=20 far=6\n'
        pair.verify_crown(log)
        pair.verify_crown(log.replace('-csvGpuStats','-JinCiFrameOnly'))
        for a,b in (('M_Water','M_Other'),('bound=20','bound=19'),('far=6','far=7'),
                    ('M_XingmuGrove','M_LintingGrove'),('block=4','block=3'),
                    ('-csvGpuStats','-csvGpuStats -JinCiCanopyPair'),
                    ('-csvGpuStats','-csvGpuStats -JinCiOldAnpu')):
            with self.assertRaises(AssertionError):
                pair.verify_crown(log.replace(a,b,1))
        pose=[-15759.,5510.,3841.,.6604,-.7254,.1941,-.1306,.1435,.981]
        pair.verify_views([[pose]*72 for _ in pair.ORDER],False,crown=True)
        for axis in (0,5):
            pose[axis]+=.1
            with self.assertRaises(AssertionError):
                pair.verify_views([[pose]*72 for _ in pair.ORDER],False,crown=True)
            pose[axis]-=.1

    def test_listening_tiles(self):
        log='LogInit: Command Line: -JinCiBench -JinCiQuantingBench -JinCiTingwaBench -JinCiTingwaPair -csvGpuStats\n'
        for i,mode in enumerate(pair.ORDER):
            log+=f'JC_WATER_PAIR block={i} mode={mode} bound=1 material=M_Limestone\n'
            log+=f'JC_TINGWA_PAIR plain={60*(1-mode)} detailed={20*mode}\n'
        pair.verify_tiles(log)
        pair.verify_tiles(log.replace('-csvGpuStats','-JinCiFrameOnly'))
        paired=log.replace('-csvGpuStats','-csvGpuStats -JinCiTongqinBench').replace('plain=60','plain=20')
        self.assertTrue(pair.verify_tiles(paired))
        self.assertFalse(pair.verify_tiles(log.replace('-csvGpuStats','-csvGpuStats -JinCiOldTongqin')))
        for wrong in (paired.replace('plain=20','plain=60'),paired.replace('-csvGpuStats','-csvGpuStats -JinCiOldTongqin')):
            with self.assertRaises(AssertionError):
                pair.verify_tiles(wrong)
        for bad in ('-JinCiOldTingwa','-JinCiRoofPair','-csvGpuStats -JinCiFrameOnly'):
            with self.assertRaises(AssertionError):
                pair.verify_tiles(log.replace('-csvGpuStats',bad))
        for a,b in (('plain=0','plain=60'),('detailed=20','detailed=19'),('bound=1','bound=0'),
                    ('block=4','block=3'),('TingwaBench','RongtaiBench')):
            with self.assertRaises(AssertionError):
                pair.verify_tiles(log.replace(a,b,1))
        pose=[-16308.,5600.,3784.,.511,.7371,-.4422,.252,.3634,.8969]
        pair.verify_views([[pose]*72 for _ in pair.ORDER],False,tiles=True)
        for axis in (1,4):
            pose[axis]+=1
            with self.assertRaises(AssertionError):
                pair.verify_views([[pose]*72 for _ in pair.ORDER],False,tiles=True)
            pose[axis]-=1

    def test_matching_motion_and_drift(self):
        def sample(i):
            return [-20651.924+8*i, -49, 3863.609, 1., 0., 0., 0., 0., 1.]
        cameras = [[sample(i) for i in range(72)] for _ in pair.ORDER]
        pair.verify_views(cameras, True)
        cameras[5][35][0] += 0.015
        with self.assertRaises(AssertionError):
            pair.verify_views(cameras, True)

    def test_wrong_path_all_blocks(self):
        pose = [-20125., -244., 3710., 1., 0., 0., 0., 0., 1.]
        cameras = [[pose]*72 for _ in pair.ORDER]
        pair.verify_views(cameras, False)
        with self.assertRaises(AssertionError):
            pair.verify_views(cameras, True)

    def test_missing_metal_counters_preserve_frame_data(self):
        headers = ['GPU/ShadowDepths', 'GPU/Basepass', 'FrameTime']
        blocks = [[[7., 6., i] for i in range(72)] for _ in pair.ORDER]
        blocks[2][51][0] = 0.
        blocks[4][8][1] = 0.
        passes = pair.gpu_samples(headers, blocks)
        for sub, full in zip(passes, blocks):
            self.assertEqual([r[-1] for r in sub], [i for i in range(72) if i not in (51,8)])
            self.assertEqual(len(full), 72)
        for i in range(8):
            blocks[0][i][0] = 0.
        with self.assertRaises(AssertionError):
            pair.gpu_samples(headers, blocks)

    def test_mirror_pass_timestamps(self):
        headers=['GPU/ShadowDepths','GPU/Basepass','GPU/Translucency']
        blocks=[[[7.,6.,1.] for _ in range(72)] for _ in pair.ORDER]
        blocks[2][6][2]=0.
        self.assertEqual(len(pair.gpu_samples(headers,blocks,mirror=True)[0]),71)
        self.assertEqual(len(pair.gpu_samples(headers,blocks)[0]),72)
        for i in range(8):
            blocks[0][i][2]=0.
        self.assertIsNone(pair.gpu_samples(headers,blocks,mirror=True))
        self.assertEqual(len(pair.gpu_samples(headers,blocks)[0]),72)

    def test_west_grove(self):
        log = ('LogInit: Command Line: -JinCiWestPair -JinCiCourt -ResX=1920 -ResY=1080 '
               '-novsync -csvGpuStats -ExecCmds="t.MaxFPS 0"\n'
               'JC_BENCH point=court pitch=-10 yaw=0 input=0 save=0\n')
        for i,m in enumerate(pair.ORDER):
            log+=f'JC_WATER_PAIR block={i} mode={m} bound=1 material=M_Bark\n'
            log+=f'JC_WEST_PAIR whole={2*(1-m)} sectors={6*m} shadows=6\n'
        self.assertFalse(pair.verify_switches(log))
        self.assertFalse(pair.verify_switches(log.replace('-csvGpuStats','-JinCiFrameOnly')))
        for a,b in [('sectors=6','sectors=5'),('whole=0','whole=2'),('shadows=6','shadows=5'),
                    ('M_Bark','M_Spray'),('pitch=-10','pitch=-12')]:
            with self.assertRaises(AssertionError):
                pair.verify_switches(log.replace(a,b,1))
        pose=[-4593.9233,84.,673.6093,1.,0.,0.,0.,0.,1.]
        views=[[pose]*72 for _ in pair.ORDER]
        pair.verify_views(views,False,west=True)
        with self.assertRaises(AssertionError):
            pair.verify_views(views,False,margin=True)

    def test_cezhi_pair(self):
        log = ('LogInit: Command Line: -JinCiWestPair -JinCiCezhiPair -JinCiCourt -ResX=1920 '
               '-ResY=1080 -novsync -JinCiFrameOnly -ExecCmds="t.MaxFPS 0"\n'
               'JC_BENCH point=cezhi input=0 save=0\n'
               'JC_CHENGTING bank=SM_ChengtingBank lilies=SM_ChengtingLilies shared_wet=1\n'
               'JC_ART_CAMERA eye=X=-3840.000 Y=-1780.000 Z=868.000 '
               'target=X=-4140.000 Y=-2402.000 Z=1080.000 fov=48.0\n')
        for i,m in enumerate(pair.ORDER):
            log+=f'JC_WATER_PAIR block={i} mode={m} bound=1 material=M_Bark\n'
            log+=f'JC_WEST_PAIR whole={2*(1-m)} sectors={2*m} shadows=6\n'
        self.assertFalse(pair.verify_switches(log))
        for far in ['bank=1 pads=0','bank=0 pads=1','bank=1 pads=1']:
            with self.assertRaises(AssertionError):
                pair.verify_switches(log+'JC_CHENGTING_RANGE '+far+'\n')
        for old,new in [('sectors=2','sectors=6'),('fov=48','fov=45'),('-JinCiWestPair',''),
                        ('-JinCiCourt','-JinCiOldCezhi'),('whole=0','whole=1')]:
            with self.assertRaises(AssertionError):
                pair.verify_switches(log.replace(old,new,1))
        views=[[[-3840,-1780,868,1.,0.,0.,0.,0.,1.]]*72 for _ in pair.ORDER]
        pair.verify_views(views,False,west=True,cezhi=True)
        with self.assertRaises(AssertionError):
            pair.verify_views(views,False,west=True)

    def test_genpan_pair(self):
        log = ('LogInit: Command Line: -JinCiGenpanPair -JinCiCourt -ResX=1920 '
               '-ResY=1080 -novsync -JinCiFrameOnly -ExecCmds="t.MaxFPS 0"\n'
               'JC_BENCH point=genpan input=0 save=0\n'
               'JC_ART_CAMERA eye=X=-4070.000 Y=-4120.000 Z=267.000 '
               'target=X=-4358.000 Y=-4435.000 Z=177.000 fov=52.0\n')
        for i,m in enumerate(pair.ORDER):
            log+=f'JC_WATER_PAIR block={i} mode={m} bound=1 material=M_Limestone\n'
            log+=f'JC_WEST_PAIR whole={3*(1-m)} sectors={3*m} shadows=6\n'
        self.assertFalse(pair.verify_switches(log))
        for old,new in [('sectors=3','sectors=2'),('fov=52','fov=49'),('M_Limestone','M_Bark'),
                        ('-JinCiCourt','-JinCiOldGenpan'),('whole=0','whole=1')]:
            with self.assertRaises(AssertionError):
                pair.verify_switches(log.replace(old,new,1))
        views=[[[-4070,-4120,267,1.,0.,0.,0.,0.,1.]]*72 for _ in pair.ORDER]
        pair.verify_views(views,False,genpan=True)
        with self.assertRaises(AssertionError):
            pair.verify_views(views,False,west=True,cezhi=True)

    def test_xilan_pair(self):
        log=('LogInit: Command Line: -JinCiXilanPair -JinCiCourt -ResX=1920 '
             '-ResY=1080 -novsync -JinCiFrameOnly -ExecCmds="t.MaxFPS 0"\n'
             'JC_BENCH point=xilan input=0 save=0\n'
             'JC_ART_CAMERA eye=X=-2370.000 Y=-2625.000 Z=213.500 '
             'target=X=-2046.000 Y=-2950.000 Z=171.000 fov=56.0\n')
        for i,m in enumerate(pair.ORDER):
            mat='M_XilanPool' if m else 'M_HuitanPool'
            log+=f'JC_WATER_PAIR block={i} mode={m} bound=1 material={mat}\n'
        self.assertFalse(pair.verify_switches(log))
        for old,new in [('M_XilanPool','M_HuitanPool'),('fov=56','fov=50'),('M_HuitanPool','M_XilanWake'),
                        ('-JinCiCourt','-JinCiOldXilan'),('-JinCiCourt','-JinCiBankPair')]:
            with self.assertRaises(AssertionError):
                pair.verify_switches(log.replace(old,new,1))

    def test_qingwu_pair(self):
        log=('LogInit: Command Line: -JinCiQingwuPair -ResX=1920 -ResY=1080 '
             '-novsync -JinCiFrameOnly -ExecCmds="t.MaxFPS 0"\n'
             'JC_BENCH point=court pitch=-10 yaw=0 input=0 save=0\n')
        for i,m in enumerate(pair.ORDER):
            water='M_QingwuPool' if m else 'M_XilanPool'
            log+=f'JC_WATER_PAIR block={i} mode={m} bound=1 material={water}\n'
        self.assertFalse(pair.verify_switches(log))
        for old,new in [('M_XilanPool','M_QingwuPool'),('M_QingwuPool','M_QingwuWake'),
                        ('pitch=-10','pitch=0'),('-JinCiFrameOnly','-JinCiFrameOnly -JinCiOldQingwu')]:
            with self.assertRaises(AssertionError):
                pair.verify_switches(log.replace(old,new,1))

    def test_wangchi_pair(self):
        log=('LogInit: Command Line: -JinCiWangchiPair -ResX=1920 -ResY=1080 '
             '-novsync -JinCiFrameOnly -ExecCmds="t.MaxFPS 0"\n'
             'JC_BENCH point=court pitch=-10 yaw=0 input=0 save=0\n')
        for i,m in enumerate(pair.ORDER):
            log+=f'JC_WATER_PAIR block={i} mode={m} bound=1 material=MID_M_TaitingStone_1\n'
            log+=f'JC_CREST_PAIR full={1-m} high={m} near=0 ready=1\n'
        self.assertFalse(pair.verify_switches(log))
        for old,new in [('high=1','high=0'),('full=0','full=1'),('near=0','near=1'),
                        ('ready=1','ready=0'),('Stone_1','Stone_2'),('yaw=0','yaw=6'),
                        ('-JinCiFrameOnly','-JinCiFrameOnly -JinCiOldWangchi')]:
            with self.assertRaises(AssertionError):
                pair.verify_switches(log.replace(old,new,1))

    def test_chuiman_pair(self):
        log=('LogInit: Command Line: -JinCiXilanPair -JinCiChuimanPair -ResX=1920 '
             '-ResY=1080 -novsync -JinCiFrameOnly -ExecCmds="t.MaxFPS 0"\n'
             'JC_BENCH point=xilan input=0 save=0\n'
             'JC_ART_CAMERA eye=X=-2370.000 Y=-2625.000 Z=213.500 '
             'target=X=-2046.000 Y=-2950.000 Z=171.000 fov=56.0\n')
        for i,m in enumerate(pair.ORDER):
            log+=f'JC_WATER_PAIR block={i} mode={m} bound=1 material=MID_M_TaitingStone_1\n'
            log+=f'JC_VINE_PAIR old={8*(1-m)} new={8*m} far=0\n'
        self.assertFalse(pair.verify_switches(log))
        for old,new in [('new=8','new=7'),('old=0','old=8'),('far=0','far=1'),
                        ('Stone_1','Stone_2'),('-JinCiXilanPair','-JinCiOldChuiman')]:
            with self.assertRaises(AssertionError):
                pair.verify_switches(log.replace(old,new,1))

    def test_dongbai_pair(self):
        log = ('LogInit: Command Line: -JinCiDongbaiPair -JinCiCourt -ResX=1920 '
               '-ResY=1080 -novsync -JinCiFrameOnly -ExecCmds="t.MaxFPS 0"\n'
               'JC_BENCH point=court pitch=-10 yaw=0 input=0 save=0\n')
        for i,m in enumerate(pair.ORDER):
            log+=f'JC_WATER_PAIR block={i} mode={m} bound=1 material=M_Bark\n'
            log+=f'JC_WEST_PAIR whole={2*(1-m)} sectors={2*m} shadows=6\n'
        self.assertFalse(pair.verify_switches(log))
        low=log.replace('-JinCiDongbaiPair','-JinCiYinlinPair')
        self.assertFalse(pair.verify_switches(low))
        for invalid in ['-JinCiDongbaiPair','-JinCiOldYinlin','-JinCiOldDongbai']:
            with self.assertRaises(AssertionError):
                pair.verify_switches(low.replace('-JinCiCourt',invalid))
        for old,new in [('sectors=2','sectors=1'),('whole=0','whole=1'),('M_Bark','M_Spray'),
                        ('pitch=-10','pitch=0'),('shadows=6','shadows=7'),
                        ('-JinCiCourt','-JinCiOldDongbai'),('-JinCiCourt','-JinCiYunbaiPair')]:
            with self.assertRaises(AssertionError):
                pair.verify_switches(log.replace(old,new,1))

    def test_yunbai_pair(self):
        log = ('LogInit: Command Line: -JinCiYunbaiPair -JinCiCourt -ResX=1920 '
               '-ResY=1080 -novsync -JinCiFrameOnly -ExecCmds="t.MaxFPS 0"\n'
               'JC_BENCH point=yunbai input=0 save=0\n'
               'JC_ART_CAMERA eye=X=-5350.000 Y=-3400.000 Z=964.000 '
               'target=X=-7090.000 Y=-3550.000 Z=1360.000 fov=65.0\n')
        for i,m in enumerate(pair.ORDER):
            log+=f'JC_WATER_PAIR block={i} mode={m} bound=1 material=M_Bark\n'
            log+=f'JC_WEST_PAIR whole={2*(1-m)} sectors={2*m} shadows=6\n'
        self.assertFalse(pair.verify_switches(log))
        for old,new in [('sectors=2','sectors=6'),('fov=65','fov=45'),('M_Bark','M_Spray'),
                        ('-JinCiCourt','-JinCiOldYunbai'),('-JinCiCourt','-JinCiWestPair')]:
            with self.assertRaises(AssertionError):
                pair.verify_switches(log.replace(old,new,1))
        views=[[[-5350,-3400,964,1.,0.,0.,0.,0.,1.]]*72 for _ in pair.ORDER]
        pair.verify_views(views,False,yunbai=True)
        with self.assertRaises(AssertionError):
            pair.verify_views(views,False,west=True)

    def test_zhiya_pair(self):
        log=self.shrub_log().replace('-JinCiCourt','-JinCiCourt -JinCiZhiyaPair').replace('point=xiye','point=zhiya')
        self.assertFalse(pair.verify_switches(log))
        for old,new in [('-JinCiXiyePair',''),('point=zhiya','point=xiye'),
                        ('-JinCiCourt','-JinCiOldZhiya'),('-JinCiGenpanPair','')]:
            with self.assertRaises(AssertionError):
                pair.verify_switches(log.replace(old,new,1))

    def shrub_log(self):
        log = ('LogInit: Command Line: -JinCiGenpanPair -JinCiXiyePair -JinCiCourt -ResX=1920 '
               '-ResY=1080 -novsync -JinCiFrameOnly -ExecCmds="t.MaxFPS 0"\n'
               'JC_BENCH point=xiye input=0 save=0\n'
               'JC_ART_CAMERA eye=X=-4090.000 Y=-4300.000 Z=246.000 '
               'target=X=-4340.000 Y=-4515.000 Z=238.000 fov=41.0\n')
        for i,m in enumerate(pair.ORDER):
            log+=f'JC_WATER_PAIR block={i} mode={m} bound=1 material=M_Limestone\n'
            log+=f'JC_WEST_PAIR whole={3*(1-m)} sectors={3*m} shadows=6\n'
        return log

    def test_xiye_pair(self):
        log=self.shrub_log()
        self.assertFalse(pair.verify_switches(log))
        for old,new in [('sectors=3','sectors=2'),('fov=41','fov=52'),('M_Limestone','M_Bark'),
                        ('-JinCiCourt','-JinCiOldXiye'),('-JinCiGenpanPair','')]:
            with self.assertRaises(AssertionError):
                pair.verify_switches(log.replace(old,new,1))
        views=[[[-4090,-4300,246,1.,0.,0.,0.,0.,1.]]*72 for _ in pair.ORDER]
        pair.verify_views(views,False,genpan=True,xiye=True)
        with self.assertRaises(AssertionError):
            pair.verify_views(views,False,genpan=True)

    def test_split_bank(self):
        log = ('LogInit: Command Line: -JinCiBankPair -JinCiTaitingBench '
               '-ResX=1920 -ResY=1080 -novsync -csvGpuStats -ExecCmds="t.MaxFPS 0"\n'
               'JC_ART_CAMERA eye=X=-2370.000 Y=-2625.000 Z=213.500 '
               'target=X=-2046.000 Y=-2950.000 Z=171.000 fov=56.0\n')
        for i,m in enumerate(pair.ORDER):
            log+=f'JC_WATER_PAIR block={i} mode={m} bound=1 material=MID_M_TaitingStone_0\n'
            log+=f'JC_BANK_PAIR whole={1-m} shown={8*m} far=0\n'
        self.assertFalse(pair.verify_switches(log))
        self.assertFalse(pair.verify_switches(log.replace('-csvGpuStats','-JinCiFrameOnly')))
        for a,b in [('shown=8','shown=7'),('whole=0','whole=1'),('far=0','far=1'),
                    ('Stone_0','Stone_1'),('fov=56.0','fov=60.0')]:
            with self.assertRaises(AssertionError):
                pair.verify_switches(log.replace(a,b,1))
        pose=[-2370.,-2625.,213.5,1.,0.,0.,0.,0.,1.]
        views=[[pose]*72 for _ in pair.ORDER]
        pair.verify_views(views,False,margin=True)
        with self.assertRaises(AssertionError):
            pair.verify_views(views,False,bed=True)

    def test_root_contact(self):
        log = ('LogInit: Command Line: -JinCiBedPair -JinCiTingpuBench -JinCiZesuiBench '
               '-ResX=1920 -ResY=1080 -novsync -csvGpuStats -ExecCmds="t.MaxFPS 0"\n'
               'JC_ART_CAMERA eye=X=1925.000 Y=-1792.000 Z=-650.000 '
               'target=X=1713.000 Y=-1582.000 Z=-671.000 fov=60.0\n')
        for i,mode in enumerate(pair.ORDER):
            mat='M_QianhenBed' if mode else 'M_ZemaiBed'
            log+=f'JC_WATER_PAIR block={i} mode={mode} bound=1 material=MID_{mat}_0\n'
        self.assertFalse(pair.verify_switches(log))
        self.assertFalse(pair.verify_switches(log.replace('-csvGpuStats','-JinCiFrameOnly')))
        for old,new in [('M_QianhenBed','M_ZemaiBed'),('bound=1','bound=0'),('fov=60.0','fov=61.0'),
                        ('-JinCiZesuiBench',''),('-csvGpuStats',''),('mode=0','mode=1'),
                        ('-csvGpuStats','-csvGpuStats -JinCiFrameOnly')]:
            with self.assertRaises(AssertionError):
                pair.verify_switches(log.replace(old,new,1))
        pose=[1925.,-1792.,-650.,1.,0.,0.,0.,0.,1.]
        views=[[pose]*72 for _ in pair.ORDER]
        pair.verify_views(views,False,bed=True)
        with self.assertRaises(AssertionError):
            pair.verify_views(views,False,mirror=True)

    def test_canal_reflection(self):
        log = ('LogInit: Command Line: -JinCiMirrorPair -JinCiLianboBench -ResX=1920 '
               '-ResY=1080 -novsync -csvGpuStats -ExecCmds="t.MaxFPS 0"\n'
               'JC_ART_CAMERA eye=X=2060.000 Y=1680.000 Z=-390.000 '
               'target=X=1660.000 Y=2130.000 Z=-640.000 fov=61.0\n')
        for i,mode in enumerate(pair.ORDER):
            mat='M_Shoulan' if mode else 'M_Lianbo'
            log+=f'JC_WATER_PAIR block={i} mode={mode} bound=1 material={mat}\n'
        self.assertFalse(pair.verify_switches(log))
        for old,new in [('M_Shoulan','M_Lianbo'),('bound=1','bound=0'),('fov=61.0','fov=60.0'),
                        ('-JinCiLianboBench',''),('mode=0','mode=1')]:
            with self.assertRaises(AssertionError):
                pair.verify_switches(log.replace(old,new,1))
        pose=[2060.,1680.,-390.,1.,0.,0.,0.,0.,1.]
        views=[[pose]*72 for _ in pair.ORDER]
        pair.verify_views(views,False,mirror=True)
        with self.assertRaises(AssertionError):
            pair.verify_views(views,False)

    def test_shadow_switches(self):
        log = ('LogInit: Command Line: -JinCiShadowPair -JinCiTrackPair -ResX=1920 '
               '-ResY=1080 -novsync -csvGpuStats -ExecCmds="t.MaxFPS 0"\n'
               'JC_TRACK paper frames=100\n')
        for i, mode in enumerate(pair.ORDER):
            log += f'JC_WATER_PAIR block={i} mode={mode} bound=1 material=MID_M_JianboWater_0\n'
            if not i or pair.ORDER[i-1] != mode:
                log += f'JC_LIANJING trim={mode} casts={40-20*mode} total=40 changed=20 reset=1\n'
        self.assertTrue(pair.verify_switches(log))
        for old, new in [('block=3', 'block=2'), ('bound=1', 'bound=0'),
                         ('MID_M_JianboWater_0', 'M_Spring'), ('trim=1 casts=20', 'trim=0 casts=40')]:
            with self.assertRaises(AssertionError):
                pair.verify_switches(log.replace(old, new, 1))

    def paper_log(self):
        log = ('LogInit: Command Line: -JinCiPaperPair -JinCiTrackPair -ResX=1920 '
               '-ResY=1080 -novsync -csvGpuStats -ExecCmds="t.MaxFPS 0"\n'
               'JC_TRACK paper frames=100\nJC_LIANJING trim=1 casts=19 total=40 changed=21 reset=1\n'
               'JC_YUANCUI enabled=1 far=8 beds=9 saved=53760 changed=8 reset=1\n'
               'JC_YINGLING x=-19800.0 y=0.0 z=3611.47 nx=-1.0000 ny=-0.0045 roll=-0.0027\n'
               'JC_YINGLING x=-19800.0 y=0.0 z=3614.97 nx=-0.9962 ny=-0.0871 roll=-0.0231\n')
        for i, mode in enumerate(pair.ORDER):
            mat = 'Yingling' if mode else 'Jianbo'
            log += f'JC_WATER_PAIR block={i} mode={mode} bound=1 material=MID_M_{mat}Water_0\n'
        return log

    def test_roof_shadow_blocks(self):
        log = self.paper_log().replace('-JinCiPaperPair', '-JinCiRoofPair').replace('JianboWater','YinglingWater')
        header, *blocks = log.split('JC_WATER_PAIR ')
        log = header + 'JC_YANYING groups=2 instances=9\n'
        for mode, block in zip(pair.ORDER, blocks):
            log += f'JC_WATER_PAIR {block}JC_ROOF_PAIR proxy={mode} sources=2\n'
        self.assertTrue(pair.verify_switches(log))
        for old, new in [('sources=2','sources=1'), ('instances=9','instances=8'),
                         ('proxy=1','proxy=0'), ('JC_ROOF_PAIR proxy=1 sources=2',''),
                         ('M_YinglingWater','M_JianboWater')]:
            with self.assertRaises(AssertionError):
                pair.verify_switches(log.replace(old,new,1))

    def test_paper_reflection_blocks(self):
        log = self.paper_log()
        self.assertTrue(pair.verify_switches(log))
        for old, new in [('M_YinglingWater', 'M_JianboWater'), ('enabled=1', 'enabled=0'),
                         ('M_JianboWater', 'M_Spring'), ('trim=1', 'trim=0')]:
            with self.assertRaises(AssertionError):
                pair.verify_switches(log.replace(old, new, 1))

    def test_canopy_blocks(self):
        log = ('LogInit: Command Line: -JinCiCanopyPair -JinCiTrackPair -ResX=1920 '
               '-ResY=1080 -novsync -csvGpuStats -ExecCmds="t.MaxFPS 0"\n'
               'JC_TRACK paper frames=100\nJC_LIANJING trim=1 casts=19 total=40 changed=21 reset=1\n')
        for i, mode in enumerate(pair.ORDER):
            log += f'JC_WATER_PAIR block={i} mode={mode} bound=1 material=MID_M_JianboWater_0\n'
            if not i or pair.ORDER[i-1] != mode:
                log += f'JC_YUANCUI enabled={mode} far={8*mode} beds=9 saved={53760*mode} changed=8 reset=1\n'
        self.assertTrue(pair.verify_switches(log))
        for old, new in [('saved=53760', 'saved=0'), ('enabled=1', 'enabled=0'),
                         ('far=0', 'far=1'), ('trim=1', 'trim=0'), ('beds=9', 'beds=8')]:
            with self.assertRaises(AssertionError):
                pair.verify_switches(log.replace(old, new, 1))

    def test_canopy_route(self):
        # Bring the lone gold bed into far view, then approach the south juniper.
        log = ('JC_YUANCUI enabled=1 far=9 beds=10 saved=84000 changed=9 reset=1\n'
               'JC_YUANCUI enabled=1 far=10 beds=10 saved=87360 changed=1 reset=0\n'
               'JC_YUANCUI enabled=1 far=9 beds=10 saved=72800 changed=1 reset=0\n')
        check_playtest.inspect_canopies('run', log)
        for old, new in [('saved=84000', 'saved=1'), ('saved=87360', 'saved=85120'), ('changed=1', 'changed=2'),
                         ('far=10', 'far=8'), ('beds=10', 'beds=9'), ('saved=84000','saved=87360'), ('enabled=1', 'enabled=0')]:
            with self.assertRaises(ValueError):
                check_playtest.inspect_canopies('run', log.replace(old, new, 1))

    def test_restore_and_frame_budget(self):
        log = ('JC_LIANJING trim=1 casts=8 total=40 changed=32 reset=1\n'
               'JC_LIANJING trim=1 casts=9 total=40 changed=1 reset=0\n')
        check_playtest.inspect_walk_shadows('run', log)
        for old, new in [('casts=8', 'casts=0'), ('changed=1', 'changed=3'), ('trim=1', 'trim=0')]:
            with self.assertRaises(ValueError):
                check_playtest.inspect_walk_shadows('run', log.replace(old, new))


if __name__ == "__main__":
    unittest.main()

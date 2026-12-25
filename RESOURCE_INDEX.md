# 晋水崇影 · 资源索引

从玩家看到的问题选一行，先看一至三个入口。第三列用仓库相对路径，井号后是原文标题。版本号只定位制作记录，当前行为以工作树和实机为准。二进制路径用于定位，使用对应编辑器打开。先查局部实现，再考虑改全局参数。

**权属说明**　“内部”指仓库内代码、文档或资产，未在此确认对外授权。涉及外部照片、图板、采样、字体、模型或软件时，核对每一项的使用及再分发条款。参考图只作为观察依据。索引不授予新的权利。

| 关键词 | 用途与适用场景 | 本地入口 | 权属 |
| --- | --- | --- | --- |
| 协同开发 首次拉取 GitHub Desktop 分支协作 | 克隆工程、编译试玩、分工、提交与复测 | `CONTRIBUTING.md` `JinCi.uproject` `Tools/jinci.sh` | 内部 |
| 实景 晋祠 建筑 测绘 比例 | 区分现实依据和关卡调整，再核对源模型尺度 | `Art/Detail.md#实景依据与关卡取舍` `Art/JinCi_Detail.blend` | 内部，外部参考另核 |
| 斗拱 斗拱建模 屋檐 瓦顶 檐口 | 查斗拱、屋面截面和檐端生成，先判断缺口是否来自附加梁架 | `Art/Detail.md#模型与光照` `Tools/detail_joinery.py` | 内部 |
| 承檐 回廊 漏光 梁架 | 南院檐下亮缝和梁架遮挡，核对局部生成和导入 | `Art/Detail.md#1.126 承檐 · 南院池边与回廊` `Tools/chengyan.py` `Tools/chengyan_import.py` | 内部 |
| 龙柱 盘龙柱 圣母殿 | 检查前廊柱身轮廓、盘龙和观赏距离 | `Art/Detail.md#1.22 圣母殿 · 八龙绕柱` `Tools/detail_dragon.py` | 内部，实景参考另核 |
| 灯笼 灯饰 | 复查游戏美术取舍以及灯笼几何 | `Art/Detail.md#实景依据与关卡取舍` `Tools/detail_lantern.py` | 内部 |
| 材质 PBR 青瓦 木纹 石材 风化 粗糙度 | 核查表面取材、纹理生成和材质通道 | `Art/Surfaces.md#实现与边界` `Tools/pigments.py` `Tools/surface_materials.py` | 内部，取材另核 |
| 光照 日光 曝光 阴影 天空光 | 对比编辑器初始值与游玩时的分区光照 | `Art/Daylight.md#对照方法` `Tools/detail_light.py` `Source/JinCi/Daylight.cpp` | 内部 |
| 水面 水面反射 倒影 反射 蒲镜 水体 | 南院蒲草倒影的角度、遮挡及材质导入 | `Art/Surfaces.md#1.190 蒲镜 · 南院蒲草倒影` `Tools/pujing_rays.py` `Tools/pujing_import.py` | 内部 |
| 浮叶 南院浮叶 叶盘 莲盘 | 核对叶片布局和底层投影，区分独立浮叶与带花睡莲 | `Art/Surfaces.md#1.192 莲盘 · 南院浮叶` `Source/JinCi/SouthPads.h` `Tools/lianpan_water.py` | 内部 |
| 莲摇 浮叶漂移 动态浮叶 叶片晃动 接触阴影 浮叶阴影 | 查南院浮叶运动、波相与接触阴影同步 | `Art/Surfaces.md#1.193 莲摇 · 浮叶与接触阴影` `Tools/lianyao_wave.py` `Tools/lianyao_import.py` | 内部 |
| 睡莲 花苞 水线 莲隙 | 检查花茎、睡莲与水面的相交 | `Art/Surfaces.md#1.188 莲隙 · 南院睡莲水线` `Tools/lianxi_import.py` `Prep/UE59/test_lianxi.py` | 内部 |
| 植被 植被层次 草叶 蒲草 花草 量泉池 | 分辨程序植被轮廓、密度和近景细节 | `Art/GardenLife.md#1.189 蒲纹 · 量泉池边的蒲草` `Source/JinCi/GardenLife.cpp` `Prep/UE59/test_garden.py` | 内部 |
| 三索顺序 西索内廊 补布主柱 | 核对六种解扣路径、环廊转角、未布柱入殿与返回设柱台 | `Source/JinCi/Sansuo.h` `Source/JinCi/HighRoute.cpp` `Prep/UE59/test_sansuo.cpp` | 内部 |
| 六序复测 木伶回访 未布柱试战 | 从山门走六次，核对外配重、G 提示、退场回读、补柱和净泉回访 | `Tools/sansuo_study.sh` `Tools/sansuo_check.py` `Source/JinCi/Finale.cpp` | 内部 |
| 干台重试 机座落脚 浅台失足 | 核对听水潭的入口横台、东西机座、安全高度和跌落恢复 | `Source/JinCi/Gantai.h` `Prep/UE59/test_gantai.cpp` `Source/JinCi/DepthGameplay.cpp` | 内部 |
| 巨鲵重试 排水中断 听水潭撤离 | 检查 L08 中途松键、撤离重入、扣血与恢复后净泉 | `Tools/gantai_study.sh` `Tools/gantai_check.py` `Source/JinCi/DepthRoute.cpp` | 内部 |
| 四首复位 三柱折返 祭坛确认 | 核对中央祭坛二次确认、取消、重新转柱和完成后锁定 | `Source/JinCi/DepthGameplay.cpp` `Source/JinCi/Resonance.h` `Prep/UE59/test_resonance.cpp` | 内部 |
| 地宫双入口 侧洞南阶 双杯中途读档 | 从山门走到净泉，检查 L06 三柱折返和 L07 双杯载入、反向互倒与复位 | `Tools/guiliu_study.sh` `Tools/guiliu_check.py` `Source/JinCi/ShrineRoute.cpp` | 内部 |
| 殿后回泉口 南侧步道 格窗碰撞 山脚回泉 | 检查越墙净空、低坡、终幕前后格窗开合与失足退回 | `Source/JinCi/Houquan.h` `Source/JinCi/GateProcession.cpp` `Prep/UE59/test_houquan.cpp` | 内部 |
| 回泉口复测 殿后往返 | 复测净泉前屏障、读档与重演后 W 出发和 S 返回正殿 | `Tools/houquan_study.sh` `Tools/houquan_check.py` `Source/JinCi/Court.cpp` | 内部 |
| 空台召回 乘台互锁 | 检查回程台两端召回、行程和连按保护 | `Source/JinCi/Huitai.h` `Prep/UE59/test_huitai.cpp` `Source/JinCi/WaterPalace.cpp` | 内部 |
| 回程台 升降台停靠 听水潭补领 铜楔返程 | 核对地宫与殿前的交互、乘梯中断及原停靠点存档 | `Source/JinCi/DepthGameplay.cpp` `Source/JinCi/Expedition.cpp` `Source/JinCi/DepthRoute.cpp` | 内部 |
| 高梁先行 支线顺序 回程台复测 | 验证先布柱开闸再下地宫、往返补领奖励、回读和引流 | `Tools/huitai_study.sh` `Tools/huitai_check.py` `Source/JinCi/Court.cpp` | 内部 |
| 北廊石阶 高梁侧廊 偏殿入口 北岸登梁 | 低水后从北岸上二层，核对石阶、歇台、上层廊道与木台西侧开口 | `Source/JinCi/Beilang.h` `Source/JinCi/GateProcession.cpp` `Source/JinCi/Court.cpp` | 内部 |
| 北廊往返 偏殿复测 歇台返回 | 验证 W 登阶、S 下行、R 恢复、支线进度与绕行 | `Tools/beilang_study.sh` `Source/JinCi/HighRoute.cpp` `Prep/UE59/test_beilang.cpp` | 内部 |
| 西索断口 三索返梯 高梁接台 | 查实际跳距、接台范围、楼梯碰撞和安全点 | `Source/JinCi/Xisuo.h` `Source/JinCi/RafterGallery.cpp` `Prep/UE59/test_xisuo.cpp` | 内部 |
| 侧闸窄道 白阶绕行 水钮引流 | 检查窄道十块台板、开启与离开庭院后碰撞 | `Source/JinCi/Zhadao.h` `Source/JinCi/GateProcession.cpp` `Prep/UE59/test_zhadao.cpp` | 内部 |
| 钟楼朽板 朽木事件 解开木封 阵卫坠渊 | 预警落点、铜钉、木封与投影下坠，玩家踏板不触发 | `Source/JinCi/Xiumu.h` `Source/JinCi/GateProcession.cpp` `Source/JinCi/Court.cpp` | 内部 |
| 木封复测 钟楼混合路线 | 检查双卫独立归静、手动绞盘与后续通关 | `Tools/xiumu_study.sh` `Prep/UE59/test_xiumu.cpp` `Design/05-制作与验收.md#钟楼木封检查（1.367）` | 内部 |
| 双线通关 关卡跑通 三索接台复测 | 按顺序核对主线和潜行路线的跳跃、落台、回廊与引流 | `Design/05-制作与验收.md#关卡跑通检查（1.366）` `Source/JinCi/HighRoute.cpp` `Tools/level_routes.py` | 内部 |
| 梁口 南廊木台东沿 木台铜包 梁端木垫 | 检查木台侧向三处梁端、铜包、木纹走向和底部收口 | `Art/Detail.md#1.364 梁口 · 南廊木台东沿与转身松键` `Source/JinCi/Fengsui.cpp` `Tools/jinci_art.py` | 内部 |
| 梁口复测 转身松键 后退按键误报 | 同路线核对梁底近景、侧向后退转身、松键与开桥 | `Tools/liangkou_check.py` `Tools/guosun_study.sh` `Source/JinCi/Court.cpp` | 内部 |
| 涟影 鱼沼中景倒影 屋檐暗带 | 从南廊观察殿顶反射，核对波纹过滤与退水权重 | `Art/Surfaces.md#1.363 涟影 · 鱼沼中景倒影与南廊停步` `Tools/lianying.py` `Tools/yingbo_import.py` | 内部 |
| 涟影资源 涟影材质 | 核对静水与步波的五张纹理和交互参数 | `Content/Lianying/M_YingboPool.uasset` `Content/Lianying/M_YingboWake.uasset` `Prep/UE59/test_tingzhao.py` | 内部 |
| 涟影复测 南廊停步 铜羽松键 | 侧向停步与起跳、风盘往返、退水同路线对照 | `Tools/lianying_check.py` `Source/JinCi/Guosun.h` `Prep/UE59/test_guosun.cpp` | 内部 |
| 针叶 南廊柏叶透光 鳞叶遮罩 | 西段四株的叶缘裁切、枝梢背光与材质覆盖 | `Art/GardenLife.md#1.362 针叶 · 西段柏叶透光与侧向助跑` `Tools/zhenye_import.py` `Content/Zhenye/M_Zhenye.uasset` | 内部 |
| 针叶复测 侧向助跑 鼠标转向 铜羽侧跳 | 对照左右转向、侧移退回与跳跃落点 | `Tools/zhenye_check.py` `Tools/guosun_study.sh` `Source/JinCi/Guosun.h` | 内部 |
| 细针 南廊西段柏枝 近廊侧梢 | 核对西段四株近枝分叉、叶束固定点与材质槽 | `Art/GardenLife.md#1.361 细针 · 南廊西段柏枝与断口再起跳` `Tools/baixi.py` `Tools/langbai_fbx.py` | 内部 |
| 细针导入 细针资产 | 导入并核对 30,410 个三角面的柏枝模型和装配 | `Tools/langbai_import.py` `Content/Xizhen/SM_Xizhen_0_0.uasset` `Source/JinCi/Court.cpp` | 内部 |
| 细针复测 断口再起跳 铜羽后退 | 乘风和跳跃实机对照，核对慢走退回后重新助跑 | `Tools/xizhen_check.py` `Tools/guosun_study.sh` `Source/JinCi/Guosun.h` | 内部 |
| 疏蒲 西阶蒲叶 叶片弯垂 | 查看鱼沼西阶南北侧的折叶、弯垂、叶龄和风动 | `Art/Surfaces.md#1.360 疏蒲 · 西阶蒲叶与北侧乘风` `Source/JinCi/GardenLife.cpp` | 内部 |
| 疏蒲天空光 乘风长帧 飞行帧耗 | 固定植被，对比两种庭院天空光、编译状态和飞行窗口渲染开销 | `Tools/guiting_study.sh` `Tools/shupu_check.py` `Source/JinCi/GateSky.cpp` | 内部 |
| 疏蒲复测 北侧松键 从北岸乘风 | 检查松键、停步、沿岸倒行、风盘与南廊落点 | `Tools/shupu_check.py` `Source/JinCi/Xiyin.h` `Prep/UE59/test_xiyin.cpp` | 内部 |
| 壁纹 西阶水线倒影 岸石反射 | 核对静水与脚步波纹的反射面、压顶石高度及石缝 | `Art/Surfaces.md#1.359 壁纹 · 西阶水线倒影和临水退离` `Tools/biwen.py` `Tools/yingbo_import.py` | 内部 |
| 壁纹复测 西阶临水退离 | 键鼠靠岸、左右转身、斜向提示和退水对照 | `Tools/biwen_check.py` `Source/JinCi/Xiyin.h` `Prep/UE59/test_xiyin.cpp` | 内部 |
| 壁纹资源 西阶水线材质 | 核对静水及四路脚步事件资源 | `Content/Biwen/M_YingboPool.uasset` `Content/Biwen/M_YingboWake.uasset` `Prep/UE59/test_tingzhao.py` | 内部 |
| 收沿 西阶岸石 西阶支撑 | 核对西阶两侧的压顶石、内衬和靠近风盘的引导 | `Art/Surfaces.md#1.358 收沿 · 西阶岸石与再次乘风` `Tools/shouyan.py` `Content/Shouyan/SM_ShouyanStone.uasset` | 内部 |
| 收沿复测 风盘再次乘风 | 按 S 离开后按 W 返回，再次乘风和绞盘退水对照 | `Tools/shouyan_check.py` `Source/JinCi/Xiyin.h` `Prep/UE59/test_xiyin.cpp` | 内部 |
| 让风 风盘飘带遮挡 | 对照临水转身时角色头肩与飘带的位置、原材质和近景遮罩 | `Art/Detail.md#1.357 让风 · 风盘飘带与临水视线` `Tools/rangfeng_import.py` `Source/JinCi/Fengsui.cpp` | 内部 |
| 让风复测 风盘后退交互 | 检查转身、退离盘沿、提示熄灭与范围外按键 | `Tools/guiting_study.sh` `Tools/rangfeng_check.py` `Source/JinCi/Court.cpp` | 内部 |
| 积叶 风盘落叶 银杏叶柄 | 对照献殿前石道、临水铺石的接地高度与铜叶净空 | `Art/Detail.md#1.356 积叶 · 石道和风盘边的落叶` `Source/JinCi/GardenLife.cpp` `Tools/check_playtest.py` | 内部 |
| 积叶复测 风盘正向乘风 | 实测直行穿过落叶、提前交互、临水停步、乘风落地及横移对照 | `Tools/guiting_study.sh` `Tools/jiye_check.py` `Source/JinCi/Court.cpp` | 内部 |
| 避柱 献殿南柱 风盘视线 | 核对西阶风盘前转身、柱脚遮挡和弹簧臂长度 | `Art/Detail.md#1.355 避柱 · 献殿南柱与风盘视线` `Source/JinCi/Rangzhu.h` `Source/JinCi/Court.cpp` | 内部 |
| 避柱复测 风盘转身联测 | 核对转身连续性、乘风和过桥输入及风盘两侧帧耗 | `Tools/guiting_study.sh` `Tools/bizhu_check.py` `Prep/UE59/test_rangzhu.cpp` | 内部 |
| 岸波 风盘回波 石沿退水 水面反射 | 生成两段西岸临水石沿的回波和反光，检查静水和脚步涟漪材质 | `Art/Surfaces.md#1.354 岸波 · 西阶两段水线` `Tools/anbo.py` `Tools/yingbo_import.py` | 内部 |
| 岸波材质 西阶静水和涟漪 | 核对风盘附近水面加载的两份资源包 | `Content/Anbo/M_YingboPool.uasset` `Content/Anbo/M_YingboWake.uasset` | 内部 |
| 岸波复测 风盘退水对照 | 核对西阶水位曲线、乘风、过桥和键鼠路线 | `Tools/guiting_study.sh` `Tools/anbo_check.py` `Source/JinCi/Court.cpp` | 内部 |
| 南隙 西阶垂叶 风盘水岸草 | 核对西阶南侧下层石沿、压顶横缝、交叠铺石与风盘周围的植被 | `Art/Surfaces.md#1.353 南隙 · 风盘水岸与西阶南侧` `Source/JinCi/GardenLife.cpp` `Tools/check_playtest.py` | 内部 |
| 南隙复测 高水位乘风 退水过桥联测 | 对照临水近景、两次乘风、低水位过桥和交互半径 | `Tools/guiting_study.sh` `Tools/nanxi_check.py` `Source/JinCi/Court.cpp` | 内部 |
| 栏隙 栏脚草 压顶穿草 水岸根位 | 检查西阶北侧三簇水岸草与两道压顶石缝、土垫及风动根部 | `Art/Surfaces.md#1.352 栏隙 · 西阶临水草和压顶接缝` `Source/JinCi/GardenLife.cpp` `Tools/check_playtest.py` | 内部 |
| 西阶短回放 栏隙复测 西岸镜头切换 | 复核连续 395 步、17 个机位和西岸镜头切换前后的耗时 | `Tools/guiting_study.sh` `Tools/lanxi_check.py` `Source/JinCi/Court.cpp` | 内部 |
| 西阶缝草 草叶穿石 草根定位 | 复核西阶北侧两段石缝的根位、叶片高度和通行视线 | `Source/JinCi/GardenLife.cpp` `Tools/check_playtest.py` `Tools/xiguang_check.py` | 内部 |
| 西阶收口 西阶入口铺石 压顶与踏步 | 核对阶口压顶石的让位、错缝铺石与旧网格回退 | `Art/Surfaces.md#1.351 西阶 · 铺石收口与退水后过桥` `Tools/jiaopu.py` `Content/Xiguang/SM_XiguangWalkways.uasset` | 内部 |
| 西阶接近 连续过桥 快速回中 | 从北岸经临水转角到西阶，核对回中和桥心方向的按键交接 | `Source/JinCi/Zhuji.h` `Prep/UE59/test_zhuji.cpp` `Tools/xiguang_check.py` | 内部 |
| 北台天空光计时 退水长帧 渲染图峰值 | 固定石道版本，对照庭院直入的天空光和绞盘逐帧开销 | `Tools/guiting_study.sh` `Tools/jiaopu_check.py` `Tools/xiguang_check.py` | 内部 |
| 角铺 西北转角铺石 西阶步道 薄板重叠 | 核对西北步道、压顶与台面标高，生成倒角铺石 | `Art/Surfaces.md#1.350 角铺 · 西北转角铺石与北岸回退` `Tools/jiaopu.py` `Tools/baijie_walkways.py` | 内部 |
| 角铺网格 西北步道导入 | 导入并读回白阶和承枋的转角副本，校验面数与碰撞 | `Tools/jiaopu_import.py` `Content/Jiaopu/SM_JiaopuWalkways.uasset` `Content/Jiaopu/SM_JiaopuStone.uasset` | 内部 |
| 北岸回退 北岸落差 西北转身 转角回岸 | 验证低水位连续走过北岸、转角和西岸的方向键及高水位警告 | `Tools/jiaopu_check.py` `Tools/guiting_study.sh` `Source/JinCi/Xiyin.h` | 内部 |
| 西蕨 西北临水蕨丛 羽叶叶柄 | 细化西北蕨丛、蒲叶与下垂叶尖，保留转角石 | `Art/GardenLife.md#1.349 西蕨 · 西北临水蕨丛与退水回岸` `Tools/xijue.py` `Tools/fenan.py` | 内部 |
| 西蕨网格 西北蒲叶导入 | 成对导入和读回第 2、5 区，检查材质槽与碰撞 | `Tools/beipu_import.py` `Content/Chuiman/Xijue/SM_Xijue2.uasset` `Content/Chuiman/Xijue/SM_Xijue5.uasset` | 内部 |
| 退水回岸 西岸落差 回石道 | 验证高水位深水警告和退水后南北岸沿的方向键 | `Tools/xijue_check.py` `Tools/guiting_study.sh` `Source/JinCi/Xiyin.h` | 内部 |
| 风座 西阶石座 风盘铜扣 银杏引路 | 检查西阶风眼的座石、铜扣、叶片、材质与碰撞 | `Art/Detail.md#1.348 风座 · 西阶石座与侧向乘风` `Source/JinCi/Fengsui.cpp` `Tools/check_playtest.py` | 内部 |
| 侧向乘风 风座复测 | 复测普通右移与缓行左移、提前点按、乘风落地及帧耗 | `Tools/fengzuo_check.py` `Tools/guiting_study.sh` `Source/JinCi/Xiyin.h` | 内部 |
| 西漪 西岸浅滩 西岸转角水色 | 区分浅水底色与倒影，检查转角亮块、接触阴影和退水 | `Art/Surfaces.md#1.347 西漪 · 西岸浅水与乘风路线` `Tools/xiyi.py` `Tools/yingbo_import.py` | 内部 |
| 西漪材质 西岸浅水材质 | 复查静水和脚步波纹配对切换 | `Content/Xiyi/M_YingboPool.uasset` `Content/Xiyi/M_YingboWake.uasset` `Tools/check_playtest.py` | 内部 |
| 风眼停步 西岸乘风路线 | 从西北与西南角沿岸跑到风眼，按 E 上南廊 | `Source/JinCi/Xiyin.h` `Tools/guiting_study.sh` `Tools/xiyi_check.py` | 内部 |
| 西墩 西北转角石 西北池角 | 西北第 2 区压顶与退水砌石 | `Art/Surfaces.md#1.346 西墩 · 西岸转角石与临水撤离` `Tools/jiaodun.py` `Content/Chuiman/Xidun/SM_Xidun2.uasset` | 内部 |
| 西南转角石 西南池角 西墩导入 | 西南第 0 区与西北角配对导出、读回 | `Tools/fenan.py` `Tools/beipu_import.py` `Content/Chuiman/Xidun/SM_Xidun0.uasset` | 内部 |
| 西岸转角撤离 西岸石沿 | 沿西岸往石阶行走，核对临水撤离按键、转向与退水 | `Source/JinCi/Xiyin.h` `Tools/xidun_check.py` `Tools/guiting_study.sh` | 内部 |
| 北蒲 东北岸蒲草 北岸香蒲 | 复用五列曲面与旧叶鞘，核对第 3 和第 7 区的穗轴与石缝 | `Art/GardenLife.md#1.345 北蒲 · 鱼沼蒲草与北岸通行` `Tools/beipu.py` `Tools/beipu_import.py` | 内部 |
| 北蒲网格 东北蒲草导出 | 分区导出和 UE 近岸替换，保留北墩转角石 | `Tools/fenan.py` `Content/Chuiman/Beipu/SM_Beipu3.uasset` `Content/Chuiman/Beipu/SM_Beipu7.uasset` | 内部 |
| 北岸往返 西北石沿撤离 | 在北台下方连续往返，复查西北角按键、方向、退水与帧耗 | `Tools/beipu_check.py` `Tools/guiting_study.sh` `Source/JinCi/Xiyin.h` | 内部 |
| 北墩 东北转角石 东北池角 | 测量第 3 区压顶缺口并补齐东北池角的九层砌石 | `Art/Surfaces.md#1.344 北墩 · 东北池角与临水转向` `Tools/jiaodun.py` `Content/Chuiman/Beidun/SM_Beidun3.uasset` | 内部 |
| 东北临水转向 石沿斜走 | 复测临水停步、镜头转向、按键撤离和退水后的同一路线 | `Tools/beidun_check.py` `Source/JinCi/Xiyin.h` `Tools/guiting_study.sh` | 内部 |
| 东根 东北斜柏 斜柏根颈 | 按移位后的台柏底圈重建第 6 分区根床与花坛 | `Art/GardenLife.md#1.343 东根 · 东北斜柏与直岸撤离` `Tools/donggen.py` `Content/Donggen/SM_Donggen_6.uasset` | 内部 |
| 东北直岸撤离 逆序退水计时 | 回放两岸转角前后提示和退水路线，交换计时顺序 | `Tools/donggen_check.py` `Tools/guiting_study.sh` `Source/JinCi/Xiyin.h` | 内部 |
| 台柏根位 树位偏移 | 核对树干、影子和地被使用的台柏位移 | `Tools/grove_source.py` `Tools/baixi.py` `Tools/donggen.py` | 内部 |
| 角墩 东南转角石 池角砌石 | 对照东南接缝、水线和退水后的九层转角石 | `Art/Surfaces.md#1.342 角墩 · 东南转角石与四角撤离` `Tools/jiaodun.py` `Content/Chuiman/Jiaodun/SM_Jiaodun1.uasset` | 内部 |
| 四角撤离 倒退靠水 池角横移 | 回放高水位下的四条撤离路线，核对朝向和提示 | `Tools/jiaodun_check.py` `Tools/guiting_study.sh` `Source/JinCi/Xiyin.h` | 内部 |
| 角墩导入 角墩导出 北墩导入 | 从垂蔓源文件重建第 1 或第 3 区并在 UE 检查独立分区 | `Tools/fenan.py` `Tools/yanan_import.py` `Tools/yanan.py` | 内部 |
| 苔壤 东岸扇形地被 东岸柏枝 | 核对第 8 区苔土、五块石顶与折叠枝片替换 | `Art/GardenLife.md#1.341 苔壤 · 东岸苔土与池角转向` `Tools/tairang.py` `Content/Tairang/SM_Tairang_8.uasset` | 内部 |
| 池角转向 东岸近景帧耗 | 复查鱼沼东南角斜向撤离与树下专项计时 | `Tools/tairang_check.py` `Tools/guiting_study.sh` `Source/JinCi/Xiyin.h` | 内部 |
| 根座 东南柏根 东岸根床 | 从柏树底圈定位第 8 分区的五株柏树与共生根床 | `Art/GardenLife.md#1.340 根座 · 东南柏根与东岸撤离` `Tools/genzuo.py` `Content/Genzuo/SM_Genzuo_8.uasset` | 内部 |
| 东岸撤离 东岸深水方位 | 检查临水转身、按键撤离与两种高水位状态 | `Tools/genzuo_check.py` `Tools/guiting_study.sh` `Source/JinCi/Court.cpp` | 内部 |
| 平石 石顶条纹 压顶石投影 | 区分水平石顶与池壁渗水纹理，复核四次采样 | `Art/Surfaces.md#1.339 平石 · 石顶纹理与归风盘铜环` `Tools/shuihen_import.py` `Content/Shuihen/M_PingshiStone.uasset` | 内部 |
| 归风盘待机 铜环切换 | 复测北台退水期间的落脚范围、启用和离开 | `Tools/pingshi_check.py` `Tools/guiting_study.sh` `Source/JinCi/Fengsui.cpp` | 内部 |
| 岩岸 岸石缺口 压顶石亮斑 | 核对南岸东段压顶石顶面、分区和导入结果 | `Art/Surfaces.md#1.338 岩岸 · 压顶石缺口与提前到盘` `Tools/yanan.py` `Tools/yanan_import.py` | 内部 |
| 归风盘提前交互 早到盘旁 | 验证退水时按 E、转身离开和退尽后乘风 | `Tools/yanan_check.py` `Tools/guiting_study.sh` `Source/JinCi/Court.cpp` | 内部 |
| 汀垫 蒲根苔垫 根部硬边 | 对比石沿根垫近景与远景面数，核对蒲叶位置 | `Art/GardenLife.md#1.337 汀垫 · 蒲根苔垫与北台退水指引` `Source/JinCi/GardenLife.cpp` `Tools/shijue_check.py` | 内部 |
| 北台退水预告 绞盘可见性等待 | 检查收桥前的归风盘方位、横桥撤离与渲染线程等待 | `Tools/tingdian_check.py` `Source/JinCi/Luochao.h` `Tools/guiting_study.sh` | 内部 |
| 南澜 南岸回波 浅滩水色 | 检查鱼沼南侧的反光、石岸接缝与退水 | `Art/Surfaces.md#1.336 南澜 · 南岸水光与临水转向` `Tools/nanlan.py` `Tools/yingbo_import.py` | 内部 |
| 临水转向 岸边停步 | 在开桥前后验证鼠标转向、撤离按键与靠岸画面 | `Tools/guiting_study.sh` `Tools/nanlan_check.py` `Source/JinCi/Court.cpp` | 内部 |
| 墙荫 南墙蕨丛 南墙柏根 | 核对七株柏树下的蕨叶、根床和分区边界 | `Art/GardenLife.md#1.335 墙荫 · 南墙林下与斜行避水` `Tools/qiangyin.py` `Content/Qiangyin/SM_Qiangyin_5.uasset` | 内部 |
| 墙荫复测 斜行避水 斜向靠岸 | 复测高水位开桥前后横向速度较大时的按键提示和实际退回位置 | `Tools/qiangyin_check.py` `Tools/guiting_study.sh` `Source/JinCi/Court.cpp` | 内部 |
| 青根 南廊草叶 根缘碎石 | 复查窄叶中脊、根梢与湿土、石缝新芽 | `Art/GardenLife.md#1.334 青根 · 南廊草叶与绕柱折返` `Tools/qinggen.py` `Content/Qinggen/SM_Qinggen_5.uasset` | 内部 |
| 青根复测 绕柱折返 高水位渲染图 | 复测双侧横移入柱、折返与急转，分离庭院天光对等待长帧的影响 | `Tools/qinggen_check.py` `Tools/guiting_study.sh` `Source/JinCi/Court.cpp` | 内部 |
| 柏络 南廊柏根 南廊地被 | 复核三株柏树根床、灌丛、枝叶和地面衔接 | `Art/GardenLife.md#1.333 柏络 · 南廊柏根与横移视野` `Tools/fenting.py` `Content/Bailuo/SM_Bailuo_5.uasset` | 内部 |
| 柏络复测 绕柱横移 横移视野 | 对比东西柱后的水平移动、俯角回正、镜头距离与水位 | `Tools/bailuo_check.py` `Tools/guiting_study.sh` `Source/JinCi/Court.cpp` | 内部 |
| 石鼓 南廊柱础 石鼓柱脚 | 核对七根朱柱方座、灰岩收边和浅棱 | `Art/Detail.md#1.332 石鼓 · 南廊柱础与贴柱视野` `Source/JinCi/Fengsui.cpp` `Tools/build_court.py` | 内部 |
| 石鼓复测 贴柱镜头 廊下视野 | 检查肩后镜头俯角、离柱恢复、行走方向与退水计时 | `Tools/shigu_check.py` `Tools/guiting_study.sh` `Source/JinCi/Court.cpp` | 内部 |
| 根隙 南岸根土 蒲草根部 石缝卷叶 | 核对压顶石后沿、苔土、碎石、落叶标高和远近网格 | `Art/GardenLife.md#1.331 根隙 · 南岸根土与开桥折返` `Source/JinCi/GardenLife.cpp` `Tools/tingying_shore.py` | 内部 |
| 根隙复测 开桥折返 斜退提示 | 对照开桥后南岸横移与斜退按键、近远景预算和水位变化 | `Tools/genxi_check.py` `Tools/guiting_study.sh` `Source/JinCi/Court.cpp` | 内部 |
| 穗秆 南岸蒲穗 南岸香蒲 悬空穗头 | 核对穗颈接缝、贴茎叶片和风动 | `Art/GardenLife.md#1.330 穗秆 · 南岸蒲穗与临水折返` `Source/JinCi/GardenLife.cpp` | 内部 |
| 穗秆复测 南岸折返 深水方位 | 对照南岸倒退、横移按键提示与首帧回调 | `Tools/suigan_check.py` `Tools/guiting_study.sh` `Source/JinCi/Court.cpp` | 内部 |
| 承枋 南廊柱头 断廊梁架 | 检查三段长枋、六处托木、斜撑与跳口净空 | `Art/Detail.md#1.329 承枋 · 南廊承枋与阵卫方位` `Source/JinCi/Fengsui.cpp` `Tools/jinci_art.py` | 内部 |
| 承枋石台 归廊重柱 柱脚重影 | 检查六根旧柱、保留面一致性、材质、导入和碰撞 | `Tools/chengfang_stone.py` `Tools/chengfang_import.py` `Content/Chengfang/SM_ChengfangStone.uasset` | 内部 |
| 承枋复测 阵卫方位 侧向锁定 北台天空光对照 | 核对左右提示、回正、主动释放与直入庭院长帧 | `Source/JinCi/Court.cpp` `Tools/chengfang_check.py` `Tools/guiting_study.sh` | 内部 |
| 廊漪 东廊水光 鱼沼东岸回波 | 检查东廊下的细波、近水浅色与静水和脚步材质 | `Art/Surfaces.md#1.328 廊漪 · 东廊水光与锁定反馈` `Tools/langyi.py` `Tools/yingbo_import.py` | 内部 |
| 廊漪复测 背向阵卫 锁定落空 | 验证转身重试、错误提示清除和实机水面差异 | `Source/JinCi/Court.cpp` `Tools/langyi_check.py` `Prep/UE59/test_tingzhao.py` | 内部 |
| 履木 东廊踏板 木板钉头 | 核对东廊面层、纹理方向与原碰撞的关系 | `Art/Detail.md#1.327 履木 · 东廊踏板与锁定距离` `Source/JinCi/Fengsui.cpp` | 内部 |
| 履木复测 踏板锁定 首次锁定距离 | 复查进入范围、锁定、释放和背向按键 | `Source/JinCi/Court.cpp` `Tools/lvmu_check.py` | 内部 |
| 托梁 东廊木构 北台侧廊 廊下斜撑 | 复核固定廊道的梁枋、柱头、包铁和投影范围 | `Art/Detail.md#1.326 托梁 · 东廊木构与回台` `Source/JinCi/Fengsui.cpp` `Tools/jinci_art.py` | 内部 |
| 托梁复测 东廊临边 沿廊回台 | 检查镜头偏转、末段按键稳定性、北台交接与离桥收回 | `Source/JinCi/Mingliang.h` `Prep/UE59/test_mingliang.cpp` `Tools/tuoliang_check.py` | 内部 |
| 疏梢 北楼柏林折脊 柏树尖梢 | 复核七株柏树的枝梢轮廓、树干和锚点，检查材质与碰撞 | `Art/GardenLife.md#1.325 疏梢 · 北楼柏林与阵卫锁定` `Tools/baixi.py` `Content/Shushao/SM_Shushao_1_1.uasset` | 内部 |
| 疏梢复测 东西阵卫 锁定距离 | 从南台开桥抵达北楼，核对 F 锁定、距离、解缚和失误恢复 | `Tools/shushao_check.py` `Tools/zhusheng_study.sh` `Tools/guiting_study.sh` | 内部 |
| 南鉴 南台机关 嵌地莲纹铜盘 | 查南台旧圆盘匹配、铜质浮雕和青玉纹的显隐条件 | `Art/Detail.md#1.324 南鉴 · 南台机关与开桥北行` `Source/JinCi/Fengsui.cpp` `Source/JinCi/Court.cpp` | 内部 |
| 南鉴复测 开桥北行 南台开桥 | 复测 E 开桥、连续按键、北钟楼接续与低水位返台 | `Tools/nanjian_check.py` `Tools/guiting_study.sh` `Tools/guosun_study.sh` | 内部 |
| 苔隙 南岸石缝 压顶石苔垫 | 核对鱼沼南岸苔垫、石缝位置和批次数 | `Art/GardenLife.md#1.323 苔隙 · 南岸石缝与横桥南行` `Source/JinCi/GardenLife.cpp` `Tools/tingying_shore.py` | 内部 |
| 苔隙复测 横桥南行 南台返回 | 从北台绞盘连续步行至南台，检查收桥时机和回献殿提示 | `Source/JinCi/Court.cpp` `Tools/taixi_check.py` `Tools/guiting_study.sh` | 内部 |
| 渗青 鱼沼池壁 池壁湿痕 岸墙水线 | 核对退水痕迹、四次纹理采样与原材质回退 | `Art/Surfaces.md#1.322 渗青 · 池壁湿痕与转向回台` `Tools/shuihen_import.py` `Content/Shuihen/M_ShenqingStone.uasset` | 内部 |
| 渗青复测 斜向回台 木桥转向 | 检查鼠标转向、退水留桥、岸墙材料与同路线帧耗 | `Source/JinCi/Chengbo.h` `Tools/shenqing_check.py` `Tools/guiting_study.sh` | 内部 |
| 碎沫 退水浪花 离岸白沫 | 查看退水主浪与离岸支流的几何、可见时段和材质 | `Art/GardenLife.md#1.321 碎沫 · 退水浪花与横桥回中` `Source/JinCi/Fengsui.cpp` `Tools/suimo_check.py` | 内部 |
| 碎沫复测 横桥回中 高水位等待 | 核对退水时的木桥侧向预警，对比直接操作和等待后操作的帧耗 | `Source/JinCi/Chengbo.h` `Tools/guiting_study.sh` `Tools/suimo_check.py` | 内部 |
| 石蕨 石缝垂蕨 蕨茎风动 | 核对南岸垂蕨和水位、叶轴的连接与远近档 | `Art/GardenLife.md#1.320 石蕨 · 石缝垂蕨与桥沿回中` `Source/JinCi/GardenLife.cpp` `Tools/shijue_check.py` | 内部 |
| 石蕨复测 桥沿横移 飞梁贴栏 | 从两侧贴栏起步，按提示回到桥中、走向莲心、停步再返回 | `Source/JinCi/BridgeGuide.h` `Tools/guiting_study.sh` `Prep/UE59/test_pond.cpp` | 内部 |
| 南蒲 南岸垂叶 石沿蒲穗 | 检查南岸错落的蒲穗、垂叶与退水后的石沿 | `Art/GardenLife.md#1.319 南蒲 · 南岸草带与莲心指引` `Source/JinCi/GardenLife.cpp` `Tools/nanpu_check.py` | 内部 |
| 退水后帧耗 梁廊预加载对照 | 对比退水后同路线的启动参数、彩绘材质请求与整帧耗时 | `Art/GardenLife.md#1.319 南蒲 · 南岸草带与莲心指引` `Tools/nanpu_check.py` `Source/JinCi/RafterGallery.cpp` | 内部 |
| 南蒲复测 落地回正 莲心转向 | 核对乘风落地的鼠标校正、返回点与退水过程的帧耗 | `Source/JinCi/BridgeGuide.h` `Tools/guiting_study.sh` `Prep/UE59/test_pond.cpp` | 内部 |
| 砾影 远景河砾 石顶重合 | 查飞梁柱脚石色、远近档石顶位置与草叶折段 | `Art/GardenLife.md#1.318 砾影 · 退水柱脚与白阶转向` `Source/JinCi/GardenLife.cpp` `Tools/liying_check.py` | 内部 |
| 砾影复测 顺风落地 白阶转向 | 对照飞梁落地的连续画面，检查拓印后上白阶时的鼠标提示 | `Tools/guiting_study.sh` `Source/JinCi/Tinggen.h` `Prep/UE59/test_tinggen.cpp` | 内部 |
| 砾生 柱脚河砾 石缝低叶 | 查退水后柱脚卵石的轮廓、草叶分段与远近切换 | `Art/GardenLife.md#1.317 砾生 · 河砾折叶与桥下转向` `Source/JinCi/GardenLife.cpp` `Tools/lisheng_check.py` | 内部 |
| 砾生复测 柱间转向 鼠标过柱 | 复测偏斜视角下的左右转、过柱、拓片与回桥 | `Source/JinCi/Chihen.h` `Tools/tingguang_study.sh` `Prep/UE59/test_chihen.cpp` | 内部 |
| 庭光 庭院天光 预过滤天空光 | 核对庭院直入时的光照、离线采集与回退路径 | `Art/Daylight.md#1.316 庭光 · 庭院天空光与石墩通行` `Source/JinCi/GateSky.cpp` `Art/Lighting/CourtSky.jcsky` | 内部 |
| 庭光复测 桥下天光长帧 石墩横移 | 比较水位、渲染耗时、柱间净空、拓片和返桥 | `Art/Daylight.md#庭光复测` `Tools/tingguang_study.sh` `Tools/tingguang_check.py` | 内部 |
| 础苔 木柱倒角 柱脚苔垫 | 鱼沼退水后木梯支柱的顺纹、湿痕、苔垫与卷叶 | `Art/Detail.md#1.315 础苔 · 桥下木柱与斜退脱困` `Source/JinCi/Fengsui.cpp` | 内部 |
| 础苔复测 柱间斜退 斜撞柱脚 | 核对回中方向、键鼠脱困、白阶回桥和桥下帧耗 | `Art/Detail.md#础苔复测` `Source/JinCi/Jiechu.h` `Tools/chutai_check.py` | 内部 |
| 阶澜 飞梁水阶 水下阶沿 | 两端水阶的水下透光、退水亮边和侧墙阴影 | `Art/Surfaces.md#1.314 阶澜 · 飞梁水阶与浅水折返` `Tools/zhaojie_import.py` `Content/Jielan/M_HuitanSteps_Jielan.uasset` | 内部 |
| 阶澜复测 浅水上岸 斜向折返 | 验证东西水阶的上岸方向、深水警告与水位变化 | `Art/Surfaces.md#阶澜复测` `Source/JinCi/Zhaojie.h` `Tools/jielan_check.py` | 内部 |
| 蒲照 香蒲倒影 叶尖水纹 | 西岸南段运行时投影、叶尖遮光和退水反光 | `Art/Surfaces.md#1.313 蒲照 · 鱼沼西岸倒影与靠水提示` `Tools/tingzhao.py` `Tools/qibo.py` | 内部 |
| 蒲照复测 靠水退回 静水波纹回读 | 复查鱼沼材质、按键方向与高低水位同机位画面 | `Art/Surfaces.md#蒲照复测` `Tools/yingbo_import.py` `Tools/shuian_check.py` | 内部 |
| 水岸 香蒲根部 鱼沼垂草 | 复查西岸南段的苔垫、根际细叶和退水接缝 | `Art/GardenLife.md#1.312 水岸 · 鱼沼西岸香蒲根部与贴边折返` `Source/JinCi/GardenLife.cpp` `Tools/tingying_shore.py` | 内部 |
| 水岸复测 北岸贴边折返 西岸水界 | 验证近水停步、退回石道、乘风和退水画面 | `Art/GardenLife.md#水岸复测` `Source/JinCi/Xiyin.h` `Tools/shuian_check.py` | 内部 |
| 献环 门环铜饰 上窗菱格 | 献殿朱门的底盘、环箍、钉座和上窗格扇 | `Art/Prelude.md#1.311 献环 · 门环与上窗菱格` `Source/JinCi/Xianhuan.h` `Source/JinCi/TempleWalk.cpp` | 内部 |
| 献环复测 内柱背面 沿门横移 | 从窗前走到门扇，复测绕柱、横移、退入金环 | `Art/Prelude.md#献环复测` `Source/JinCi/Guihuan.h` `Tools/xianchu_check.py` | 内部 |
| 献础 窗下苔蕨 献殿柱座 | 四柱石座的轮廓、窗根苔蕨与墙面间距 | `Art/Prelude.md#1.310 献础 · 窗下苔蕨与柱座` `Source/JinCi/TempleWalk.cpp` `Source/JinCi/GardenLife.cpp` | 内部 |
| 献础复测 绕柱入殿 侧窗回程 | 测试南北窗返回金环、正反镜头提示与入殿 | `Art/Prelude.md#献础复测` `Tools/xianchu_study.sh` `Tools/xianchu_check.py` | 内部 |
| 环纹 铜嵌莲纹 金环范围 | 献殿门前石底、铜线和交互半径 | `Art/Prelude.md#1.309 环纹 · 献殿门前的金环` `Source/JinCi/TempleWalk.cpp` `Source/JinCi/RiverNotes.h` | 内部 |
| 环纹复测 入殿按键 金环误提示 | 侧向接近、倒退入圈与入殿落点 | `Art/Prelude.md#环纹复测` `Tools/tingjing_study.sh` `Tools/huanwen_check.py` | 内部 |
| 汀径 长池内岸 香蒲根部 近岸倒影 | 东侧两池种植点、浸水范围与反射材质 | `Art/Surfaces.md#1.308 汀径 · 长池内岸与两院岔路` `Source/JinCi/GardenLife.cpp` `Tools/tingjing_water.py` | 内部 |
| 两院岔路 倒字补拓 汀径复测 | 山门到南院试水、北院听瓦、过池直行与漏拓回程 | `Art/Surfaces.md#汀径复测` `Tools/tingjing_study.sh` `Tools/tingjing_check.py` | 内部 |
| 疏缘 苔粒接缝 台门苔缘 | 台门苔土与铺石交线、地被批次及面数 | `Art/GardenLife.md#1.307 疏缘 · 台门苔缘与南院浮叶准备` `Source/JinCi/GardenLife.cpp` `Prep/UE59/test_shuyuan.py` | 内部 |
| 石灯后停顿 南院浮叶预热 地被唤醒 | 复查山门预热、台门到长池的渲染长帧及同机位画面 | `Art/GardenLife.md#石灯后停顿复测` `Tools/taiyin_study.sh` `Tools/taiyin_check.py` | 内部 |
| 台荫 台门地被 灯间石道 | 检查台门外的苔土、石缘、蕨草和灌木轮廓 | `Art/GardenLife.md#1.306 台荫 · 台门到长池` `Source/JinCi/GardenLife.cpp` `Source/JinCi/GardenEdition.h` | 内部 |
| 台荫复测 北柱出门 台门柱础 | 核对第二张拓片后左右偏航的键位提示、通行和近景 | `Tools/taiyin_study.sh` `Tools/taiyin_check.py` `Source/JinCi/FirstSteps.cpp` | 内部 |
| 履石 三渠石道 石纹穿缝 中轴磨损 | 查看石板独立采样、磨亮区域及湿润接缝 | `Art/Surfaces.md#1.305 履石 · 山门到水镜台` `Tools/lushi_road.py` `Content/Lushi/M_LushiRoad.uasset` | 内部 |
| 履石复测 三渠全程 山门至水镜台 三渠首脚 | 比较连续过渠、湿脚印、台门锁定、第二张拓片和键鼠手记 | `Tools/lushi_study.sh` `Tools/lushi_check.py` `Art/Surfaces.md#履石复测` | 内部 |
| 北柱引导 纸偶面板冲突 台门倒字 | 检查首次过水镜台的卷轴提示、纸偶练习退出与恢复 | `Source/JinCi/FirstSteps.cpp` `Source/JinCi/Court.cpp` `Tools/lushi_check.py` | 内部 |
| 蒲泽 西池倒影 蒲草根部 西池水线 | 核对两座西池的根部阴影、近岸倒影、反射方向和荷叶变换 | `Art/Surfaces.md#1.304 蒲泽 · 西池水线与纸偶引导` `Tools/puze_water.py` `Content/Puze/M_PuzeWater.uasset` | 内部 |
| 湿脚印预热 首次落脚 上岸停顿 | 对照湿印的首次提交、干燥隐藏与行走峰值 | `Source/JinCi/Shiyin.cpp` `Tools/puze_check.py` `Art/Surfaces.md#蒲泽复测` | 内部 |
| 蒲泽复测 浅渠长帧 纸偶距离 | 对照延后起步、静止与界面开关，检查绕灯和试印引导 | `Tools/yingqu_study.sh` `Tools/puze_check.py` `Source/JinCi/FirstSteps.cpp` | 内部 |
| 蒲汀 西池蒲草 西池入口 水镜台长池 | 查看近岸扭叶、枯梢、穗头和石缝草丛分布 | `Art/GardenLife.md#1.303 蒲汀 · 水镜台前的西池与石灯` `Source/JinCi/GardenLife.cpp` | 内部 |
| 西池绕灯 两池之间回中 | 从第三渠上岸到纸偶前，按所处池端和镜头方向提示绕开灯座 | `Source/JinCi/Shequ.h` `Source/JinCi/FirstSteps.cpp` `Prep/UE59/test_shixia.cpp` | 内部 |
| 蒲汀复测 西池连续行走 纸偶锁定复测 | 对照九路按键、连续穿行、两岸近景、解除锁定后重试和整段帧耗 | `Tools/yingqu_study.sh` `Tools/puting_check.py` `Source/JinCi/Court.cpp` | 内部 |
| 洄光 第三渠浊水 近岸反光 | 在第三渠保留九道逆流墨痕，检查浑水深浅、回波与岸边透光 | `Art/Surfaces.md#1.302 洄光 · 第三渠水色与灯座绕行` `Tools/huiguang_water.py` `Content/Huiguang/M_HuiguangWater.uasset` | 内部 |
| 第三渠绕灯 漏拓印过渠 | 检查第二渠上岸后横移被石灯挡住时的绕行和回中 | `Source/JinCi/Shequ.h` `Source/JinCi/FirstSteps.cpp` `Prep/UE59/test_shequ.cpp` | 内部 |
| 洄光复测 第三渠复测 第三渠计时 可见性调度对照 | 从第二渠上岸到水镜台，对照九条键盘路线、两岸和涉水画面 | `Tools/huiguang_study.sh` `Tools/yingqu_check.py` `Source/JinCi/Court.cpp` | 内部 |
| 映渠 第二渠墨痕 半浊水色 | 五道逆流墨痕、树影与沉积物 | `Art/Surfaces.md#1.301 映渠 · 第二渠的树影和石灯` `Tools/quchi_water.py` `Content/Yingqu/M_YingquWater.uasset` | 内部 |
| 第二渠两岸草叶 石缝草丛 | 调整草丛间距、叶脊弯曲方向、枯叶与嫩叶层次 | `Source/JinCi/GardenLife.cpp` `Art/Surfaces.md#1.301 映渠 · 第二渠的树影和石灯` | 内部 |
| 绕过渠间灯座 两渠间回中 | 第一渠与第二渠间按视角绕开灯座后回到石道 | `Source/JinCi/Shequ.h` `Source/JinCi/FirstSteps.cpp` `Prep/UE59/test_shequ.cpp` | 内部 |
| 第二渠复测 映渠计时 九路过渠 | 比较第二渠实机、石灯绕行和不截图的帧耗 | `Tools/yingqu_study.sh` `Tools/yingqu_check.py` | 内部 |
| 渠水 第一渠墨痕 浅渠岸边反光 | 核对两道逆流墨痕、斜波、水下碎石与石岸交接 | `Art/Surfaces.md#1.300 渠水 · 第一渠水色与拓印后的去路` `Tools/quchi_water.py` `Content/Quchi/M_QuchiWater.uasset` | 内部 |
| 绕开渠尺 第一渠重试 略过拓印 | 检查拓印后绕行、略过时双向指引、退回原岸与读档 | `Source/JinCi/FirstSteps.cpp` `Source/JinCi/TempleWalk.cpp` `Source/JinCi/ArchiveRoute.cpp` | 内部 |
| 第一渠复测 水痕对照 渠水计时 | 同机位检查水面、两次进程的手动及自动档恢复和帧耗 | `Tools/quchi_study.sh` `Tools/quchi_check.py` | 内部 |
| 余湿 浅渠湿印 山门湿脚印 浅渠鞋印 | 核对三渠沾水、主路投影范围与干燥时间 | `Art/Surfaces.md#1.212 余湿 · 山门石道` `Source/JinCi/Shiyin.h` `Source/JinCi/Shiyin.cpp` | 内部 |
| 渠间指路 两渠之间 余湿复测 | 检查上岸提示结束后方位、折返、渠尺优先级与七段同机位对照 | `Source/JinCi/FirstSteps.cpp` `Tools/shequ_study.sh` `Tools/shequ_check.py` | 内部 |
| 履波 浅渠脚步 浅渠波源 靴底落水 | 核对浅渠的踝膝水线、触水位置、波幅和声音源 | `Art/Surfaces.md#1.211 履波 · 浅渠落脚` `Source/JinCi/PilgrimVisual.cpp` `Source/JinCi/TempleWalk.cpp` | 内部 |
| 浅渠折返 跃过浅渠 同岸返回 | 区分跳过、涉过和退回出发岸，检查跨渠状态与反馈 | `Source/JinCi/Shequ.h` `Source/JinCi/TempleWalk.cpp` `Prep/UE59/test_shequ.cpp` | 内部 |
| 履波复测 靴底水纹验收 | 复测七段同路线水纹、落脚声事件、上岸提示和 GPU 帧耗 | `Tools/shequ_study.sh` `Tools/shequ_check.py` `Source/JinCi/Court.cpp` | 内部 |
| 涉渠 山门三渠 浅渠水纹 靴边水线 | 查三渠踏水波、回波、腿部与水面交线及材质重建 | `Art/Surfaces.md#1.204 涉渠 · 山门三道浅渠` `Tools/shequ_import.py` `Source/JinCi/PilgrimVisual.cpp` | 内部 |
| 浅渠上岸 过渠提示 浅渠跳跃 反向涉水 | 核对触水深度、缓坡方向、缓行声量和跨渠进度 | `Source/JinCi/Shequ.h` `Source/JinCi/TempleWalk.cpp` `Source/JinCi/FirstSteps.cpp` | 内部 |
| 涉渠复测 三渠连过 | 复测停步、跨越、转身回程、实机水纹和 GPU 耗时 | `Tools/shequ_study.sh` `Tools/shequ_check.py` `Prep/UE59/test_shequ.cpp` | 内部 |
| 洄墨 渠尺墨迹 墨线 水痕上行 | 对照浅渠石灰岩湿痕、材质槽和补记后的石面 | `Art/Prelude.md#1.203 洄墨 · 山门渠尺回访` `Source/JinCi/TempleWalk.cpp` `Tools/huimo_import.py` | 内部 |
| 观尺 渠尺回访 渠尺方位 长按观尺 | 检查山门拓印、方向提示、长按镜头与补记条件 | `Source/JinCi/Huimo.h` `Source/JinCi/FirstSteps.cpp` `Source/JinCi/Court.cpp` | 内部 |
| 洄墨复测 观尺复拍 | 复测拾取手记、六页与净泉组合、墨痕变动与帧耗 | `Tools/huimo_study.sh` `Tools/huimo_check.py` `Prep/UE59/test_huimo.cpp` | 内部 |
| 落定 落叶落点 落叶位移 脚步留痕 | 核对石道银杏落地后的位置、转角与再次踩踏范围 | `Art/GardenLife.md#1.214 落定 · 石道叶迹` `Source/JinCi/Luodi.h` `Source/JinCi/Tingqiu.cpp` | 内部 |
| 叶迹材质 落叶位置表 | 核对叶柄坐标、刚体偏移、风动与运行时位置表采样 | `Tools/luodi_import.py` `Content/Tingwa/M_LuodiFan.uasset` `Source/JinCi/Tingqiu.cpp` | 内部 |
| 落定复测 叶迹折返 | 复拍轻步与普通步落点，核对往返提示、跳过和性能 | `Tools/xinglu_study.sh` `Tools/xinglu_check.py` `Prep/UE59/test_luodi.cpp` | 内部 |
| 杏路 石道落叶 渠间银杏 山门扇叶 | 查看第一渠到第二渠间的落叶疏密、卷边、材质和投影 | `Art/GardenLife.md#1.213 杏路 · 渠间落叶` `Source/JinCi/Tingqiu.cpp` `Tools/tingqiu_import.py` | 内部 |
| 扬叶提示 山门缓行 轻步穿叶 | 核对支撑脚、缓行时连续两步的提示和跳跃不扬叶 | `Source/JinCi/Xinglu.h` `Source/JinCi/Court.cpp` `Prep/UE59/test_xinglu.cpp` | 内部 |
| 杏路复测 石道风动对照 | 同机位复查无落叶、风动与脚步共同作用和仅风动三种情况 | `Tools/xinglu_study.sh` `Tools/xinglu_check.py` | 内部 |
| 听秋 银杏落叶 脚步扬叶 瓦间落叶 | 听瓦碑旁扇形落叶、叶脉、卷边和脚步风动 | `Art/GardenLife.md#1.202 听秋 · 北院听瓦碑` `Source/JinCi/Tingqiu.cpp` `Tools/tingqiu_import.py` | 内部 |
| 北院听瓦 缓行练习 轻步过瓦 瓦声反馈 | 核对脚下青瓦判定、连续缓行和练习提示 | `Source/JinCi/ListeningTiles.h` `Source/JinCi/TileEcho.h` `Source/JinCi/FirstSteps.cpp` | 内部 |
| 听秋复测 听瓦练习复测 | 同路线比较普通步与缓行，验证静音反馈和手记开关 | `Tools/tingqiu_study.sh` `Tools/tingqiu_check.py` `Prep/UE59/test_tingqiu.cpp` | 内部 |
| 湿印 石阶湿脚印 出水脚印 | 查找高水位返阶的脚底落点、踏面裁切与鞋底水迹材质 | `Art/Detail.md#1.208 湿印 · 鱼沼返阶` `Source/JinCi/Shiyin.cpp` `Tools/shiyin_import.py` | 内部 |
| 返阶提示 重新靠水 上岸提示 | 核对离开深水、上岸与折返警告的切换条件 | `Source/JinCi/Shiyin.h` `Source/JinCi/Court.cpp` `Prep/UE59/test_pond.cpp` | 内部 |
| 湿印复测 上岸复拍 | 同机位验证东阶、西阶、慢行和折返的脚印、提示及帧耗 | `Tools/shiyin_study.sh` `Tools/shiyin_check.py` | 内部 |
| 桥下长帧 启动峰值 木台复测 | 复查预热前后单帧峰值、渲染线程等待和帧记录完整性 | `Art/Detail.md#与木台和存档的交叉检查` `Tools/jiechu_check.py` `Prep/UE59/test_jiechu.py` | 内部 |
| 献殿阶蕨 石脚蕨丛 叶轴 | 核对墙脚蕨叶、植被批次和转角净空 | `Art/GardenLife.md#1.260 阶蕨 · 献殿阶蕨与北段视角纠偏` `Source/JinCi/GardenLife.cpp` `Tools/check_playtest.py` | 内部 |
| 北段视角纠偏 北段风眼转向 | 复查北侧绕出后的朝向修正和安全直行 | `Source/JinCi/Xiyin.h` `Source/JinCi/Court.cpp` `Prep/UE59/test_xiyin.cpp` | 内部 |
| 阶蕨复测 北段鼠标复测 | 对照石道与近景、偏转与两次乘风、步行和近景帧耗 | `Tools/yinpu_study.sh` `Tools/qitai_check.py` `Art/GardenLife.md#1.260 阶蕨 · 献殿阶蕨与北段视角纠偏` | 内部 |
| 砌台 献殿台基 压顶 勒脚 | 核对错缝石饰面、台阶开口与碰撞边界 | `Art/Detail.md#1.259 砌台 · 献殿台基与绕行` `Source/JinCi/Fengsui.cpp` `Tools/check_playtest.py` | 内部 |
| 台基绕行 献殿绕行 贴墙转角 | 复查镜头相对移动、避墙与风盘交互 | `Source/JinCi/Xiyin.h` `Source/JinCi/Court.cpp` `Prep/UE59/test_xiyin.cpp` | 内部 |
| 砌台复测 献殿台基复拍 | 对照两侧受阻、绕行、登廊、墙身和帧耗 | `Tools/yinpu_study.sh` `Tools/qitai_check.py` `Art/Detail.md#1.259 砌台 · 献殿台基与绕行` | 内部 |
| 蒲弦 西岸香蒲 西岸蒲草 蒲穗 | 核对第 4 号近岸网格、蒲叶曲面和蒲穗顶点着色 | `Art/GardenLife.md#1.258 蒲弦 · 西岸香蒲与视角纠偏` `Tools/puxian.py` `Tools/puxian_import.py` | 内部 |
| 南段视角纠偏 风眼转向角度 镜头偏斜 | 检查南段安全直行、镜头转向和方向边界 | `Source/JinCi/Xiyin.h` `Source/JinCi/Court.cpp` `Prep/UE59/test_xiyin.cpp` | 内部 |
| 蒲弦复测 西岸蒲叶复拍 | 复测鼠标左右转向、近岸网格、南北路线与水位变化 | `Tools/yinpu_study.sh` `Tools/puxian_check.py` `Art/GardenLife.md#1.258 蒲弦 · 西岸香蒲与视角纠偏` | 内部 |
| 砌波 西岸回波 西岸水色 近岸浅水 | 检查西岸静水与脚步水材质、回波范围和退水淡出 | `Art/Surfaces.md#1.257 砌波 · 西岸回波与南段引路` `Tools/qibo.py` `Tools/yingbo_import.py` | 内部 |
| 西岸南段 南侧回盘 深水与风眼 | 验证临水方位、按键回到石道、波心沿岸定位和风眼范围 | `Source/JinCi/Xiyin.h` `Source/JinCi/Court.cpp` `Prep/UE59/test_xiyin.cpp` | 内部 |
| 砌波复测 西岸退水对照 | 同路线检查南北横移、两次乘风、高低水位和帧耗 | `Tools/yinpu_study.sh` `Tools/qibo_check.py` `Art/Surfaces.md#1.257 砌波 · 西岸回波与南段引路` | 内部 |
| 风襟 风眼卷边 青玉盘沿 飘带立体感 | 核对两座风盘的折面、线芯、材质和动效 | `Art/Detail.md#1.256 风襟 · 风眼卷边与提前乘风` `Source/JinCi/Fengsui.cpp` `Tools/fengsui_import.py` | 内部 |
| 提前乘风 风眼按住E 风盘就绪 | 复核按键保留、原交互优先级和释放取消 | `Source/JinCi/Fengjin.h` `Source/JinCi/Court.cpp` `Prep/UE59/test_fengjin.cpp` | 内部 |
| 风襟复测 风盘近景 飘带复拍 | 比较西北两处盘沿、正常跑动和提前乘风的键鼠结果与帧耗 | `Tools/guilian_study.sh` `Tools/fengjin_check.py` `Art/Detail.md#1.256 风襟 · 风眼卷边与提前乘风` | 内部 |
| 北荫 北岸地被 北岸压顶 砌岸垂叶 | 复核北阶压顶的根位、垂茎叶片和石阶净空 | `Art/Detail.md#1.255 北荫 · 北岸压顶与风盘折返` `Source/JinCi/GardenLife.cpp` `Tools/check_playtest.py` | 内部 |
| 风盘折返 北风眼走过头 三岔反向提示 | 核对跑离莲心时的按键、错过风盘后的回程和乘风交互优先级 | `Source/JinCi/Linglan.h` `Source/JinCi/Court.cpp` `Prep/UE59/test_linglan.cpp` | 内部 |
| 北荫复测 北阶植被复拍 北风眼折返验收 | 对照北臂跑动、折返、乘风到木台和入廊的实机画面与帧耗 | `Tools/guilian_study.sh` `Tools/beiyin_check.py` `Art/Detail.md#1.255 北荫 · 北岸压顶与风盘折返` | 内部 |
| 留痕 莲纹湿铜 莲座铜绿 | 查看退水后莲座凹处的湿色、磨亮的铜缘和安全点亮纹 | `Art/Surfaces.md#1.254 留痕 · 莲纹湿铜与返回区` `Tools/guilian_import.py` `Content/Jilu/M_LiuhenBronze.uasset` | 内部 |
| 莲心返回区 停步设置 盘沿距离 | 按视角选键，估算沿键盘方向进入莲心的距离，复核存档条件 | `Source/JinCi/BridgeGuide.h` `Source/JinCi/Court.cpp` `Prep/UE59/test_pond.cpp` | 内部 |
| 留痕复测 退水卡顿 退水编译 | 验证同路线退水、显露时的编译等待、返回提示和驻足亮纹 | `Tools/yinpu_study.sh` `Tools/liuhen_check.py` `Art/Surfaces.md#1.254 留痕 · 莲纹湿铜与返回区` | 内部 |
| 积露 飞梁石缝 桥面湿斑 | 核对退水后桥面水膜、石缝定位和庭院反光 | `Art/Surfaces.md#1.253 积露 · 飞梁石缝与西桥口` `Tools/yurun_import.py` `Content/Jilu/M_JiluStone.uasset` | 内部 |
| 西桥口对正 西阶过桥 退水后横移 | 从较宽的西阶回到桥面中间，核对镜头方向与白阶衔接 | `Source/JinCi/Zhuji.h` `Source/JinCi/Court.cpp` `Prep/UE59/test_zhuji.cpp` | 内部 |
| 积露复测 常速退水 飞梁湿痕复拍 | 复测桥面水位参数、过桥提示、低角度反光和帧耗 | `Tools/yinpu_study.sh` `Tools/jilu_check.py` `Art/Surfaces.md#1.253 积露 · 飞梁石缝与西桥口` | 内部 |
| 望水 南廊梁端 铜包卷草 南廊木台 | 核对南廊挑梁、六组铜包与木板错缝，检查乘风视角 | `Art/Detail.md#1.252 望水 · 西阶引路与南廊木台` `Source/JinCi/Fengsui.cpp` `Tools/jinci_art.py` | 内部 |
| 循青带下阶 西阶引路 下阶方向 | 核对镜头方向、阶脚横移与风眼落点 | `Source/JinCi/Yinpu.h` `Source/JinCi/Court.cpp` `Prep/UE59/test_yinpu.cpp` | 内部 |
| 望水复测 南廊梁底 倒退下阶 | 对照正反向下阶、乘风落点、梁端近景和退水帧耗 | `Tools/yinpu_study.sh` `Tools/wangshui_check.py` `Art/Detail.md#1.252 望水 · 西阶引路与南廊木台` | 内部 |
| 让柱 东阶镜头 门环遮挡 前廊相机 | 复查门扇前横移、柱廊侧视和过门后的视距 | `Art/Detail.md#1.251 让柱 · 东阶上岸与檐下视线` `Source/JinCi/Rangzhu.h` `Source/JinCi/Court.cpp` | 内部 |
| 渊将遮挡 近战视线 轮盘挡人 | 核对门前渊将的独立遮罩材质、角色位置和原始资源 | `Tools/rangzhu_import.py` `Source/JinCi/GateProcession.cpp` `Prep/UE59/test_rangzhu.py` | 内部 |
| 让柱复测 东阶上岸复拍 沿廊侧身 | 实测门前碰撞、原路折返、退水通行与两组镜头耗时 | `Tools/yinpu_study.sh` `Tools/rangzhu_check.py` `Prep/UE59/test_rangzhu.cpp` | 内部 |
| 融阶 水阶暗带 水下过渡 浅深交界 | 对照鱼沼主池和东西浅阶的透光跨度与退水变化 | `Art/Surfaces.md#1.250 融阶 · 两岸水阶与深水方位` `Tools/zhaojie_import.py` `Content/Jierong/M_HuitanSteps_Jierong.uasset` | 内部 |
| 融阶复测 倒退入水 横移下阶 浅阶方位 | 复查两岸浅水停步、相机方位、回岸和中轴暗带 | `Source/JinCi/Zhaojie.h` `Tools/jierong_check.py` `Tools/yinpu_study.sh` | 内部 |
| 承阶 献殿台阶 献殿石阶 台帮 踏步磨边 | 查找献殿前阶台帮、垂带石和两侧苔蕨的程序网格 | `Art/Detail.md#1.249 承阶 · 献殿前阶与转角通行` `Source/JinCi/Fengsui.cpp` `Source/JinCi/GardenLife.cpp` | 内部 |
| 承阶复测 绕过阶脚 西岸转角 | 比较旧版直行和横移后绕过北端的路线，检查按 E 乘风和落地 | `Source/JinCi/Xiyin.h` `Tools/chengjie_check.py` `Tools/yinpu_study.sh` | 内部 |
| 汀照 西岸草叶倒影 鱼沼岸线烘焙 | 导出运行时临水植物，按砌岸深度投影并核对成对的鱼沼材质 | `Art/Surfaces.md#1.248 汀照 · 鱼沼西岸倒影与临水波纹` `Tools/tingzhao.py` `Tools/yingbo_import.py` | 内部 |
| 汀照复测 临水波纹 西岸波心 | 检查按 A 靠岸时的波心、原路离岸、两次登廊与退水后的反射 | `Source/JinCi/PondWake.h` `Tools/yinpu_study.sh` `Tools/xiyin_check.py` | 内部 |
| 湾汀 西岸石缝 鱼沼压顶石 | 核对西岸砌石缝、湿痕与垂水草叶的定位和样式 | `Art/GardenLife.md#1.247 湾汀 · 西岸石缝与深水方位` `Tools/tingying_shore.py` `Source/JinCi/GardenLife.cpp` | 内部 |
| 湾汀复测 西岸退水 深水方位 | 用 --wanting 复测西岸高低水位、相机方位及离岸乘风 | `Tools/xiyin_check.py` `Tools/yinpu_study.sh` `Source/JinCi/Xiyin.h` | 内部 |
| 西荫 献殿林缘 西岸灌木 | 查找柏下土坡、石缘、弯枝与折脊叶，核对石道净空 | `Art/GardenLife.md#1.246 西荫 · 献殿北侧林缘与风眼返程` `Source/JinCi/GardenLife.cpp` `Prep/UE59/test_xiyin.py` | 内部 |
| 西荫复测 西岸折返 返程深水提示 | 从北端返回西阶，复查横移、反向镜头、风眼乘风和借风回桥远景 | `Tools/xiyin_check.py` `Tools/yinpu_study.sh` `Source/JinCi/Xiyin.h` | 内部 |
| 吊阶 北岸绞盘 木梯收放 | 连接退水、铜轴转角与木梯碰撞，保留水中的固定木梯 | `Art/Detail.md#1.245 吊阶 · 北岸绞盘与转角回桥` `Source/JinCi/Fengsui.cpp` `Source/JinCi/Diaojie.h` | 内部 |
| 吊阶复测 借风回桥 转角起跳 | 回放高水位返程、绞盘退水和柱间路线，对比镜头和帧耗 | `Tools/diaojie_check.py` `Tools/guilian_study.sh` `Tools/guiting_study.sh` | 内部 |
| 吊阶碰撞 木梯通行时机 | 检查转轴运动、上下界及空中重复交互 | `Source/JinCi/Court.cpp` `Prep/UE59/test_diaojie.cpp` `Prep/UE59/test_diaojie.py` | 内部 |
| 阶漪 柱脚浅水 铜箍倒影 | 木梯下六个石座的积水、湿边与反射，核对材质和导入 | `Art/Surfaces.md#1.244 阶漪 · 木梯柱脚浅水与侧洞停步` `Tools/jieyi.py` `Content/Gongying/M_JieyiBed.uasset` | 内部 |
| 阶漪导入 六柱水膜 | 生成独立池底材质，检查贴图数、桥墩和脚印参数 | `Tools/nizong_import.py` `Tools/zemai_import.py` `Prep/UE59/test_jieyi.py` | 内部 |
| 阶漪复测 侧洞停步 白阶岔路 | 复查柱脚变化范围、白阶朝向、侧洞交互和退水路线 | `Tools/jieyi_check.py` `Source/JinCi/Jieyi.h` `Prep/UE59/test_jieyi.cpp` | 内部 |
| 阶础 阶下双柱 侧身绕柱 | 退水后木梯六根支柱的湿石座、铜箍、碎石与草叶，核对过柱净空和横移按键 | `Art/Detail.md#1.243 阶础 · 退水后的柱间通道` `Source/JinCi/Fengsui.cpp` `Source/JinCi/Jiechu.h` | 内部 |
| 阶础复测 池底绕柱 双柱通道 | 重放柱间、直撞脱离、外侧绕行、白阶和上层木梯，测量桥下帧耗 | `Tools/guilian_study.sh` `Tools/jiechu_check.py` `Prep/UE59/test_jiechu.cpp` | 内部 |
| 折阶 木台步行回桥 木梯 | 定位西端木梯三跑、转角扶栏、踏板与白阶搭接 | `Art/Detail.md#1.242 折阶 · 从木台走回飞梁` `Source/JinCi/Fengsui.cpp` `Source/JinCi/Zhejie.h` | 内部 |
| 折阶复测 木台落差 回桥测试 | 检查转角按键、角色持续着地、同输入回放与木台帧耗 | `Tools/guilian_study.sh` `Tools/zhejie_check.py` `Prep/UE59/test_zhejie.cpp` | 内部 |
| 龙础 设柱台 青铜龙纹 | 识别三块原底盘，装配盘龙浮雕、三锁和可转动的柱心 | `Art/Detail.md#1.241 龙础 · 设柱台与侧闸水轮` `Source/JinCi/Fengsui.cpp` `Source/JinCi/Court.cpp` | 内部 |
| 侧闸回程 龙础复测 布柱顺序 | 复测梁廊撤回、布柱、开闸、反向操作、重复交互和存档字段 | `Source/JinCi/Longchu.h` `Tools/guilian_study.sh` `Tools/longchu_check.py` | 内部 |
| 岭翠 东岭前排 柏冠高亮 | 定位木台正前方亮叶簇，调整扭转、叶幅及背光色 | `Art/GardenLife.md#1.240 岭翠 · 东岭柏冠与风铃折返` `Tools/cengbai.py` `Tools/yunbai.py` | 内部 |
| 周柏梢 周柏叶冠 立体侧梢 | 复用周柏木枝，导出独立叶冠并检查原始枝位和附着点 | `Tools/qinian_fronds.py` `Tools/lingcui.py` `Tools/taibai_import.py` | 内部 |
| 岭翠网格 东岭北块导入 | 使用 --lingcui 生成并核对枝根，独立导入并复验材质、碰撞 | `Tools/baixi.py` `Tools/langbai_fbx.py` `Tools/taibai_import.py` | 内部 |
| 岭翠复测 风铃折返 跑过铃架 | 对照主视角和转身画面，复测越过目标后的缓行、补拓和重入 | `Source/JinCi/Lingcui.h` `Tools/guilian_study.sh` `Tools/taibai_check.py` | 内部 |
| 台柏 木台柏林 东侧柏梢 | 按木台步行距离分配枝梢细节，保留原树干和投影 | `Art/GardenLife.md#1.239 台柏 · 木台枝梢与风铃补拓` `Tools/baixi.py` `Tools/langbai_fbx.py` | 内部 |
| 台柏导入 木台枝叶 | 导入十株柏树，复核材质槽与碰撞，随地图打包 | `Tools/taibai_import.py` `Content/Taibai/SM_Taibai.uasset` `Config/DefaultGame.ini` | 内部 |
| 风铃补拓 木台回程 台柏复测 | 从梁廊退回、补拓、回看、再次进廊，检查双向路径与画面 | `Source/JinCi/Court.cpp` `Tools/guilian_study.sh` `Tools/taibai_check.py` | 内部 |
| 梁荫 高阁阴影 梁廊帧耗 | 检查室内投影距离、画质切换和返回庭院时恢复的日照 | `Art/Daylight.md#1.238 梁荫 · 高阁投影与风痕预警` `Source/JinCi/Daylight.cpp` `Source/JinCi/Liangyin.h` | 内部 |
| 风痕材质 羽纹边界 羽人地面预警 | 核对羽纹投影宽度、朝向、锁定时刻及原材质回退 | `Tools/liangyin_import.py` `Source/JinCi/RafterGallery.cpp` `Source/JinCi/Canopy.h` | 内部 |
| 风痕闪避 梁荫复测 受击预警 | 验证风痕内外提示、闪避、原地解索与画质恢复 | `Tools/guilian_study.sh` `Tools/liangyin_check.py` `Prep/UE59/test_liangyin.cpp` | 内部 |
| 翎隙材质 羽翼遮挡 羽人挡住角色 | 查梁廊前景翅膀让出视线的材质副本、视点和分配位置 | `Art/Rafters.md#1.237 翎隙 · 穿过羽翼的视线` `Tools/lingxi_import.py` `Source/JinCi/RafterGallery.cpp` | 内部 |
| 翎隙复测 羽人近身 南索回撤 | 对照背向撤退时的视野、受击时刻、解索和复位 | `Tools/guilian_study.sh` `Tools/lingxi_check.py` `Source/JinCi/Court.cpp` | 内部 |
| 垂绶织锦 梁廊金线 解索垂带 | 定位三索的双面刺绣、卷边法线、风动和展开机位 | `Art/Rafters.md#1.236 垂绶 · 梁廊的三枚铃穗` `Tools/chuishou_import.py` `Source/JinCi/Fengsui.cpp` | 内部 |
| 解索指路 梁廊转角 南索转向 | 检查东廊分向、转角投影、浊雨范围和解扣状态 | `Source/JinCi/Chuishou.h` `Source/JinCi/Court.cpp` `Prep/UE59/test_chuishou.cpp` | 内部 |
| 垂绶复测 南索中断 撤回梁廊 | 实测受击中断、恢复、展开、重复操作与重进复位 | `Tools/guilian_study.sh` `Tools/chuishou_check.py` `Source/JinCi/RafterGallery.cpp` | 内部 |
| 余铃水钵 铃影 承水钵 | 核对上层铜铃、刻纹钵沿、延迟倒影及涟漪材质 | `Art/Detail.md#1.235 余铃 · 风铃拓印与水中倒影` `Source/JinCi/Fengsui.cpp` `Tools/yuling_import.py` | 内部 |
| 风铃回声 铃舌延迟 拓印重按 | 检查触发间隔、收录次数、摆动时差及重复交互 | `Source/JinCi/Yuling.h` `Source/JinCi/FirstSteps.cpp` `Prep/UE59/test_yuling.cpp` | 内部 |
| 余铃复测 风铃拓印实测 | 复测乘风、拓印、钵边碰撞、回声、离场和木台帧耗 | `Tools/guilian_study.sh` `Tools/yuling_check.py` `Source/JinCi/Court.cpp` | 内部 |
| 翎栏建模 高梁木栏 双菱格 | 确认上层木台尺寸、栏柱、铜帽和实机装配 | `Art/Detail.md#1.234 翎栏 · 北风眼到上层木台` `Tools/jinci_art.py` `Source/JinCi/Fengsui.cpp` | 内部 |
| 高台柏树 穿模净空 树影避让 | 定位东侧柏树，复核树身、投影和风动权重，导入并读回两件资产 | `Tools/baixi.py` `Tools/linglan_fbx.py` `Tools/linglan_import.py` | 内部 |
| 北臂登梁 北风眼方向 木台入口 | 核对出发与返程的按键、上层木台边界和风铃交互优先级 | `Source/JinCi/Linglan.h` `Source/JinCi/Court.cpp` `Prep/UE59/test_linglan.cpp` | 内部 |
| 翎栏复测 乘风登台 | 复测北风眼起飞、落地、拓印提示、进入梁廊和机位帧耗 | `Tools/guilian_study.sh` `Tools/linglan_check.py` `Tools/check_playtest.py` | 内部 |
| 楔阶建模 水宫阶边石 石隙短蕨 | 查找石阶尺寸、铜楔双水纹、石缝苔垫和短蕨制作 | `Art/Detail.md#1.233 楔阶 · 水宫石阶与折返` `Tools/build_court.py` `Source/JinCi/Fengsui.cpp` | 内部 |
| 水宫下阶 返桥上阶 前殿往返 | 核对离开桥心后的键鼠提示、阶边余量和前殿目标交接 | `Source/JinCi/Xiejie.h` `Source/JinCi/Court.cpp` `Prep/UE59/test_xiejie.cpp` | 内部 |
| 楔阶复测 水宫门口帧耗 | 核对既有石灯、阶边装配、来回路径和入口机位帧耗 | `Source/JinCi/WaterPalace.cpp` `Tools/guilian_study.sh` `Tools/xiejie_check.py` | 内部 |
| 栏莲建模 飞梁铜饰 覆莲柱帽 | 对照原朱栏的开间和标高，复查柱帽、钉花和退水显隐 | `Art/Detail.md#1.232 栏莲 · 飞梁铜饰与桥心按键` `Tools/yuzhao.py` `Source/JinCi/Fengsui.cpp` | 内部 |
| 桥心按键 三路方向 莲心选路 | 按镜头计算出口按键，检查栏角余量、回中和转向条件 | `Source/JinCi/Lanlian.h` `Source/JinCi/Court.cpp` `Prep/UE59/test_lanlian.cpp` | 内部 |
| 栏莲复测 三路离桥 | 复查同机位铜饰、三向离桥、归莲存档和桥心帧耗 | `Tools/guilian_study.sh` `Tools/lanlian_check.py` `Tools/guilian_check.py` | 内部 |
| 池痕浅水 柱脚倒影 退水石座 | 复查柱脚残水分布、局部反射与六次材质采样 | `Art/Surfaces.md#1.231 池痕 · 鱼沼柱脚浅水与过柱方向` `Tools/chihen.py` `Tools/zemai_import.py` | 内部 |
| 穿过柱间 桥下出口 柱间方向 | 核对显示石座和实际碰撞之间的通行区、方向提示和过柱路径 | `Source/JinCi/Chihen.h` `Source/JinCi/Court.cpp` `Prep/UE59/test_chihen.cpp` | 内部 |
| 池痕复测 浅水导入 柱脚帧耗 | 读回材质并复测两种穿柱方向、足迹、取拓和返桥 | `Tools/nizong_import.py` `Tools/nizong_study.sh` `Tools/chihen_check.py` | 内部 |
| 柱矶建模 桥柱浅滩 柱脚沉积 | 检查八角柱身的底座半径、砾石分布、湿草和远近层级 | `Art/GardenLife.md#1.230 柱矶 · 退水柱脚与阶顶转向` `Tools/yuzhao_piers.py` `Source/JinCi/GardenLife.cpp` | 内部 |
| 阶顶转向 走到桥中线 返桥入殿 | 检查键鼠登阶后回中、向正殿转向和反向下阶 | `Source/JinCi/Zhuji.h` `Source/JinCi/Court.cpp` `Prep/UE59/test_zhuji.cpp` | 内部 |
| 柱矶复测 池底缓行 柱础近景 | 复拍贴近水沟的步行、桥墩砾岸、取拓后上桥和支路往返 | `Tools/nizong_study.sh` `Tools/zhuji_check.py` `Tools/tinggen_check.py` | 内部 |
| 钟柏建模 北楼柏林 迎桥枝梢 | 从原木骨生成七株柏树，核对 UE 材质和碰撞 | `Art/GardenLife.md#1.229 钟柏 · 北楼枝梢与施印距离` `Tools/baixi.py` `Tools/langbai_import.py` | 内部 |
| 施印距离 北楼超距 气力保留 | 复核锁定阵卫后的距离提示、施印起手与气力 | `Source/JinCi/Zhongbai.h` `Source/JinCi/Court.cpp` `Prep/UE59/test_zhongbai.cpp` | 内部 |
| 钟柏复测 柏梢锚点 北楼施印复测 | 核对树干与锚点，回放高桥路线和超距施印 | `Tools/langbai_fbx.py` `Tools/zhusheng_study.sh` `Tools/zhongbai_check.py` | 内部 |
| 梁彩建模 两亭彩枋 雀替 钟楼包头 | 核对高桥两端梁枋投影、出头尺寸、卷草和雀替净空 | `Art/Detail.md#1.228 梁彩 · 两亭彩枋与钟楼解缚` `Source/JinCi/Fengsui.cpp` `Tools/jinci_art.py` | 内部 |
| 背后解缚 绕后按键 北楼缓行 | 检查两座阵卫的接近方向、封结交互和钟波预警优先级 | `Source/JinCi/Liangcai.h` `Source/JinCi/Court.cpp` `Prep/UE59/test_liangcai.cpp` | 内部 |
| 梁彩复测 彩枋复拍 钟楼潜行 | 复拍高桥与北楼，检查从两侧先解缚、交战、回台和帧耗 | `Tools/zhusheng_study.sh` `Tools/liangcai_check.py` `Tools/zhusheng_check.py` | 内部 |
| 澄波倒影 鱼沼反射 鱼沼倒影 倒影模糊 | 核对首次入场的庭院全景、法线、岸线与莲叶纹理加载 | `Art/Detail.md#1.227 澄波 · 鱼沼倒影与留桥返程` `Source/JinCi/Court.cpp` `Tools/yingbo.py` | 内部 |
| 留桥返程 退水后撤桥 临边回中 | 检查退水后留桥期间的方向与桥侧预警，验证两端和斜向镜头 | `Source/JinCi/Chengbo.h` `Source/JinCi/Court.cpp` `Prep/UE59/test_chengbo.cpp` | 内部 |
| 澄波复测 倒影首帧 首次加载 | 用 --chengbo 复测鱼沼倒影、留桥撤离、归风盘与帧耗 | `Tools/guiting_study.sh` `Tools/chengbo_check.py` `Tools/luochao_check.py` | 内部 |
| 林影建模 池岸远景 远景水草 | 对照南岸和退水区的叶脊、根尖、视场角和远近切换距离 | `Art/GardenLife.md#1.226 林影 · 池岸远景与日光预览` `Source/JinCi/GardenLife.cpp` `Source/JinCi/Linying.h` | 内部 |
| 日光预览 暂歇阴影 阴影切换 | 核对户外键鼠暂停、实时投影切换与返回操作 | `Source/JinCi/Intermission.cpp` `Source/JinCi/Court.cpp` `Prep/UE59/test_linying.cpp` | 内部 |
| 林影复测 水草分级 阴影复拍 | 用 --linying 复拍退水、回桥和暂歇，检查路线、投影与帧耗 | `Tools/guiting_study.sh` `Tools/linying_check.py` `Tools/luochao_check.py` | 内部 |
| 落潮建模 绞盘铜轮 南岸草带 退水碎波 | 核对贴地铜轮、横桥接缝、南岸叶丛和退水时的两层波峰 | `Art/Detail.md#1.225 落潮 · 北楼绞盘与鱼沼退水` `Source/JinCi/Fengsui.cpp` `Source/JinCi/GardenLife.cpp` | 内部 |
| 退水进度 回台方向 撤桥预警 | 检查实际水位、向最近平台退回的按键和收桥时机 | `Source/JinCi/Luochao.h` `Source/JinCi/Court.cpp` `Prep/UE59/test_luochao.cpp` | 内部 |
| 落潮复测 绞盘复拍 退水复拍 | 用 --luochao 复拍北台、南岸和离桥收回，校验方向提示与帧耗 | `Tools/guiting_study.sh` `Tools/luochao_check.py` `Tools/guiting_check.py` | 内部 |
| 汀根建模 退水浅滩 池底草穗 | 核对泥岸碎石、折叶、露出水面的时机与草丛净空 | `Art/GardenLife.md#1.224 汀根 · 退水浅滩与桥墩拓片` `Source/JinCi/GardenLife.cpp` `Source/JinCi/Court.cpp` | 内部 |
| 池底寻拓 白阶方向 拓印返桥 | 验证四处白阶的进入方向、拓印范围和镜头偏角 | `Source/JinCi/Tinggen.h` `Prep/UE59/test_tinggen.cpp` `Design/02-关卡与谜题.md#3　机关、水位与三处高差` | 内部 |
| 汀根复测 浅滩复拍 | 用 --tinggen 复拍池底缓行、草穗近景、收录拓片和登阶 | `Tools/nizong_study.sh` `Tools/tinggen_check.py` `Tools/nizong_check.py` | 内部 |
| 归汀建模 归风盘 青绶铜羽 | 核对北台盘面、飘带运动和飞梁石板嵌纹 | `Art/Detail.md#1.223 归汀 · 北楼退水与飞梁归路` `Source/JinCi/Fengsui.cpp` `Tools/fengsui_import.py` | 内部 |
| 乘风回桥 北楼回桥 退水落点 | 核对高桥留桥、北台乘风、下层落点和莲心安全点 | `Design/02-关卡与谜题.md#3　机关、水位与三处高差` `Source/JinCi/Court.cpp` `Source/JinCi/BridgeGuide.h` | 内部 |
| 归汀复测 归风盘复拍 | 核对绞盘至桥心、方向边界、空中中断和重复按键 | `Tools/guiting_study.sh` `Tools/guiting_check.py` | 内部 |
| 听阵建模 北台柱脚 高台柱础 | 核对北钟楼朱柱穿过高台的位置、石座和靠柱落叶 | `Art/Detail.md#1.222 听阵 · 北台柱脚与双波预警` `Source/JinCi/Fengsui.cpp` `Tools/jinci_art.py` | 内部 |
| 双波预警 钟波重叠 先响 后响 | 检查可命中的波次、锁定目标和收圈切换 | `Source/JinCi/Resonance.h` `Source/JinCi/Court.cpp` `Design/02-关卡与谜题.md#3　机关、水位与三处高差` | 内部 |
| 听阵复测 柱脚复拍 | 复用铸声路线，运行脚本加 Tingzhen，检查脚本加 --tingzhen | `Tools/zhusheng_study.sh` `Tools/zhusheng_check.py` | 内部 |
| 铸声建模 北楼铜钟 波状钟口 | 从横桥检查北钟楼钟体、莲瓣、乳钉与原碰撞体 | `Art/Detail.md#1.221 铸声 · 北楼铜钟与解缚水轮` `Source/JinCi/Fengsui.cpp` `Tools/build_court.py` | 内部 |
| 解缚水轮 绞盘锁定 阵卫方向 | 复查两侧解缚、回响、剩余方位、重返南台及退水条件 | `Design/02-关卡与谜题.md#3　机关、水位与三处高差` `Source/JinCi/Court.cpp` `Source/JinCi/Resonance.h` | 内部 |
| 铸声复测 钟楼复拍 | 正面交锋、缓行解缚、钟身近景及两侧状态对照 | `Tools/zhusheng_study.sh` `Tools/zhusheng_check.py` | 内部 |
| 鸣梁建模 高水横桥 铜铃 | 复查上层木板、包铜沿梁与铃坠，核对原底板和边缘碰撞 | `Art/Detail.md#1.220 鸣梁 · 高水横桥与北钟楼` `Source/JinCi/Fengsui.cpp` `Tools/build_court.py` | 内部 |
| 横桥预警 过桥方向 退水留桥 | 核对回中方向、失足、阵卫目标切换和离桥收回 | `Source/JinCi/Mingliang.h` `Source/JinCi/Court.cpp` `Design/02-关卡与谜题.md#3　机关、水位与三处高差` | 内部 |
| 鸣梁复测 横桥复拍 | 复测键鼠开桥、落水恢复、侧面悬铃与北台绞盘 | `Tools/mingliang_study.sh` `Tools/mingliang_check.py` `Prep/UE59/test_mingliang.cpp` | 内部 |
| 廊柏建模 南廊柏林 分层枝梢 | 复核十二株柏树的近廊分叉、远侧折叶与材质槽 | `Art/GardenLife.md#1.219 廊柏 · 南廊树冠与乘风落点` `Tools/baixi.py` `Tools/langbai_import.py` | 内部 |
| 廊柏复测 风眼落点 直跑偏航 | 核对原枝梢固定点、同机位柏林与键鼠偏航跑跳。两条实机脚本分别加 Langbai 和 --langbai | `Tools/langbai_fbx.py` `Tools/guosun_study.sh` `Tools/guosun_check.py` | 内部 |
| 过榫 南廊铜羽 木廊铜包角 榫头 | 查南廊跳口铜饰、铆钉、卷叶和木面位置 | `Art/Detail.md#1.218 过榫 · 南廊跳跃与开桥` `Source/JinCi/Fengsui.cpp` `Tools/jinci_art.py` | 内部 |
| 南廊起跳 铜羽助跑 断口失足 南机关 | 对照镜头方向、横移、起跳速度、救援与开桥条件 | `Source/JinCi/Guosun.h` `Source/JinCi/Court.cpp` `Design/02-关卡与谜题.md#3　机关、水位与三处高差` | 内部 |
| 过榫复测 南廊复拍 跳跃采样 | 从风眼到开桥，验证缓行失足、R 返回、起跳区与帧耗 | `Tools/guosun_study.sh` `Tools/guosun_check.py` `Prep/UE59/test_guosun.cpp` | 内部 |
| 引蒲 西阶菖蒲 风眼植被 石缝穗 | 查找西阶折叶、垂叶、根垫和风眼沿岸布置 | `Art/Detail.md#1.217 引蒲 · 西阶与风眼` `Source/JinCi/GardenLife.cpp` `Source/JinCi/Court.cpp` | 内部 |
| 风眼指路 乘风方向 西阶绕水 | 核对沿岸方向键、斜向转弯、返阶优先和乘风交互 | `Source/JinCi/Yinpu.h` `Design/02-关卡与谜题.md#3　机关、水位与三处高差` `Prep/UE59/test_yinpu.cpp` | 内部 |
| 引蒲复测 首波闪灰 风眼复拍 | 对照首次触水的主池连续性、植被风动、转身与键鼠乘风 | `Tools/yinpu_study.sh` `Tools/yinpu_check.py` `Tools/check_playtest.py` | 内部 |
| 照阶 水下石阶 踏面焦散 水下透光 | 核对鱼沼近阶透光、踏面与立面光纹及退水遮挡 | `Art/Detail.md#1.216 照阶 · 鱼沼水下石阶` `Tools/zhaojie_import.py` `Tools/qianjie_import.py` | 内部 |
| 入水距离 深水预警 浅水折返 | 核查高水位进阶预警、Ctrl 缓行与浅水折返提示 | `Source/JinCi/Zhaojie.h` `Source/JinCi/Court.cpp` `Source/JinCi/Shiyin.h` | 内部 |
| 照阶复测 浅阶停步 | 同路线核查缓行松键、浅水折返、深水救援、退水和帧耗 | `Tools/feimo_study.sh` `Tools/feimo_check.py` `Prep/UE59/test_zhaojie.cpp` | 内部 |
| 分水 深水水线 贴身尾波 | 定位高水位接触暗部、迎水亮边和折返时留在原处的波纹 | `Art/Detail.md#1.215 分水 · 鱼沼深水返阶` `Source/JinCi/Feimo.cpp` `Tools/fenshui_import.py` | 内部 |
| 返阶距离 侧视返阶 | 核对由键位和镜头朝向推算的剩余米数、停步与退水清除 | `Source/JinCi/Fenshui.h` `Source/JinCi/Court.cpp` `Prep/UE59/test_fenshui.cpp` | 内部 |
| 分水复测 贴身水线验收 | 复拍东西两阶、侧视与停步，核对水线、救援和帧耗 | `Tools/feimo_study.sh` `Tools/feimo_check.py` `Content/Yingbo/M_FenshuiEdge.uasset` | 内部 |
| 飞沫 鱼沼水花 水阶飞溅 入水飞沫 | 核对西阶和东阶的水花、滴珠、反光材质与触发时机 | `Art/Detail.md#1.201 飞沫 · 高水位返阶` `Source/JinCi/Feimo.cpp` `Tools/feimo_import.py` | 内部 |
| 深水返阶 落水倒计时 返阶按键 | 核对返阶路线、镜头朝向、可达性与高水位触水判定 | `Source/JinCi/Feimo.h` `Source/JinCi/PondWake.h` `Prep/UE59/test_feimo.cpp` | 内部 |
| 飞沫复测 返阶复拍 | 测试两侧石阶往返、落水超时和水花帧耗 | `Tools/feimo_study.sh` `Tools/feimo_check.py` | 内部 |
| 归莲 飞梁莲心 桥心莲纹 铜嵌 莲纹浮雕 | 检查桥面铜纹、莲实、动态亮边和踏面承托 | `Art/Detail.md#1.200 归莲 · 飞梁莲心` `Source/JinCi/Fengsui.cpp` `Tools/guilian_import.py` | 内部 |
| 桥心安全点 返桥读档 旅程记录 桥心手动存档 | 核对地表站位、脱战条件、恢复位置与新旧旅程兼容 | `Source/JinCi/BridgeGuide.h` `Source/JinCi/Expedition.cpp` `Source/JinCi/ArchiveRoute.cpp` | 内部 |
| 归莲复测 桥心复拍 莲心读写 | 比较走上莲台、踩踏高度、回到安全点和独立两次启动 | `Tools/guilian_study.sh` `Tools/guilian_check.py` | 内部 |
| 泥踪 鱼沼退水 池底足迹 残水涟漪 白阶减速 | 检查鱼沼低水位的泥印、水沟波纹、脚掌着地与白阶通行 | `Art/Surfaces.md#1.199 泥踪 · 鱼沼退水后的脚步` `Source/JinCi/SiltTrail.h` `Tools/nizong.py` | 内部 |
| 泥踪复测 白阶返桥 涉泥验收 | 复拍退水后的缓行、拾取桥墩拓印和返回飞梁，验证足迹随时间消退 | `Tools/nizong_study.sh` `Tools/nizong_check.py` `Tools/nizong_import.py` | 内部 |
| 让柏 北院大柏 柏荫树干 古柏碰撞 | 对照大柏的源模型截面、树位与角色阻挡 | `Art/GardenLife.md#1.210 让柏 · 池前两株大柏` `Source/JinCi/CypressSites.h` `Source/JinCi/TempleWalk.cpp` | 内部 |
| 大柏遮挡 大柏树皮 树后人物 树冠视线范围 | 检查相机与树干的交线、树皮恢复和北院树冠的视线筛选 | `Source/JinCi/RiverNotes.cpp` `Tools/toulin_bark.py` `Source/JinCi/GardenLife.cpp` | 内部 |
| 让柏复测 古柏绕行验收 | 同机位对比北院大柏阻挡、侧移视线、树冠和四组帧耗 | `Tools/menbai_study.sh` `Tools/menbai_check.py` `Prep/UE59/test_quanbai.py` | 内部 |
| 亭柏 北院柏树 亭旁小柏 北院低枝 | 检查北院东侧小柏的折叶、树皮、枝梢伸展和远近细节 | `Art/GardenLife.md#1.209 亭柏 · 北院池畔` `Source/JinCi/GardenLife.cpp` `Source/JinCi/GardenEdition.h` | 内部 |
| 北院绕树 北院树干 北院银杏碰撞 | 核对北院银杏和柏树的碰撞轴、树后视线与绕行空间 | `Source/JinCi/TempleWalk.cpp` `Source/JinCi/GardenLife.cpp` `Source/JinCi/Court.cpp` | 内部 |
| 亭柏复测 北院树冠验收 | 检查北院两株树的接近、转向、绕行和树冠帧耗 | `Tools/menbai_study.sh` `Tools/menbai_check.py` `Prep/UE59/test_garden.py` | 内部 |
| 透林 树干遮挡 绕树视线 镜头穿树 树枝挡人 | 比较山门和南院侧移时的前景遮挡，检查树皮材质与肩背视线参数 | `Art/GardenLife.md#1.206 透林 · 绕树时的视线` `Tools/toulin_bark.py` `Source/JinCi/GardenLife.cpp` | 内部 |
| 透林复测 绕树转身 树干遮挡验收 | 核对六株树前后的实机站位、镜头、角色轮廓和转身恢复 | `Tools/menbai_study.sh` `Tools/menbai_check.py` `Source/JinCi/Court.cpp` | 内部 |
| 门柏 山门柏树 山门柏叶 山门低枝 | 核对山门两株配景柏的侧枝弧线、折面叶簇和视线 | `Art/GardenLife.md#1.205 门柏 · 山门与第一渠` `Source/JinCi/GardenLife.cpp` `Tools/quanbai_grove.py` | 内部 |
| 山门树干 山门绕树 银杏碰撞 树根挡路 | 检查四株树的轴线、角色阻挡与镜头通行 | `Source/JinCi/TempleWalk.cpp` `Source/JinCi/GardenLife.h` `Source/JinCi/Court.cpp` | 内部 |
| 门柏复测 山门树木验收 | 实测四株树绕行、近远树冠和旧版开销 | `Tools/menbai_study.sh` `Tools/menbai_check.py` `Prep/UE59/test_garden.py` | 内部 |
| 泉柏 南院柏树 树干穿模 柏叶遮挡 树干碰撞 | 比较量泉石案后柏树的枝叶和树皮，检查两棵树的主干阻挡与镜头视线 | `Art/GardenLife.md#1.198 泉柏` `Source/JinCi/GardenLife.cpp` `Source/JinCi/TempleWalk.cpp` | 内部 |
| 泉柏复测 柏树绕行 低枝挡人 | 复测石案交互、低枝视线和绕树路线，核对远近树冠 | `Tools/quanbai_study.sh` `Tools/quanbai_check.py` `Tools/quanbai_grove.py` | 内部 |
| 树木 柏树 小柏 树干 枝叶 树冠 | 南院柏树分开对照枝干和枝叶，定位实例生成 | `Art/GardenLife.md#1.187 柏脉 · 南院小柏的枝干` `Art/GardenLife.md#1.186 柏羽 · 南院小柏的枝叶` `Source/JinCi/GardenLife.cpp` | 内部 |
| 植被性能 注册 卡顿 | 查前院植被首次注册，区分加载尖峰与稳态开销 | `Art/GardenLife.md#1.185 合林 · 前院植被首次注册` `Source/JinCi/GardenLife.cpp` | 内部 |
| 水面性能 水面帧耗 帧耗 蒲清 | 核查南院水材质成本，比较正反顺序的基准测试 | `Art/Surfaces.md#1.191 蒲清 · 南院水面帧耗` `Tools/puqing_water.py` `Tools/gate_sky.sh` | 内部 |
| 复拍 浮叶验收 莲摇验收 对照截图 | 南院复拍用独立标签，再按章节检查图片及性能样本 | `Art/Surfaces.md#复测莲摇` `Tools/baiyu_study.sh` `Tools/quanyi_check.py` | 内部 |
| 莲盘验收 | 对照 1.192 静态叶盘与更早版本，禁用后续的叶片运动 | `Art/Surfaces.md#1.192 莲盘 · 南院浮叶` `Tools/baiyu_study.sh` `Tools/quanyi_check.py` | 内部 |
| 性能 场景性能 帧率 预算 基准 性能优化 | 从预算与测量条件开始，指定路线后再选局部基准 | `Design/05-制作与验收.md#内容与性能预算` `Art/Performance.md#优化范围` `Tools/benchmark.sh` | 内部 |
| 主角 角色 沈汀 造型 建模 | 对照实机轮廓，核查人物导入和运行时装配 | `Art/CharacterReview.md#先看实机近景，再看游玩视角` `Art/CharacterReview.md#导入与回读` `Source/JinCi/PilgrimVisual.cpp` | 内部，造型参考另核 |
| 动画 角色动画 人物动画 步态 绑定 骨骼 滑步 动作 足底 | 先查蒙皮，再查运行时修正和步态 | `Art/PilgrimRig.md#网格与绑定` `Art/PilgrimRig.md#运行时动作修正` `Source/JinCi/PilgrimMotion.h` | 内部 |
| 巨鲵 怪物 怪物建模 溺泉守 | 听水潭敌人造型与运动 | `Art/Grotto.md#1.48 盲渊巨鲵 · 伏潭` `Source/JinCi/NewtMotion.h` | 内部，图板另核 |
| 木伶 悬梁影 戏台 | 复核悬索形体和姿态 | `Art/Rafters.md#1.42　千手木伶 · 弦音` `Source/JinCi/MulingPose.h` | 内部，图板另核 |
| 邑姜 终战 首领 Boss | 区分战斗阶段、造型与动画 | `Design/03-敌人与首领.md#5.3　阶段时序` `Art/Sanctum.md#1.45　邑姜之影 · 澄漪` `Source/JinCi/YiJiangPose.h` | 内部，图板另核 |
| 关卡 白盒 动线 谜题 水位 | 先核对玩家路径与机关约束，再定位白盒 | `Design/02-关卡与谜题.md#1　总图和玩家动线` `Design/02-关卡与谜题.md#3　机关、水位与三处高差` `Content/Maps/L_FishPond.umap` | 内部 |
| 汀砾 草根砾石 水中孤石 | 核对东池水线的砾石高低、苔垫与短叶 | `Art/GardenLife.md#1.292 汀砾 · 草根砾石与灯后转身` `Source/JinCi/GardenLife.cpp` `Tools/check_playtest.py` | 内部 |
| 灯后转身 沿池按键闪动 | 核对快速转身时目标栏的方向切换与恢复 | `Source/JinCi/Guihuan.h` `Source/JinCi/FirstSteps.cpp` `Prep/UE59/test_guihuan.cpp` | 内部 |
| 汀砾复测 水岸计时 | 复测两岸横移、绕灯与转身，核对独立帧时间 | `Tools/quanan_study.sh` `Tools/chijiao_check.py` `Art/GardenLife.md#汀砾复测` | 内部 |
| 参差 灯旁嫩叶 灯后金环 | 调整四处根床阔叶展开程度，核对离开石灯后快速转向金环的方向提示 | `Art/GardenLife.md#1.297 参差 · 灯旁阔叶与回身指引` `Source/JinCi/GardenLife.cpp` `Source/JinCi/Guihuan.h` | 内部 |
| 山门灰树 石道缺纹理 | 从山门前固定机位检查树冠色彩与中央石板细节 | `Tools/check_playtest.py` `Prep/UE59/test_shilu.py` | 内部 |
| 参差复测 石灯转向复测 | 核对两岸键鼠、叶片明暗、金环转身及两院帧耗 | `Tools/quanan_study.sh` `Tools/chijiao_check.py` `Prep/UE59/test_guihuan.cpp` | 内部 |
| 叶弧 阔叶卷边 地被阔叶 | 核对四处根床的叶脊、下垂、叶脉与透光材质 | `Art/GardenLife.md#1.290 叶弧 · 池边阔叶与灯侧通行` `Source/JinCi/GardenLife.cpp` `Tools/quanting_leaf.py` | 内部 |
| 灯侧通行 灯旁回中轴 | 复查灯座两侧留距和回中轴时的键鼠指引 | `Source/JinCi/Guihuan.h` `Source/JinCi/FirstSteps.cpp` `Prep/UE59/test_guihuan.cpp` | 内部 |
| 叶弧复测 阔叶明暗 | 校验石灯近景、阴影区、两院行走与计时 | `Tools/quanan_study.sh` `Tools/chijiao_check.py` `Art/GardenLife.md#叶弧复测` | 内部 |
| 砾缘 根床外缘 碎石短草 | 复查四处种植带与铺地交界的弯折、碎石、苔垫和短叶 | `Art/GardenLife.md#1.289 砾缘 · 根床与石灯绕行` `Source/JinCi/GardenLife.cpp` `Tools/check_playtest.py` | 内部 |
| 绕过石灯 灯座避让 | 检查灯座后方的绕行按键、转向与回中轴提示 | `Source/JinCi/Guihuan.h` `Source/JinCi/FirstSteps.cpp` `Prep/UE59/test_guihuan.cpp` | 内部 |
| 砾缘复测 灯后起步 | 对照南北池边起步、走过灯座和穿门到献殿的画面及帧耗 | `Tools/quanan_study.sh` `Tools/chijiao_check.py` `Art/GardenLife.md#砾缘复测` | 内部 |
| 池角 长池东端 石缝垂叶 | 核对两岸浅滩、覆苔砾石和压顶石缝 | `Art/GardenLife.md#1.288 池角 · 长池东端与石灯旁返程` `Source/JinCi/GardenLife.cpp` `Tools/check_playtest.py` | 内部 |
| 看水回中轴 池边石灯 | 复查池角背对献殿时的横移按键、灯座留距和金环交接 | `Source/JinCi/Guihuan.h` `Prep/UE59/test_guihuan.cpp` `Design/02-关卡与谜题.md` | 内部 |
| 池角复测 长池端头回放 | 对照南北池岸、入殿和穿门帧耗 | `Tools/chijiao_check.py` `Tools/quanan_study.sh` `Art/GardenLife.md#池角复测` | 内部 |
| 石丛 门道植被 院门地被 | 检查四处石丛的石边、苔垫、弯叶与通行净空 | `Art/GardenLife.md#1.287 石丛 · 院门地被与中轴通行` `Source/JinCi/GardenLife.cpp` `Tools/check_playtest.py` | 内部 |
| 绕开石丛 门内横移 石灯纠偏 | 检查偏离石道后的按键和提示交接 | `Source/JinCi/Guihuan.h` `Source/JinCi/FirstSteps.cpp` `Prep/UE59/test_guihuan.cpp` | 内部 |
| 石丛复测 门道地被回放 | 对比四个起点、两院穿门到献殿的通路和帧耗 | `Tools/shicong_check.py` `Tools/quanan_study.sh` `Art/GardenLife.md#石丛复测` | 内部 |
| 献枋 献殿彩画 匾额两侧花纹 | 核对朱门四道彩枋、投影与匾额净空 | `Art/Prelude.md#1.286 献枋 · 献殿彩画与金环引导` `Source/JinCi/TempleWalk.cpp` `Tools/check_playtest.py` | 内部 |
| 走过金环 金环侧入 朱门纠偏 | 检查进殿距离、方向按键与穿过金环后的返回提示 | `Source/JinCi/Guihuan.h` `Source/JinCi/FirstSteps.cpp` `Prep/UE59/test_guihuan.cpp` | 内部 |
| 献枋复测 金环回放 | 复测三种入殿方向、朱门实机画面和帧耗 | `Tools/xianfang_check.py` `Tools/quanan_study.sh` `Art/Prelude.md#献枋复测` | 内部 |
| 灯纱 前院红灯笼 灯罩过曝 | 核对前院灯罩本地坐标、绢纱褶皱和金边 | `Art/Prelude.md#1.285 灯纱 · 前院灯笼与北院石道` `Tools/dengsha_import.py` `Content/Dengsha/M_DengshaSilk.uasset` | 内部 |
| 北院石道远端 北院远端纠偏 | 检查两列石灯内侧、穿门和金环交接 | `Source/JinCi/Chixi.h` `Source/JinCi/Court.cpp` `Prep/UE59/test_chixi.cpp` | 内部 |
| 灯纱复测 绢纱回放 | 复测日照和背光、两侧起步与按 E 入殿 | `Tools/dengsha_check.py` `Tools/quanan_study.sh` `Art/Prelude.md#灯纱复测` | 内部 |
| 门彩 院门彩枋 横梁花纹拉伸 | 检查四座院门的彩枋、梁底纹样和投影 | `Art/Performance.md#1.284 门彩 · 院门彩枋与北院回程` `Source/JinCi/TempleWalk.cpp` `Tools/check_playtest.py` | 内部 |
| 北院穿门 北院提前提示入殿 | 核对北院东门的键盘方向、石道两侧纠偏和金环交接 | `Source/JinCi/Chixi.h` `Source/JinCi/FirstSteps.cpp` `Prep/UE59/test_chixi.cpp` | 内部 |
| 门彩复测 彩枋对照 南北穿门 | 比较南北两院穿门画面、入殿与沿池帧耗 | `Tools/mencai_check.py` `Tools/quanan_study.sh` `Art/Performance.md#门彩复测` | 内部 |
| 门道 院门远景帧耗 廊灯距离 | 检查屋顶、廊灯和楼阁切换细节的距离及材质槽 | `Art/Performance.md#1.283 门道 · 院门远景与石道纠偏` `Source/JinCi/TempleWalk.cpp` `Tools/check_playtest.py` | 内部 |
| 石道纠偏 院门两侧 横移引导 | 检查靠近门灯时两侧的按键、偏角与接回中轴 | `Source/JinCi/Chixi.h` `Source/JinCi/FirstSteps.cpp` `Prep/UE59/test_chixi.cpp` | 内部 |
| 门道复测 入殿回放 两侧起步 | 对比沿池机位和院门帧时，复测南北两院按 E 入殿 | `Tools/mendao_check.py` `Tools/quanan_study.sh` `Art/Performance.md#门道复测` | 内部 |
| 杏根 银杏根颈 暴露根系 | 检查两株银杏的粗根、分叉和苔垫 | `Art/GardenLife.md#1.282 杏根 · 南院树根与绕树视线` `Source/JinCi/GardenLife.cpp` `Prep/UE59/test_quanan.py` | 内部 |
| 南院银杏碰撞 树干通行 绕树视线 | 核对银杏中心线、角色阻挡、镜头避让和重新入院 | `Source/JinCi/TempleWalk.cpp` `Source/JinCi/GardenLife.h` `Source/JinCi/Court.cpp` | 内部 |
| 杏根复测 绕树回放 | 对照碰撞、肩背视野、沿池和院门路线 | `Tools/xinggen_check.py` `Tools/quanan_study.sh` `Art/GardenLife.md#杏根复测` | 内部 |
| 杏弯 南院银杏 转角树冠 | 检查两株银杏的枝条、扇叶与叶簇 | `Art/GardenLife.md#1.281 杏弯 · 南院两株银杏与灯笼院门` `Source/JinCi/GardenLife.cpp` `Prep/UE59/test_quanan.py` | 内部 |
| 灯笼院门 转角朝向 | 检查转向角度与前进条件 | `Source/JinCi/Chixi.h` `Source/JinCi/FirstSteps.cpp` `Prep/UE59/test_chixi.cpp` | 内部 |
| 杏弯复测 院门回放 | 验证鼠标转向、银杏轮廓、通行与帧耗 | `Tools/xingwan_check.py` `Tools/quanan_study.sh` `Art/GardenLife.md#杏弯复测` | 内部 |
| 汀隅 池角植被 第三池浅岸 | 核对门柱旁浅水石、折叶、苔垫和穗头的高低与水线 | `Art/GardenLife.md#1.280 汀隅 · 第三池浅岸与拱门通行` `Source/JinCi/GardenLife.cpp` `Prep/UE59/test_quanan.py` | 内部 |
| 门柱避让 绕柱 拱门通行 | 检查靠近立柱时的横移、转向与院门交接 | `Source/JinCi/Chixi.h` `Source/JinCi/FirstSteps.cpp` `Prep/UE59/test_chixi.cpp` | 内部 |
| 汀隅复测 南院穿门 | 同起点复现卡柱，验证沿池试水、跳过和计时 | `Tools/tingyu_check.py` `Tools/quanan_study.sh` `Art/GardenLife.md#汀隅复测` | 内部 |
| 铜锈材质 两院风化 拱门石座 铜饰氧化 | 查石座潮线、铜饰、刻纹和漆面的材质图与组件绑定 | `Tools/tongxiu_import.py` `Source/JinCi/TempleWalk.cpp` `Art/Prelude.md#1.279 铜锈 · 两院风化与南院试水` | 内部 |
| 双杯转向 试水朝向 斜向接近 | 核对南院双杯中点方位与 E 试水、停流提示的交接 | `Source/JinCi/Quanan.h` `Source/JinCi/FirstSteps.cpp` `Prep/UE59/test_quanan.cpp` | 内部 |
| 铜锈复测 过拱门 沿池试水 | 对照南院键鼠、穿门和材质绑定，检查同路帧耗 | `Tools/tongxiu_check.py` `Prep/UE59/test_tongxiu.py` `Art/Prelude.md#铜锈复测` | 内部 |
| 台暮 两院石碑 远处拱门 侧院远景 | 查阅两院石碑与拱门的三档几何、材质和回退路径 | `Art/Prelude.md#1.278 台暮 · 水镜台转向与两院远景` `Tools/guihuan_import.py` `Source/JinCi/TempleWalk.cpp` | 内部 |
| 按住Q 石道转向 水镜台转身 | 核对返程转向条件、放开停转、移动与鼠标优先权 | `Source/JinCi/FirstSteps.cpp` `Source/JinCi/Court.cpp` `Source/JinCi/ArchiveRoute.cpp` | 内部 |
| 台暮复测 水镜台退行 两院分级 | 对比同一路线的远景、计时和转向后的涉渠结果 | `Tools/taimu_check.py` `Prep/UE59/test_taimu.py` `Art/Prelude.md#台暮复测` | 内部 |
| 渠畔 第三渠灌木 渠旁根床 | 检查两岸四处折叶、苔土、蕨丛与缓坡净空 | `Art/GardenLife.md#1.277 渠畔 · 灌木根床与第二渠折返` `Source/JinCi/GardenLife.cpp` `Prep/UE59/test_qupan.py` | 内部 |
| 第二渠重试 渠间石道 转向回路 | 复查侧移回到石道、方向键、距离与原岸退回 | `Source/JinCi/FirstSteps.cpp` `Source/JinCi/TempleWalk.cpp` `Source/JinCi/ArchiveRoute.cpp` | 内部 |
| 渠畔复测 两岸绕行 第二渠回放 | 比对双侧走位、第二渠重试与山门存档 | `Tools/quanan_study.sh` `Tools/qupan_check.py` `Art/GardenLife.md#渠畔复测` | 内部 |
| 墨洄 第三渠逆流 九道墨痕 | 检查墨痕轮廓、日光反射与涉水波源 | `Art/Surfaces.md#1.276 墨洄 · 第三渠逆流与折返` `Tools/mohui_ink.py` `Content/Mohui/M_MohuiWater.uasset` | 内部 |
| 折返重试 原岸方向 旅程按键 | 复查转向按键与 F5、F9 调试快捷键冲突 | `Source/JinCi/TempleWalk.cpp` `Config/DefaultInput.ini` `Prep/UE59/test_mohui.py` | 内部 |
| 墨洄复测 逆流复测 | 对照折返、隔离存档、实机画面和计时 | `Tools/quanan_study.sh` `Tools/mohui_check.py` `Art/Surfaces.md#墨洄复测` | 内部 |
| 石罅 东池压顶石 砌缝苔迹 | 检查石条上肩的退让、苔斑、三角数及材质 | `Art/Surfaces.md#1.275 石罅 · 东池压顶石与第三渠` `Source/JinCi/Shixia.h` `Tools/shixia_bank.py` | 内部 |
| 第三渠缓坡 涉渠返程 转身距离 | 核对读档后键鼠返程提示、转身、入水与第二渠交接 | `Source/JinCi/FirstSteps.cpp` `Source/JinCi/ArchiveRoute.cpp` `Prep/UE59/test_shixia.cpp` | 内部 |
| 石罅复测 东池石沿对照 | 对照压顶石几何、计时、隔离档与涉渠实机画面 | `Tools/quanan_study.sh` `Tools/shixia_check.py` `Art/Surfaces.md#石罅复测` | 内部 |
| 滩纹 东池草根 近岸细波 | 核对香蒲根脚遮光、波纹和材质参数 | `Art/Surfaces.md#1.291 滩纹 · 东池水线与沿岸通行` `Tools/tanwen_water.py` `Content/Tanwen/M_TanwenWater.uasset` | 内部 |
| 沿池去石灯 沿岸通行 | 检查两岸横移、按键与到灯后的方向切换 | `Source/JinCi/Guihuan.h` `Source/JinCi/FirstSteps.cpp` `Prep/UE59/test_guihuan.cpp` | 内部 |
| 滩纹复测 沿岸横移 | 复查水线、绕灯、金环与两院回程 | `Tools/quanan_study.sh` `Tools/chijiao_check.py` `Art/Surfaces.md#滩纹复测` | 内部 |
| 涵岸 东池浅滩 水下砾石带 | 复用莲曲九个纹理引用，核对东池近岸水深、压顶石下遮蔽和柏影 | `Art/Surfaces.md#1.274 涵岸 · 东池浅滩与返程存档` `Tools/hanan_water.py` `Content/Hanan/M_HananWater.uasset` | 内部 |
| 水镜台返程存档 纸偶读档 第三渠恢复 | 检查手动与自动读档的行进方向、记录版本和试印进度 | `Source/JinCi/Expedition.cpp` `Source/JinCi/ArchiveRoute.cpp` `Tools/hanan_check.py` | 内部 |
| 涵岸复测 东池俯视 | 验证两岸俯视和行进中的反射、分池绑定及隔离存档 | `Tools/quanan_study.sh` `Tools/hanan_check.py` `Art/Surfaces.md#涵岸复测` | 内部 |
| 柏翳 东池大柏 鳞叶受光 | 查东段四株大柏的内外受光和远处翼缘 | `Art/GardenLife.md#1.273 柏翳 · 东池大柏与回响练习` `Tools/baiyi_spray.py` `Content/Baiyi/M_BaiyiSpray.uasset` | 内部 |
| 纸偶漏接 回响暂停 重新锁定 | 核对解除练习、休整与重新合环 | `Source/JinCi/Prologue.h` `Source/JinCi/Court.cpp` `Prep/UE59/test_prologue.cpp` | 内部 |
| 柏翳复测 东池仰看 | 复测两岸大柏与纸偶重试路线 | `Tools/quanan_study.sh` `Tools/baiyi_check.py` `Art/GardenLife.md#柏翳复测` | 内部 |
| 阶荫 根床接触阴影 院门铺地 | 核对四处根床分布、土丘中心与遮罩 | `Art/Surfaces.md#1.293 阶荫 · 院门铺地与金环指引` `Tools/qingjie_mask.py` `Source/JinCi/GardenLife.cpp` | 内部 |
| 阶荫导入 地坪湿痕 | 核对新遮罩、地坪采样和导入 | `Tools/jieyin_import.py` `Content/Jieyin/M_JieyinCourt.uasset` `Content/Jieyin/T_JieyinGround.uasset` | 内部 |
| 金环转身 侧院回望 | 检查转身时的金环方向提示和按键恢复 | `Source/JinCi/FirstSteps.cpp` `Source/JinCi/Guihuan.h` `Tools/guihuan_check.py` | 内部 |
| 引尺 山门材质预载 石道提前加载 | 核对直接进庭院后首次回山门的铺地、石灯与切换耗时 | `Art/Detail.md#1.299 引尺 · 过山门找渠尺` `Source/JinCi/FirstSteps.cpp` `Tools/yingcui_check.py` | 内部 |
| 第一把渠尺 穿山门寻渠尺 门洞中央 | 从山门按镜头方向穿过两排门柱，斜向接近渠尺并按 E 拓印 | `Source/JinCi/FirstSteps.cpp` `Tools/yingcui_study.sh` `Tools/yingcui_check.py` | 内部 |
| 迎翠 山门树冠 山门石灯 | 核对庭院转入山门时树冠、铺地及石灯的材质准备 | `Art/Detail.md#1.298 迎翠 · 山门切换与旅程册` `Source/JinCi/Court.cpp` `Source/JinCi/TempleWalk.cpp` | 内部 |
| 旅程册快捷键 手动读档 空位提示 | 检查 M 与 F8 读取手动档、F9 恢复和空位输入 | `Source/JinCi/Expedition.cpp` `Source/JinCi/ArchiveRoute.cpp` `Tools/yingcui_check.py` | 内部 |
| 迎翠复测 山门切换计时 | 运行同机位切换、无截图计时、标题和隔离的跨进程存档测试 | `Tools/yingcui_study.sh` `Tools/yingcui_check.py` | 内部 |
| 映初 全景驻留 开场水面 | 对照庭院练习和山门，核对全景、法线、岸线、接触图的驻留层级与首帧耗时 | `Art/Detail.md#1.296 映初 · 庭院练习的开场倒影` `Tools/qiming_study.sh` `Tools/qiming_check.py` | 内部 |
| 启明 鱼沼开场 献殿门洞 | 检查水面与门扇材质准备、门柱净空和侧向回中 | `Art/Detail.md#1.295 启明 · 鱼沼开场与献殿出门` `Source/JinCi/Court.cpp` `Source/JinCi/Yinpu.h` | 内部 |
| 启明复测 开场倒影 门洞按键 | 两个开场机位和四条下阶路线，含按键、镜头和水面检查 | `Tools/qiming_study.sh` `Tools/qiming_check.py` `Prep/UE59/test_yinpu.cpp` | 内部 |
| 丹彩 入廊材质 首轮预警 | 复查构件材质的后台请求、检测时机和首次落雨 | `Art/Rafters.md#1.294 丹彩 · 入廊彩绘与首轮预警` `Source/JinCi/RafterGallery.cpp` `Source/JinCi/HighRoute.cpp` | 内部 |
| 丹彩复测 门扇灰格 | 对照异步启动的首个机位、梁廊彩绘及有界等待 | `Art/Rafters.md#丹彩复测` `Tools/check_playtest.py` `Prep/UE59/test_liangyin.cpp` | 内部 |
| 圣母殿神像验收 殿门占位 鱼沼门扇 | 复查鱼沼入场门扇和水面倒影、听水潭灯影、殿内左右窗格和金身的材质加载 | `Tools/check_playtest.py` `Prep/UE59/test_shilu.py` `Source/JinCi/Court.cpp` | 内部 |
| 梁廊彩绘 灰格占位 落雨栏板 | 核对梁廊入场和落雨时两侧彩绘是否已经载入 | `Tools/check_playtest.py` `Art/Surfaces.md#梁廊落雨机位的右侧彩绘` `Prep/UE59/test_shilu.py` | 内部 |
| 阶荫复测 地坪绑定 | 实测院门回程、灯后石板和转向提示 | `Tools/quanan_study.sh` `Tools/chijiao_check.py` `Art/Surfaces.md#阶荫复测` | 内部 |
| 石露 侧道石面 铺石高光 | 查庭院地坪的粗糙度、石缝破边和树根遮罩 | `Art/Surfaces.md#1.272 石露 · 侧道石面与池边反光` `Tools/shilu_court.py` `Content/Shilu/M_ShiluCourt.uasset` | 内部 |
| 纸偶施印 试印气力 练习后返程 | 复核锁定距离、超距气力、闪避后侧移返回第三渠 | `Source/JinCi/FirstSteps.cpp` `Source/JinCi/Xianbian.h` `Prep/UE59/test_shilu.cpp` | 内部 |
| 石露复测 试印复测 | 回放两岸石材、超距施印、回响闪避及第三渠交接 | `Tools/quanan_study.sh` `Tools/shilu_check.py` `Art/Surfaces.md#石露复测` | 内部 |
| 汀麓 东池树下 东池远岸 | 查看献殿一侧两岸的低灌木、蕨草与通路范围 | `Art/GardenLife.md#1.271 汀麓 · 东池树下与纸偶锁定` `Source/JinCi/GardenLife.cpp` `Prep/UE59/test_tinglu.py` | 内部 |
| 纸偶锁定 背向纸偶 试印提示 | 检查纸偶朝向、遮挡、锁定和第三渠返程提示 | `Source/JinCi/FirstSteps.cpp` `Source/JinCi/Court.cpp` `Tools/tinglu_check.py` | 内部 |
| 汀麓复测 东池复测 | 用 --tinglu 回放东池两岸、取卷后试印与直达第三渠 | `Tools/quanan_study.sh` `Tools/tinglu_check.py` `Art/GardenLife.md#汀麓复测` | 内部 |
| 莲曲 长池睡莲 睡莲倒影 | 检查四座长池二十丛花叶的布局、倒影和接触波纹 | `Art/Surfaces.md#1.270 莲曲 · 长池睡莲与拓印` `Source/JinCi/Lianqu.h` `Tools/lianqu_water.py` | 内部 |
| 台门分路 拓印按键 卷轴提示 | 复核倒字与第三渠方向、互动距离和手记收录 | `Source/JinCi/FirstSteps.cpp` `Source/JinCi/Court.cpp` `Tools/lianqu_check.py` | 内部 |
| 莲曲复测 睡莲复测 | 用 --lianqu 复测花叶、两段石道、拓印与第三渠衔接 | `Tools/quanan_study.sh` `Tools/lianqu_check.py` `Art/Surfaces.md#莲曲复测` | 内部 |
| 疏光 柏影分布 前院级联 | 检查石灯、柏树投影和前院各画质的阴影分布 | `Art/Daylight.md#1.269 疏光 · 柏影与回中轴` `Source/JinCi/Daylight.cpp` `Prep/UE59/test_shuguang.py` | 内部 |
| 面朝东侧回程 侧移后倒退 | 复核回到路中后按 S 去水镜台或第三渠，检查反走退出 | `Source/JinCi/Xianbian.h` `Source/JinCi/FirstSteps.cpp` `Prep/UE59/test_shuguang.cpp` | 内部 |
| 疏光复测 岔路阴影复测 | 用 --shuguang 对比两岸环视、倒退过台门和两路帧耗 | `Tools/quanan_study.sh` `Tools/shuguang_check.py` `Art/Daylight.md#疏光复测` | 内部 |
| 柏湾 西池柏下 长池地被 | 查看西段南北两岸柏树、折叶灌木与池岸通路 | `Art/GardenLife.md#1.268 柏湾 · 西池柏下与池边转身` `Source/JinCi/GardenLife.cpp` `Tools/check_playtest.py` | 内部 |
| 池边转身 环顾回中轴 | 检查朝东回望时的键位、角度与反走退出 | `Source/JinCi/Xianbian.h` `Source/JinCi/FirstSteps.cpp` `Prep/UE59/test_chiwen.cpp` | 内部 |
| 柏湾复测 西池环视复测 | 用 --baiwan 复测两岸转身、柏下植被、第三渠衔接与计时 | `Tools/quanan_study.sh` `Tools/baiwan_check.py` `Art/GardenLife.md#柏湾复测` | 内部 |
| 池纹 中轴长池 长池反光 | 复用四座长池的水面、池岸与荷叶反射 | `Art/Surfaces.md#1.267 池纹 · 中轴长池与回程` `Tools/chiwen_water.py` `Content/Chiwen/M_ChiwenWater.uasset` | 内部 |
| 池岸回中轴 石灯绕行 | 在东西两段石道靠近池沿后恢复回访路线 | `Source/JinCi/Xianbian.h` `Source/JinCi/FirstSteps.cpp` `Prep/UE59/test_chiwen.cpp` | 内部 |
| 池纹复测 长池复测 | 用 --chiwen 检查四处独立材质、侧移、转向和远近水面 | `Tools/quanan_study.sh` `Tools/chiwen_check.py` `Art/Surfaces.md#池纹复测` | 内部 |
| 潋光 水镜台逆光 教学池水面 | 查纸偶倒影、岸草、斜波和收录倒字时的水纹 | `Art/Surfaces.md#1.266 潋光 · 水镜台逆光与拓印回波` `Tools/lianguang_water.py` `Content/Lianguang/M_LianguangWater.uasset` | 内部 |
| 拓印回波 第三渠返程 | 查首次拓印的落点与寿命、回中轴和距离交接 | `Source/JinCi/TempleWalk.cpp` `Source/JinCi/FirstSteps.cpp` `Source/JinCi/Xianbian.h` | 内部 |
| 潋光复测 教学池复测 | 用 --lianguang 检查首拓、再看、略过与第三渠提示 | `Tools/quanan_study.sh` `Tools/lianguang_check.py` `Art/Surfaces.md#潋光复测` | 内部 |
| 镜廊 水镜台屋檐 回廊远景 | 查前院屋檐与回廊的分级副本、材质槽和投影 | `Art/Prelude.md#1.265 镜廊 · 沿池回水镜台` `Tools/guihuan_import.py` `Source/JinCi/TempleWalk.cpp` | 内部 |
| 倒字引路 回水镜台 | 复核献殿回访时从两池之间到纸面的按键、转向和距离 | `Source/JinCi/Xianbian.h` `Source/JinCi/FirstSteps.cpp` `Prep/UE59/test_jinglang.cpp` | 内部 |
| 镜廊复测 倒字复测 | 用 --jinglang 比较折返路线、重复拓印和实机帧耗 | `Tools/quanan_study.sh` `Tools/jinglang_check.py` `Art/Prelude.md#镜廊复测` | 内部 |
| 献匾 献殿匾额 朱门金字 | 查献殿入口笔画、材质、尺寸及回退 | `Art/Prelude.md#1.264 献匾 · 朱门与回访两院` `Art/JinCi_Xianbian.blend` `Content/Xianbian/SM_Xianbian.uasset` | 内部 |
| 云匾 山门匾额 水镜台题字 牌匾制作 | 复用三处门额的铜边、卷云、笔画及独立导入流程 | `Tools/yunbian.py` `Tools/yunbian_import.py` `Art/Prelude.md#1.182 云匾 · 山门与水镜台` | 内部 |
| 回访两院 献殿返回 两院岔路 | 验证回访后方向、石灯和柱脚净空，避免立刻指回金环 | `Source/JinCi/Xianbian.h` `Source/JinCi/FirstSteps.cpp` `Prep/UE59/test_xianbian.cpp` | 内部 |
| 献匾复测 朱门往返 | 用 --xianbian 回放入殿与返回，检查两次前院重建、线索、画面及帧耗 | `Tools/quanan_study.sh` `Tools/xianbian_check.py` `Art/Prelude.md#献匾复测` | 内部 |
| 归环 院门帧耗 前院远景网格 院门远景 | 检查楼阁、门顶、廊灯的三档几何和阴影 | `Art/Performance.md#1.263 归环 · 院门远景与金环引路` `Source/JinCi/TempleWalk.cpp` `Tools/guihuan_import.py` | 内部 |
| 金环引路 先回中轴 献殿入口 | 核对南北院出口、石灯净空及按 E 进入献殿 | `Source/JinCi/Guihuan.h` `Source/JinCi/FirstSteps.cpp` `Prep/UE59/test_guihuan.cpp` | 内部 |
| 归环复测 院门画面对照 | 按 --guihuan 回放横移、转身和入殿，比较帧时与材质绑定 | `Tools/quanan_study.sh` `Tools/guihuan_check.py` `Art/Performance.md#归环复测` | 内部 |
| 池隙 池缝地被 量泉池沿 | 核对三池近侧的苔垫、垂茎、石缝位置与庭院批次 | `Art/GardenLife.md#1.262 池隙 · 量泉池沿与返程` `Source/JinCi/GardenLife.cpp` `Tools/check_playtest.py` | 内部 |
| 沿池返程 南院出口 穿院门回石道 | 检查跳过试水、中途离开与转角按键 | `Source/JinCi/Chixi.h` `Source/JinCi/FirstSteps.cpp` `Prep/UE59/test_chixi.cpp` | 内部 |
| 池隙复测 量泉池路线 | 使用 --chixi 回放沿池返程，对照键鼠轨迹、画面和帧耗 | `Tools/quanan_study.sh` `Tools/chixi_check.py` `Art/GardenLife.md#1.262 池隙 · 量泉池沿与返程` | 内部 |
| 泉案 量泉石案 接水波纹 杯脚潮痕 | 检查南院石案束腰、两处承盘与落水点凹陷 | `Art/Liangquan.md#1.261 泉案 · 量泉石案与接水波纹` `Source/JinCi/MeasureFlow.cpp` `Source/JinCi/Quanan.h` | 内部 |
| 南院试水引路 石案步行距离 铜杯转向 | 核对可选试水的安全走向、距离和交互交接 | `Source/JinCi/Quanan.h` `Source/JinCi/FirstSteps.cpp` `Prep/UE59/test_quanan.cpp` | 内部 |
| 泉案复测 南院试水路线 | 独立回放并核对键鼠方向、两次停流、引水画面与帧耗 | `Tools/quanan_study.sh` `Tools/quanan_check.py` `Art/Liangquan.md#1.261 泉案 · 量泉石案与接水波纹` | 内部 |
| 观泉 南院量泉 试引泉水 长按俯看 南院铜杯 | 复核长按 E 与轻按的区别、铜杯内壁折射和两次停流条件 | `Art/Liangquan.md#1.197 观泉` `Source/JinCi/MeasureFlow.cpp` `Tools/guanquan_water.py` | 内部 |
| 观泉复测 南院试水验收 | 对照俯看水位、松手与移动退出，检查地宫杯量隔离 | `Tools/guanquan_study.sh` `Tools/guanquan_check.py` `Prep/UE59/test_spring_lesson.cpp` | 内部 |
| B2 量水台 双杯 杯量 复位 单步提示 双杯引水 | 复核地下水宫的杯量规则、最短提示、预览和键盘确认 | `Design/地宫遭遇开发说明.md#双杯引水` `Source/JinCi/Resonance.h` `Source/JinCi/Court.cpp` | 内部 |
| 流盏 铜杯水位 双杯水面 杯体容积 双杯动画 | 核对 B2 铜杯内壁剖面和水位材质，区分南院演示与地宫机关 | `Source/JinCi/BowlProfile.h` `Tools/liuzhan_import.py` `Source/JinCi/WaterPalace.cpp` | 内部 |
| 流盏复测 双杯验收 | 逐帧复测六次水位变化和结算时机 | `Design/地宫遭遇开发说明.md#流盏实机复测` `Tools/liuzhan_study.sh` `Tools/liuzhan_check.py` | 内部 |
| 惊漪 盲影红圈 落点锁定 循声闪避 | 区分寻声、锁定、受击与排水，检查哪一刻适合闪避 | `Design/地宫遭遇开发说明.md#惊漪与盲影落点` `Source/JinCi/Undercurrent.h` `Source/JinCi/Court.cpp` | 内部 |
| 水中灯 祭台灯影 惊漪水纹 回廊冲击波 | 对照水中灯与印台的反射近似、预警水纹和冲击回波 | `Tools/yinqu_water.py` `Source/JinCi/WaterPalace.cpp` `Content/Pujing/M_JingyiWater.uasset` | 内部 |
| 惊漪复测 盲影闪避验收 盲影追声测试 | 检查两处落点、同路线侧移与闪避、缓行、退水和 GPU 帧耗 | `Tools/jingyi_study.sh` `Tools/jingyi_check.py` `Prep/UE59/test_undercurrent.cpp` | 内部 |
| 行澜 涉水脚步 脚步涟漪 缓行水声 盲影听觉 | 按水面实际高度判断接触，共用脚步声、惊动判定和波源 | `Design/地宫遭遇开发说明.md#行澜涉水反馈` `Source/JinCi/Undercurrent.h` `Source/JinCi/DepthGameplay.cpp` | 内部 |
| 行澜复测 涉水验收 | 比较普通步、缓行、从干岸走入水中的同路线实机帧 | `Design/地宫遭遇开发说明.md#行澜涉水反馈` `Tools/xinglan_study.sh` `Tools/xinglan_check.py` | 内部 |
| 引泉回廊 B2水面 回廊水面 廊漪 回廊灯影 地宫积水 | 核对 B2 浅水波纹、室内灯影和退水高度 | `Design/地宫遭遇开发说明.md#引泉回廊的水面` `Tools/yinqu_water.py` `Source/JinCi/WaterPalace.cpp` | 内部 |
| 操作 输入 镜头 | 追踪输入和相机行为 | `Design/01-角色与操作.md#输入与镜头` `Source/JinCi/WayfarerInput.cpp` | 内部 |
| 存档 读档 恢复 坏档 | 按恢复规则查存取逻辑和回归路线，使用隔离测试槽 | `Design/04-界面存档与表现.md#数据与恢复` `Source/JinCi/Expedition.cpp` `Source/JinCi/ArchiveRoute.cpp` | 内部 |
| 音效 声音 铜钟 | 核对地宫音效合成与导入 | `Art/PalaceAudio.md#复现与检查` `Tools/palace_audio.py` `Tools/palace_audio_import.py` | 内部原声，见制作记录 |
| 玩法 功能 验收 构建 回归 | 先定通过条件，复用工程构建与实机检查入口 | `Design/05-制作与验收.md#验收清单` `Tools/jinci.sh` `Tools/check_playtest.py` | 内部 |

## 维护和诊断

在根目录运行 `python3 -B Tools/Skills/game-3d-pipeline/scripts/resource_index.py find 南院浮叶`。命中后按输出行号读到下一个同级标题即可。找不到时用 `scan` 加路径片段或在目标目录检索符号。遇到陈旧条目先核对当前工作树，补充新路径或更正章节，再运行 `check`。工具只检查路径和标题，不判定授权或画面质量。

例如“叶片在动，水面阴影没跟上”，先查“浮叶”，确认布局、动画相位和着色器采样是否一致。如证据指向网格生成，再针对性查找程序植被。确认需要复拍时查“浮叶验收”。不要把海浪算法、全局曝光或增加面数当作默认解法。

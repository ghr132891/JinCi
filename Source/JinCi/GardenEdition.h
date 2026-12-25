#pragma once

#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

// The approach mesh, procedural beds and their reflections use the same edition.
namespace JinCiGarden
{
    // Resolve the variant once on the game thread, before launching any bed jobs.
    struct FVariant
    {
        bool Qingbo=true, Quanting=true, Baiyin=true, Linting=true, Yihe=true, Chengting=true, Taiting=true, Hanfang=true, Qingjie=true, Suhen=true, Taigen=true, Qinglu=true, Qiye=true, Jianbo=true, Lianjing=true, Shuying=true, Cuiyu=true, Yuancui=true, Baigu=true, Yingling=true, Yanying=true, Yuyuan=true, Xili=true, Puying=true, Lanxiu=true, Yunbo=true, Yanbo=true, Qiuzhi=true, Qiuying=true, Liangquan=true, Yeju=true, Quandeng=true, Dilu=true, Xianjing=true, Baixi=true, Xiuzhi=true, Tabo=true, Jinjie=true, Qianjie=true, Huitan=true, Yuanjie=true, Fengsui=true, Taijing=true, Yindeng=true, Fenting=true, Zhijin=true, Yurun=true, Zemai=true, Baijie=true, Tingpu=true, Yingui=true, Shixi=true, Chulan=true, Lianbo=true, Shoulan=true, Gongji=true, Zesui=true, Suijing=true, Qianhen=true, Fenan=true, Xibai=true, Cezhi=true, Genpan=true, Xiye=true, Zhiya=true, Yunbai=true, Xilan=true, Chuiman=true, Wangchi=true, Qingwu=true, Dongbai=true, Qingdai=true, Cenglu=true, Quanyi=true, Chengyan=true, Baishao=true, Rongtai=true, Tingwa=true, Tongqin=true, Xingshao=true, Xingying=true, Anpu=true, Jianye=true, Lianmai=true, Puji=true, Yuyin=true, Shoujing=true, Pusui=true, Suibo=true, Yeying=true, Jiebai=true, Jianshi=true, Taihen=true, Shuihen=true, Yingbo=true, Cengbai=true, Jinglan=true, Wenjin=true, Yanjie=true, Zhuzi=true, Suifeng=true, Yishi=true, Suiying=true, Shuye=true, Gongying=true, Liumo=true, Quming=true, Quying=true, Qutai=true, Yuantai=false, Chengli=true, Chentong=true, Qushi=true, Runpo=true, Shuxing=true, Xingye=true, Yuanxing=true, Luoxing=true, Piaoxing=true, Qucao=true, Yeshao=true, Huilan=true, Xingzhi=true, Yunbian=true, Caifang=true, Fangying=true, Helin=true, Baiyu=true, Baimai=true, Lianxi=true, Puwen=true, Pujing=true, Puqing=true, Lianpan=true, Lianyao=true, Xingmu=false, Yinlin=false, Parallel=true;
        bool Quanbai=true, Nizong=true, Guilian=true, Feimo=true, Tingqiu=true, Huimo=true, Shequ=true, Menbai=true, Toulin=true;
        bool Tingbai=true, Rangbai=true;
        bool Lvbo=true, Yushi=true, Xinglu=true, Luodi=true, Fenshui=true, Zhaojie=true, Yinpu=true, Guosun=true, Langbai=true, LangbaiTrees=true, Mingliang=true, Zhusheng=true, Tingzhen=true, Guiting=true, Tinggen=true, Luochao=true, Linying=true, Chengbo=true, Liangcai=true, Zhongbai=true, Zhuji=true, Chihen=true, Lanlian=true, Xiejie=true, Linglan=true, Yuling=true, Chuishou=true, Lingxi=true, Liangyin=true, Taibai=true, Lingcui=true, Longchu=true, Zhejie=true, Jiechu=true, Jieyi=true, Diaojie=true, Xiyin=true, Wanting=true, Tingzhao=true, Chengjie=true, Jierong=true, Rangzhu=true, Wangshui=true, Jilu=true, Liuhen=true, Beiyin=true, Fengjin=true, Qibo=true, Puxian=true, Qitai=true, Jiejue=true, Quanan=true, Chixi=true, Guihuan=true, Xianbian=true, Jinglang=true, Lianguang=true, Chiwen=true, Baiwan=true, Shuguang=true, Lianqu=true, Tinglu=true, Shilu=true, Baiyi=true, Hanan=true, Shixia=true, Mohui=true, Qupan=true, Taimu=true, Tongxiu=true, Tingyu=true, Xingwan=true, Xinggen=true, Mendao=true, Mencai=true, Dengsha=true, Xianfang=true, Shicong=true, Chijiao=true, Liyuan=true, Yehu=true, Tanwen=true, Tingli=true, Jieyin=true, Dancai=true, Qiming=true, Yingchu=true, Cenci=true, Yingcui=true, Yinchi=true, Quchi=true, Yingqu=true, Huiguang=true, Puting=true, Puze=true, Lushi=true, Taiyin=true, Shuyuan=true, Tingjing=true, Huanwen=true, Xianchu=true, Xianhuan=true, Shuian=true, Puzhao=true, Jielan=true, Chutai=true, Tingguang=true, Lisheng=true, Liying=true, Nanpu=true, Shijue=true, Suimo=true, Shenqing=true, Taixi=true, Nanjian=true, Shushao=true, Tuoliang=true, Lvmu=true, Langyi=true, Chengfang=true, Suigan=true, Genxi=true, Shigu=true, Bailuo=true, Qinggen=true, Qiangyin=true, Nanlan=true, Tingdian=true, Yanan=true, Pingshi=true, Genzuo=true, Tairang=true, Jiaodun=true, Donggen=true, Beidun=true, Beipu=true, Xidun=true, Xiyi=true, Fengzuo=true, Xijue=true, Jiaopu=true, Xiguang=true, Lanxi=true, Nanxi=true, Anbo=true, Bizhu=true, Jiye=true, Rangfeng=true, Shouyan=true, Biwen=true, Shupu=true, Xizhen=true, Zhenye=true, Lianying=true, Liangkou=true;
        FVariant()
        {
#if !UE_BUILD_SHIPPING
            const TCHAR* Cmd=FCommandLine::Get();
            Qingbo=!FParse::Param(Cmd,TEXT("JinCiOldQingbo"));
            Quanting=Qingbo && !FParse::Param(Cmd,TEXT("JinCiOldQuanting"));
            Baiyin=Quanting && !FParse::Param(Cmd,TEXT("JinCiOldBaiyin"));
            Linting=Baiyin && !FParse::Param(Cmd,TEXT("JinCiOldLinting"));
            Yihe=Linting && !FParse::Param(Cmd,TEXT("JinCiOldYihe"));
            Chengting=Yihe && !FParse::Param(Cmd,TEXT("JinCiOldChengting"));
            Taiting=Chengting && !FParse::Param(Cmd,TEXT("JinCiOldTaiting"));
            Hanfang=Taiting && !FParse::Param(Cmd,TEXT("JinCiOldHanfang"));
            Qingjie=Hanfang && !FParse::Param(Cmd,TEXT("JinCiOldQingjie"));
            Suhen=Qingjie && !FParse::Param(Cmd,TEXT("JinCiOldSuhen"));
            Taigen=Suhen && !FParse::Param(Cmd,TEXT("JinCiOldTaigen"));
            Qinglu=Taigen && !FParse::Param(Cmd,TEXT("JinCiOldQinglu"));
            Qiye=Qinglu && !FParse::Param(Cmd,TEXT("JinCiOldQiye"));
            Jianbo=Qiye && !FParse::Param(Cmd,TEXT("JinCiOldJianbo"));
            Lianjing=Jianbo && !FParse::Param(Cmd,TEXT("JinCiOldLianjing"));
            Shuying=Lianjing && !FParse::Param(Cmd,TEXT("JinCiOldShuying"));
            Cuiyu=Shuying && !FParse::Param(Cmd,TEXT("JinCiOldCuiyu"));
            Yuancui=Cuiyu && !FParse::Param(Cmd,TEXT("JinCiOldYuancui"));
            Baigu=Yuancui && !FParse::Param(Cmd,TEXT("JinCiOldBaigu"));
            Yingling=Baigu && !FParse::Param(Cmd,TEXT("JinCiOldYingling"));
            Yanying=Yingling && !FParse::Param(Cmd,TEXT("JinCiOldYanying"));
            Yuyuan=Yanying && !FParse::Param(Cmd,TEXT("JinCiOldYuyuan"));
            Xili=Yuyuan && !FParse::Param(Cmd,TEXT("JinCiOldXili"));
            Puying=Xili && !FParse::Param(Cmd,TEXT("JinCiOldPuying"));
            Lanxiu=Puying && !FParse::Param(Cmd,TEXT("JinCiOldLanxiu"));
            Yunbo=Lanxiu && !FParse::Param(Cmd,TEXT("JinCiOldYunbo"));
            Yanbo=Yunbo && !FParse::Param(Cmd,TEXT("JinCiOldYanbo"));
            Qiuzhi=Yanbo && !FParse::Param(Cmd,TEXT("JinCiOldQiuzhi"));
            Qiuying=Qiuzhi && !FParse::Param(Cmd,TEXT("JinCiOldQiuying"));
            Liangquan=Qiuying && !FParse::Param(Cmd,TEXT("JinCiOldLiangquan"));
            Yeju=Liangquan && !FParse::Param(Cmd,TEXT("JinCiOldYeju"));
            Quandeng=Yeju && !FParse::Param(Cmd,TEXT("JinCiOldQuandeng"));
            Dilu=Quandeng && !FParse::Param(Cmd,TEXT("JinCiOldDilu"));
            Xianjing=Dilu && !FParse::Param(Cmd,TEXT("JinCiOldXianjing"));
            Baixi=Xianjing && !FParse::Param(Cmd,TEXT("JinCiOldBaixi"));
            Xiuzhi=Baixi && !FParse::Param(Cmd,TEXT("JinCiOldXiuzhi"));
            Tabo=Xiuzhi && !FParse::Param(Cmd,TEXT("JinCiOldTabo"));
            Jinjie=Tabo && !FParse::Param(Cmd,TEXT("JinCiOldJinjie"));
            Qianjie=Jinjie && !FParse::Param(Cmd,TEXT("JinCiOldQianjie"));
            Huitan=Qianjie && !FParse::Param(Cmd,TEXT("JinCiOldHuitan"));
            Yuanjie=Huitan && !FParse::Param(Cmd,TEXT("JinCiOldYuanjie"));
            Fengsui=Yuanjie && !FParse::Param(Cmd,TEXT("JinCiOldFengsui"));
            Taijing=Fengsui && !FParse::Param(Cmd,TEXT("JinCiOldTaijing"));
            Yindeng=Taijing && !FParse::Param(Cmd,TEXT("JinCiOldYindeng"));
            Fenting=Yindeng && !FParse::Param(Cmd,TEXT("JinCiOldFenting"));
            Zhijin=Fenting && !FParse::Param(Cmd,TEXT("JinCiOldZhijin"));
            Yurun=Zhijin && !FParse::Param(Cmd,TEXT("JinCiOldYurun"));
            Zemai=Yurun && !FParse::Param(Cmd,TEXT("JinCiOldZemai"));
            Baijie=Zemai && !FParse::Param(Cmd,TEXT("JinCiOldBaijie"));
            Tingpu=Baijie && !FParse::Param(Cmd,TEXT("JinCiOldTingpu"));
            Yingui=Tingpu && !FParse::Param(Cmd,TEXT("JinCiOldYingui"));
            Shixi=Yingui && !FParse::Param(Cmd,TEXT("JinCiOldShixi"));
            Chulan=Shixi && !FParse::Param(Cmd,TEXT("JinCiOldChulan"));
            Lianbo=Chulan && !FParse::Param(Cmd,TEXT("JinCiOldLianbo"));
            Shoulan=Lianbo && !FParse::Param(Cmd,TEXT("JinCiOldShoulan"));
            Gongji=Shoulan && !FParse::Param(Cmd,TEXT("JinCiOldGongji"));
            Zesui=Gongji && !FParse::Param(Cmd,TEXT("JinCiOldZesui"));
            Suijing=Zesui && !FParse::Param(Cmd,TEXT("JinCiOldSuijing"));
            Qianhen=Suijing && !FParse::Param(Cmd,TEXT("JinCiOldQianhen"));
            Fenan=Qianhen && !FParse::Param(Cmd,TEXT("JinCiOldFenan"));
            Xibai=Fenan && !FParse::Param(Cmd,TEXT("JinCiOldXibai"));
            Cezhi=Xibai && !FParse::Param(Cmd,TEXT("JinCiOldCezhi"));
            Genpan=Cezhi && !FParse::Param(Cmd,TEXT("JinCiOldGenpan"));
            Xiye=Genpan && !FParse::Param(Cmd,TEXT("JinCiOldXiye"));
            Zhiya=Xiye && !FParse::Param(Cmd,TEXT("JinCiOldZhiya"));
            Yunbai=Zhiya && !FParse::Param(Cmd,TEXT("JinCiOldYunbai"));
            Xilan=Yunbai && !FParse::Param(Cmd,TEXT("JinCiOldXilan"));
            Chuiman=Xilan && !FParse::Param(Cmd,TEXT("JinCiOldChuiman"));
            Wangchi=Chuiman && !FParse::Param(Cmd,TEXT("JinCiOldWangchi"));
            Qingwu=Wangchi && !FParse::Param(Cmd,TEXT("JinCiOldQingwu"));
            Dongbai=Qingwu && !FParse::Param(Cmd,TEXT("JinCiOldDongbai"));
            Qingdai=Dongbai && !FParse::Param(Cmd,TEXT("JinCiOldQingdai"));
            Cenglu=Qingdai && !FParse::Param(Cmd,TEXT("JinCiOldCenglu"));
            Quanyi=Cenglu && !FParse::Param(Cmd,TEXT("JinCiOldQuanyi"));
            Chengyan=Quanyi && !FParse::Param(Cmd,TEXT("JinCiOldChengyan"));
            Baishao=Chengyan && !FParse::Param(Cmd,TEXT("JinCiOldBaishao"));
            Rongtai=Baishao && !FParse::Param(Cmd,TEXT("JinCiOldRongtai"));
            Tingwa=Rongtai && !FParse::Param(Cmd,TEXT("JinCiOldTingwa"));
            Tongqin=Tingwa && !FParse::Param(Cmd,TEXT("JinCiOldTongqin"));
            Tingqiu=Tongqin && !FParse::Param(Cmd,TEXT("JinCiOldTingqiu"));
            Xingshao=Tongqin && !FParse::Param(Cmd,TEXT("JinCiOldXingshao"));
            Xingying=Xingshao && !FParse::Param(Cmd,TEXT("JinCiOldXingying"));
            Anpu=Xingying && !FParse::Param(Cmd,TEXT("JinCiOldAnpu"));
            Xingmu=Anpu && !FParse::Param(Cmd,TEXT("JinCiOldXingmu")) &&
                (FParse::Param(Cmd,TEXT("JinCiXingmu")) || FParse::Param(Cmd,TEXT("JinCiXingmuPair")));
            // The array experiment compares the original untrimmed cards.
            Jianye=Anpu && !Xingmu && !FParse::Param(Cmd,TEXT("JinCiOldJianye"));
            Lianmai=Jianye && !FParse::Param(Cmd,TEXT("JinCiOldLianmai"));
            Puji=Lianmai && !FParse::Param(Cmd,TEXT("JinCiOldPuji"));
            Yuyin=Puji && !FParse::Param(Cmd,TEXT("JinCiOldYuyin"));
            Shoujing=Yuyin && !FParse::Param(Cmd,TEXT("JinCiOldShoujing"));
            Pusui=Shoujing && !FParse::Param(Cmd,TEXT("JinCiOldPusui"));
            Suibo=Pusui && !FParse::Param(Cmd,TEXT("JinCiOldSuibo"));
            Yeying=Suibo && !FParse::Param(Cmd,TEXT("JinCiOldYeying"));
            Jiebai=Yeying && !FParse::Param(Cmd,TEXT("JinCiOldJiebai"));
            Jianshi=Jiebai && !FParse::Param(Cmd,TEXT("JinCiOldJianshi"));
            Taihen=Jianshi && !FParse::Param(Cmd,TEXT("JinCiOldTaihen"));
            Shuihen=Taihen && !FParse::Param(Cmd,TEXT("JinCiOldShuihen"));
            Yingbo=Shuihen && !FParse::Param(Cmd,TEXT("JinCiOldYingbo"));
            // Keep the original two tiles in normal play. The split saved
            // triangles but did not consistently improve frame times.
            Yinlin=Dongbai && !FParse::Param(Cmd,TEXT("JinCiOldYinlin")) &&
                   (FParse::Param(Cmd,TEXT("JinCiYinlin")) || FParse::Param(Cmd,TEXT("JinCiYinlinPair")) ||
                    FParse::Param(Cmd,TEXT("JinCiYinlinStudy")));
            Cengbai=Yingbo && !Yinlin && !FParse::Param(Cmd,TEXT("JinCiOldCengbai"));
            Jinglan=Yingbo && !FParse::Param(Cmd,TEXT("JinCiOldJinglan"));
            Wenjin=Jinglan && !FParse::Param(Cmd,TEXT("JinCiOldWenjin"));
            Yanjie=Wenjin && !FParse::Param(Cmd,TEXT("JinCiOldYanjie"));
            Zhuzi=Yanjie && !FParse::Param(Cmd,TEXT("JinCiOldZhuzi"));
            Suifeng=Zhuzi && !FParse::Param(Cmd,TEXT("JinCiOldSuifeng"));
            Yishi=Suifeng && !FParse::Param(Cmd,TEXT("JinCiOldYishi"));
            Suiying=Yishi && !FParse::Param(Cmd,TEXT("JinCiOldSuiying"));
            Shuye=Suiying && !FParse::Param(Cmd,TEXT("JinCiOldShuye"));
            Gongying=Shuye && !FParse::Param(Cmd,TEXT("JinCiOldGongying"));
            Liumo=Gongying && !FParse::Param(Cmd,TEXT("JinCiOldLiumo"));
            Quming=Liumo && !FParse::Param(Cmd,TEXT("JinCiOldQuming"));
            Huimo=Quming && !FParse::Param(Cmd,TEXT("JinCiOldHuimo"));
            Quying=Quming && !FParse::Param(Cmd,TEXT("JinCiOldQuying"));
            Qutai=Quying && !FParse::Param(Cmd,TEXT("JinCiOldQutai"));
            Chengli=Qutai && !FParse::Param(Cmd,TEXT("JinCiOldChengli"));
            Chentong=Chengli && !FParse::Param(Cmd,TEXT("JinCiOldChentong"));
            Qushi=Chentong && !FParse::Param(Cmd,TEXT("JinCiOldQushi"));
            Runpo=Qushi && !FParse::Param(Cmd,TEXT("JinCiOldRunpo"));
            Shuxing=Runpo && !FParse::Param(Cmd,TEXT("JinCiOldShuxing"));
            Xingye=Shuxing && !FParse::Param(Cmd,TEXT("JinCiOldXingye"));
            Yuanxing=Xingye && !FParse::Param(Cmd,TEXT("JinCiOldYuanxing"));
            Luoxing=Yuanxing && !FParse::Param(Cmd,TEXT("JinCiOldLuoxing"));
            Piaoxing=Luoxing && !FParse::Param(Cmd,TEXT("JinCiOldPiaoxing"));
            // Keep the full ground batch by default. Section pairs regressed the Mac west-bank benchmark.
            Yuantai=Qutai && FParse::Param(Cmd,TEXT("JinCiYuantai")) && !FParse::Param(Cmd,TEXT("JinCiOldYuantai"));
            Qucao=Piaoxing && !Yuantai && !FParse::Param(Cmd,TEXT("JinCiOldQucao"));
            Yeshao=Qucao && !FParse::Param(Cmd,TEXT("JinCiOldYeshao"));
            Huilan=Yeshao && !FParse::Param(Cmd,TEXT("JinCiOldHuilan"));
            Shequ=Huilan && !FParse::Param(Cmd,TEXT("JinCiOldShequ"));
            Lvbo=Shequ && !FParse::Param(Cmd,TEXT("JinCiOldLvbo"));
            Yushi=Lvbo && !FParse::Param(Cmd,TEXT("JinCiOldYushi"));
            Xinglu=Tingqiu && Luoxing && !FParse::Param(Cmd,TEXT("JinCiOldXinglu"));
            Luodi=Xinglu && !FParse::Param(Cmd,TEXT("JinCiOldLuodi"));
            Xingzhi=Huilan && !FParse::Param(Cmd,TEXT("JinCiOldXingzhi"));
            Yunbian=Xingzhi && !FParse::Param(Cmd,TEXT("JinCiOldYunbian"));
            Caifang=Yunbian && !FParse::Param(Cmd,TEXT("JinCiOldCaifang"));
            Fangying=Caifang && !FParse::Param(Cmd,TEXT("JinCiOldFangying"));
            Helin=Fangying && !FParse::Param(Cmd,TEXT("JinCiOldHelin"));
            Baiyu=Helin && !FParse::Param(Cmd,TEXT("JinCiOldBaiyu"));
            Baimai=Baiyu && !FParse::Param(Cmd,TEXT("JinCiOldBaimai"));
            Lianxi=Baimai && !FParse::Param(Cmd,TEXT("JinCiOldLianxi"));
            Puwen=Lianxi && !FParse::Param(Cmd,TEXT("JinCiOldPuwen"));
            Pujing=Puwen && !FParse::Param(Cmd,TEXT("JinCiOldPujing"));
            Puqing=Pujing && !FParse::Param(Cmd,TEXT("JinCiOldPuqing"));
            Lianpan=Puqing && !FParse::Param(Cmd,TEXT("JinCiOldLianpan"));
            Lianyao=Lianpan && !FParse::Param(Cmd,TEXT("JinCiOldLianyao"));
            Feimo=Huitan && !FParse::Param(Cmd,TEXT("JinCiOldFeimo"));
            Fenshui=Feimo && !FParse::Param(Cmd,TEXT("JinCiOldFenshui"));
            Zhaojie=Yingbo && Fenshui && !FParse::Param(Cmd,TEXT("JinCiOldZhaojie"));
            Yinpu=Zhaojie && Cengbai && Yeju && Qingdai && !FParse::Param(Cmd,TEXT("JinCiOldYinpu"));
            Guosun=Yinpu && Fengsui && !FParse::Param(Cmd,TEXT("JinCiOldGuosun"));
            Langbai=Guosun && Cezhi && !FParse::Param(Cmd,TEXT("JinCiOldLangbai"));
            LangbaiTrees=Langbai && !FParse::Param(Cmd,TEXT("JinCiOldLangbaiTrees")) &&
                !FParse::Param(Cmd,TEXT("JinCiWestPair"));
            Mingliang=Langbai && !FParse::Param(Cmd,TEXT("JinCiOldMingliang"));
            Zhusheng=Mingliang && !FParse::Param(Cmd,TEXT("JinCiOldZhusheng"));
            Tingzhen=Zhusheng && !FParse::Param(Cmd,TEXT("JinCiOldTingzhen"));
            Guiting=Tingzhen && !FParse::Param(Cmd,TEXT("JinCiOldGuiting"));
            Tinggen=Guiting && !FParse::Param(Cmd,TEXT("JinCiOldTinggen"));
            Luochao=Tinggen && !FParse::Param(Cmd,TEXT("JinCiOldLuochao"));
            Linying=Luochao && !FParse::Param(Cmd,TEXT("JinCiOldLinying"));
            Chengbo=Linying && !FParse::Param(Cmd,TEXT("JinCiOldChengbo"));
            Liangcai=Chengbo && !FParse::Param(Cmd,TEXT("JinCiOldLiangcai"));
            Zhongbai=Liangcai && !FParse::Param(Cmd,TEXT("JinCiOldZhongbai"));
            Zhuji=Zhongbai && !FParse::Param(Cmd,TEXT("JinCiOldZhuji"));
            Chihen=Zhuji && !FParse::Param(Cmd,TEXT("JinCiOldChihen"));
            Lanlian=Chihen && !FParse::Param(Cmd,TEXT("JinCiOldLanlian"));
            Xiejie=Lanlian && Yindeng && !FParse::Param(Cmd,TEXT("JinCiOldXiejie"));
            Linglan=Xiejie && !FParse::Param(Cmd,TEXT("JinCiOldLinglan"));
            Yuling=Linglan && !FParse::Param(Cmd,TEXT("JinCiOldYuling"));
            Chuishou=Yuling && !FParse::Param(Cmd,TEXT("JinCiOldChuishou"));
            Lingxi=Chuishou && !FParse::Param(Cmd,TEXT("JinCiOldLingxi"));
            Liangyin=Lingxi && !FParse::Param(Cmd,TEXT("JinCiOldLiangyin"));
            Taibai=Liangyin && !FParse::Param(Cmd,TEXT("JinCiOldTaibai"));
            Lingcui=Taibai && !FParse::Param(Cmd,TEXT("JinCiOldLingcui"));
            Longchu=Lingcui && !FParse::Param(Cmd,TEXT("JinCiOldLongchu"));
            Zhejie=Longchu && !FParse::Param(Cmd,TEXT("JinCiOldZhejie"));
            Jiechu=Zhejie && !FParse::Param(Cmd,TEXT("JinCiOldJiechu"));
            Jieyi=Jiechu && !FParse::Param(Cmd,TEXT("JinCiOldJieyi"));
            Diaojie=Jieyi && !FParse::Param(Cmd,TEXT("JinCiOldDiaojie"));
            Xiyin=Diaojie && Taijing && Yinpu && !FParse::Param(Cmd,TEXT("JinCiOldXiyin"));
            Wanting=Xiyin && !FParse::Param(Cmd,TEXT("JinCiOldWanting"));
            Tingzhao=Wanting && Yingbo && !FParse::Param(Cmd,TEXT("JinCiOldTingzhao"));
            Chengjie=Tingzhao && !FParse::Param(Cmd,TEXT("JinCiOldChengjie"));
            Jierong=Chengjie && !FParse::Param(Cmd,TEXT("JinCiOldJierong"));
            Rangzhu=Jierong && !FParse::Param(Cmd,TEXT("JinCiOldRangzhu"));
            Wangshui=Rangzhu && !FParse::Param(Cmd,TEXT("JinCiOldWangshui"));
            Jilu=Wangshui && !FParse::Param(Cmd,TEXT("JinCiOldJilu"));
            Liuhen=Jilu && !FParse::Param(Cmd,TEXT("JinCiOldLiuhen"));
            Beiyin=Liuhen && !FParse::Param(Cmd,TEXT("JinCiOldBeiyin"));
            Fengjin=Beiyin && !FParse::Param(Cmd,TEXT("JinCiOldFengjin"));
            Qibo=Fengjin && !FParse::Param(Cmd,TEXT("JinCiOldQibo"));
            Puxian=Qibo && !FParse::Param(Cmd,TEXT("JinCiOldPuxian"));
            Qitai=Puxian && !FParse::Param(Cmd,TEXT("JinCiOldQitai"));
            Jiejue=Qitai && !FParse::Param(Cmd,TEXT("JinCiOldJiejue"));
            Quanan=Liangquan && Jiejue && !FParse::Param(Cmd,TEXT("JinCiOldQuanan"));
            Guilian=Zhijin && Yurun && !FParse::Param(Cmd,TEXT("JinCiOldGuilian"));
            Nizong=Gongying && !FParse::Param(Cmd,TEXT("JinCiOldNizong"));
            Quanbai=Lianyao && !FParse::Param(Cmd,TEXT("JinCiOldQuanbai"));
            Menbai=Quanbai && !FParse::Param(Cmd,TEXT("JinCiOldMenbai"));
            Toulin=Menbai && !FParse::Param(Cmd,TEXT("JinCiOldToulin"));
            Tingbai=Toulin && !FParse::Param(Cmd,TEXT("JinCiOldTingbai"));
            Rangbai=Tingbai && !FParse::Param(Cmd,TEXT("JinCiOldRangbai"));
            Chixi=Quanan && Rangbai && !FParse::Param(Cmd,TEXT("JinCiOldChixi"));
            Guihuan=Chixi && !FParse::Param(Cmd,TEXT("JinCiOldGuihuan"));
            Xianbian=Guihuan && Yunbian && Fangying && !FParse::Param(Cmd,TEXT("JinCiOldXianbian"));
            Jinglang=Xianbian && !FParse::Param(Cmd,TEXT("JinCiOldJinglang"));
            Lianguang=Jinglang && Suiying && !FParse::Param(Cmd,TEXT("JinCiOldLianguang"));
            Chiwen=Lianguang && Qiuying && !FParse::Param(Cmd,TEXT("JinCiOldChiwen"));
            Baiwan=Chiwen && !FParse::Param(Cmd,TEXT("JinCiOldBaiwan"));
            Shuguang=Baiwan && !FParse::Param(Cmd,TEXT("JinCiOldShuguang"));
            Lianqu=Shuguang && !FParse::Param(Cmd,TEXT("JinCiOldLianqu"));
            Tinglu=Lianqu && !FParse::Param(Cmd,TEXT("JinCiOldTinglu"));
            Shilu=Tinglu && !FParse::Param(Cmd,TEXT("JinCiOldShilu"));
            Baiyi=Shilu && !FParse::Param(Cmd,TEXT("JinCiOldBaiyi"));
            Hanan=Baiyi && !FParse::Param(Cmd,TEXT("JinCiOldHanan"));
            Shixia=Hanan && !FParse::Param(Cmd,TEXT("JinCiOldShixia"));
            Mohui=Shixia && !FParse::Param(Cmd,TEXT("JinCiOldMohui"));
            Qupan=Mohui && !FParse::Param(Cmd,TEXT("JinCiOldQupan"));
            Taimu=Qupan && !FParse::Param(Cmd,TEXT("JinCiOldTaimu"));
            Tongxiu=Taimu && !FParse::Param(Cmd,TEXT("JinCiOldTongxiu"));
            Tingyu=Tongxiu && !FParse::Param(Cmd,TEXT("JinCiOldTingyu"));
            Xingwan=Tingyu && !FParse::Param(Cmd,TEXT("JinCiOldXingwan"));
            Xinggen=Xingwan && !FParse::Param(Cmd,TEXT("JinCiOldXinggen"));
            Mendao=Xinggen && !FParse::Param(Cmd,TEXT("JinCiOldMendao"));
            Mencai=Mendao && !FParse::Param(Cmd,TEXT("JinCiOldMencai"));
            Dengsha=Mencai && !FParse::Param(Cmd,TEXT("JinCiOldDengsha"));
            Xianfang=Dengsha && !FParse::Param(Cmd,TEXT("JinCiOldXianfang"));
            Shicong=Xianfang && !FParse::Param(Cmd,TEXT("JinCiOldShicong"));
            Chijiao=Shicong && !FParse::Param(Cmd,TEXT("JinCiOldChijiao"));
            Liyuan=Chijiao && !FParse::Param(Cmd,TEXT("JinCiOldLiyuan"));
            Yehu=Liyuan && !FParse::Param(Cmd,TEXT("JinCiOldYehu"));
            Tanwen=Yehu && !FParse::Param(Cmd,TEXT("JinCiOldTanwen"));
            Tingli=Tanwen && !FParse::Param(Cmd,TEXT("JinCiOldTingli"));
            Jieyin=Tingli && !FParse::Param(Cmd,TEXT("JinCiOldJieyin"));
            Dancai=Jieyin && !FParse::Param(Cmd,TEXT("JinCiOldDancai"));
            Qiming=Dancai && !FParse::Param(Cmd,TEXT("JinCiOldQiming"));
            Yingchu=Qiming && !FParse::Param(Cmd,TEXT("JinCiOldYingchu"));
            Cenci=Yingchu && !FParse::Param(Cmd,TEXT("JinCiOldCenci"));
            Yingcui=Cenci && !FParse::Param(Cmd,TEXT("JinCiOldYingcui"));
            Yinchi=Yingcui && !FParse::Param(Cmd,TEXT("JinCiOldYinchi"));
            Quchi=Yinchi && !FParse::Param(Cmd,TEXT("JinCiOldQuchi"));
            Yingqu=Quchi && !FParse::Param(Cmd,TEXT("JinCiOldYingqu"));
            Huiguang=Yingqu && !FParse::Param(Cmd,TEXT("JinCiOldHuiguang"));
            Puting=Huiguang && !FParse::Param(Cmd,TEXT("JinCiOldPuting"));
            Puze=Puting && !FParse::Param(Cmd,TEXT("JinCiOldPuze"));
            Lushi=Puze && !FParse::Param(Cmd,TEXT("JinCiOldLushi"));
            Taiyin=Lushi && !FParse::Param(Cmd,TEXT("JinCiOldTaiyin"));
            Shuyuan=Taiyin && !FParse::Param(Cmd,TEXT("JinCiOldShuyuan"));
            Tingjing=Shuyuan && !FParse::Param(Cmd,TEXT("JinCiOldTingjing"));
            Huanwen=Tingjing && !FParse::Param(Cmd,TEXT("JinCiOldHuanwen"));
            Xianchu=Huanwen && !FParse::Param(Cmd,TEXT("JinCiOldXianchu"));
            Xianhuan=Xianchu && !FParse::Param(Cmd,TEXT("JinCiOldXianhuan"));
            Shuian=Xianhuan && !FParse::Param(Cmd,TEXT("JinCiOldShuian"));
            Puzhao=Shuian && !FParse::Param(Cmd,TEXT("JinCiOldPuzhao"));
            Jielan=Puzhao && !FParse::Param(Cmd,TEXT("JinCiOldJielan"));
            Chutai=Jielan && !FParse::Param(Cmd,TEXT("JinCiOldChutai"));
            Tingguang=Chutai && !FParse::Param(Cmd,TEXT("JinCiOldTingguang"));
            Lisheng=Tingguang && !FParse::Param(Cmd,TEXT("JinCiOldLisheng"));
            Liying=Lisheng && !FParse::Param(Cmd,TEXT("JinCiOldLiying"));
            Nanpu=Liying && !FParse::Param(Cmd,TEXT("JinCiOldNanpu"));
            Shijue=Nanpu && !FParse::Param(Cmd,TEXT("JinCiOldShijue"));
            Suimo=Shijue && !FParse::Param(Cmd,TEXT("JinCiOldSuimo"));
            Shenqing=Suimo && !FParse::Param(Cmd,TEXT("JinCiOldShenqing"));
            Taixi=Shenqing && !FParse::Param(Cmd,TEXT("JinCiOldTaixi"));
            Nanjian=Taixi && !FParse::Param(Cmd,TEXT("JinCiOldNanjian"));
            Shushao=Nanjian && !FParse::Param(Cmd,TEXT("JinCiOldShushao"));
            Tuoliang=Shushao && !FParse::Param(Cmd,TEXT("JinCiOldTuoliang"));
            Lvmu=Tuoliang && !FParse::Param(Cmd,TEXT("JinCiOldLvmu"));
            Langyi=Lvmu && !FParse::Param(Cmd,TEXT("JinCiOldLangyi"));
            Chengfang=Langyi && !FParse::Param(Cmd,TEXT("JinCiOldChengfang"));
            Suigan=Chengfang && !FParse::Param(Cmd,TEXT("JinCiOldSuigan"));
            Genxi=Suigan && !FParse::Param(Cmd,TEXT("JinCiOldGenxi"));
            Shigu=Genxi && !FParse::Param(Cmd,TEXT("JinCiOldShigu"));
            Bailuo=Shigu && !FParse::Param(Cmd,TEXT("JinCiOldBailuo"));
            Qinggen=Bailuo && !FParse::Param(Cmd,TEXT("JinCiOldQinggen"));
            Qiangyin=Qinggen && !FParse::Param(Cmd,TEXT("JinCiOldQiangyin"));
            Nanlan=Qiangyin && !FParse::Param(Cmd,TEXT("JinCiOldNanlan"));
            Tingdian=Nanlan && !FParse::Param(Cmd,TEXT("JinCiOldTingdian"));
            Yanan=Tingdian && !FParse::Param(Cmd,TEXT("JinCiOldYanan"));
            Pingshi=Yanan && !FParse::Param(Cmd,TEXT("JinCiOldPingshi"));
            Genzuo=Pingshi && !FParse::Param(Cmd,TEXT("JinCiOldGenzuo"));
            Tairang=Genzuo && !FParse::Param(Cmd,TEXT("JinCiOldTairang"));
            Jiaodun=Tairang && !FParse::Param(Cmd,TEXT("JinCiOldJiaodun"));
            Donggen=Jiaodun && !FParse::Param(Cmd,TEXT("JinCiOldDonggen"));
            Beidun=Donggen && !FParse::Param(Cmd,TEXT("JinCiOldBeidun"));
            Beipu=Beidun && !FParse::Param(Cmd,TEXT("JinCiOldBeipu"));
            Xidun=Beipu && !FParse::Param(Cmd,TEXT("JinCiOldXidun"));
            Xiyi=Xidun && !FParse::Param(Cmd,TEXT("JinCiOldXiyi"));
            Fengzuo=Xiyi && !FParse::Param(Cmd,TEXT("JinCiOldFengzuo"));
            Xijue=Fengzuo && !FParse::Param(Cmd,TEXT("JinCiOldXijue"));
            Jiaopu=Xijue && !FParse::Param(Cmd,TEXT("JinCiOldJiaopu"));
            Xiguang=Jiaopu && !FParse::Param(Cmd,TEXT("JinCiOldXiguang"));
            Lanxi=Xiguang && !FParse::Param(Cmd,TEXT("JinCiOldLanxi"));
            Nanxi=Lanxi && !FParse::Param(Cmd,TEXT("JinCiOldNanxi"));
            Anbo=Nanxi && !FParse::Param(Cmd,TEXT("JinCiOldAnbo"));
            Bizhu=Anbo && !FParse::Param(Cmd,TEXT("JinCiOldBizhu"));
            Jiye=Bizhu && !FParse::Param(Cmd,TEXT("JinCiOldJiye"));
            Rangfeng=Jiye && !FParse::Param(Cmd,TEXT("JinCiOldRangfeng"));
            Shouyan=Rangfeng && !FParse::Param(Cmd,TEXT("JinCiOldShouyan"));
            Biwen=Shouyan && !FParse::Param(Cmd,TEXT("JinCiOldBiwen"));
            Shupu=Biwen && !FParse::Param(Cmd,TEXT("JinCiOldShupu"));
            Xizhen=Shupu && !FParse::Param(Cmd,TEXT("JinCiOldXizhen"));
            Zhenye=Xizhen && !FParse::Param(Cmd,TEXT("JinCiOldZhenye"));
            Lianying=Zhenye && !FParse::Param(Cmd,TEXT("JinCiOldLianying"));
            Liangkou=Lianying && !FParse::Param(Cmd,TEXT("JinCiOldLiangkou"));
            Parallel=Quanting && !FParse::Param(Cmd,TEXT("JinCiSerialBeds"));
#endif
        }
    };

    inline const FVariant& Variant()
    {
        static const FVariant Selected;
        return Selected;
    }

    inline const TCHAR* RoadPath()
    {
        return Variant().Lushi ? TEXT("/Game/Lushi/M_LushiRoad.M_LushiRoad") :
            TEXT("/Game/Qingjie/M_QingjieRoad.M_QingjieRoad");
    }
}

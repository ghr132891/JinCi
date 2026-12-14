#include "Court.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "LotusStage.h"
#include "SanctumHall.h"
#include "AltarView.h"

using namespace JinCi;

void ACourtHUD::DrawEncounter(const ACourtRunner& R,float S,float W,float H)
{
    const FLinearColor Ink(.006,.019,.024,.9),Gold(.99,.68,.24),Paper(.98,.95,.82),
        Jade(.16,.89,.72),Red(1,.29,.16),Faint(.64,.74,.72),Track(.08,.14,.14);
    auto Box=[&](float X,float Y,float Width,float Height,FLinearColor Color)
    {
        DrawRect(Color,X*S,Y*S,Width*S,Height*S);
    };
    auto Text=[&](const FString& SourceText,float X,float Y,FLinearColor Color,float Scale=1.12f,bool Center=true)
    {
        const FString Str=R.Pad.UsingPad ? R.Pad.Hint(SourceText,true) : SourceText;
        float TW=0,TH=0;
        if (Center) GetTextSize(Str,TW,TH,GEngine->GetMediumFont(),S*Scale);
        DrawText(Str,Color,X*S-TW*.5f,Y*S,GEngine->GetMediumFont(),Scale*S);
    };
    auto Gauge=[&](float X,float Y,float Width,float Percent,FLinearColor C)
    {
        Box(X,Y,Width,6,Track);
        Box(X,Y,Width*FMath::Clamp(Percent,0.f,1.f),6,C);
    };
    const auto& B=R.Boss;
    const auto& P=R.Spirit;
    const float Mid=W*.5f;
    const bool Wedge=(B.Available&Sanctum::Wedge)!=0,Pillar=(B.Available&Sanctum::Pillar)!=0;
    if (B.State==SanctumState::Finale)
    {
        Box(0,0,W,54,Ink);
        Box(0,H-99,W,99,Ink);
        const TCHAR* Lines[]={TEXT("未借外力，莲心自明"),TEXT("铜楔止浊，清波复流"),
            TEXT("龙柱破障，清泉再涌"),TEXT("铜楔止浊，龙柱开莲")};
        Text(R.Boss.ReplayOnly ? TEXT("回 望    ·    晋 水 归 清") : TEXT("晋 水 归 清"),Mid,11,Gold,1.54f);
        if (B.EndingTime>=7 && R.Intro.Epilogue(true))
            Text(TEXT("渠尺上的两条墨线只剩一条。那个「归」字也跟着散了。"),Mid,H-80,Paper,1.27f);
        else Text(Lines[B.Outcome],Mid,H-80,Paper,1.48f);
        Text(R.SaveFailed ? TEXT("结局未能保存，正在重试") : TEXT("空格    跳过回望"),Mid,H-40,R.SaveFailed ? Red : Faint);
        return;
    }
    if (B.State==SanctumState::Confirm || B.State==SanctumState::Defeat || R.AskExit)
    {
        const bool Retry=B.State==SanctumState::Defeat;
        const float Y=H-250;
        Box(Mid-380,Y,760,222,Ink);
        Box(Mid-380,Y,760,3,Gold);
        Text(R.AskExit ? TEXT("离 开 圣 母 殿") : Retry ? TEXT("潮 声 未 息") :
            B.ReplayOnly ? TEXT("独 立 重 演    ·    邑 姜 之 影") : TEXT("圣 母 殿    ·    邑 姜 之 影"),Mid,Y+15,Gold,1.64f);
        Text(Wedge ? TEXT("Q   镇水铜楔   /   可净水") : TEXT("铜楔未取得   /   听水潭"),Mid-173,Y+63,Wedge ? Jade : Faint,1.22f);
        Text(Pillar ? TEXT("G   盘龙柱   /   可破甲") : TEXT("龙柱未布置   /   三层梁廊"),Mid+173,Y+63,Pillar ? Jade : Faint,1.22f);
        Text(R.AskExit ? TEXT("本次交锋将重置，已完成的探索和支线准备保留。") :
            B.ReplayOnly ? TEXT("沿用首次挑战时的行装，重演结果不改变原旅程。") :
            TEXT("两项准备都可以跳过。双环合拢时回响，莲瓣张开后施印。"),Mid,Y+103,Paper,1.16f);
        Text(R.AskExit ? TEXT("E    确认离开           R    继续挑战") :
            Retry ? TEXT("E    再战           R    返回殿前") : TEXT("E    开始挑战           R    返回殿前"),Mid,Y+163,Gold,1.32f);
    }
    else if (B.State==SanctumState::Change)
    {
        Box(Mid-282,H-163,564,120,Ink);
        Text(TEXT("第 二 潮    ·    左 右 易 位"),Mid,H-149,Gold,1.53f);
        Text(B.Broken ? TEXT("莲座已破甲，循青环登高避浪") : TEXT("高台交替被淹，循青环登高避浪"),Mid,H-106,Paper,1.16f);
        Text(TEXT("空格    跳过"),Mid,H-74,Faint);
    }
    else
    {
        const auto At=R.GetActorLocation()-Lotus::Center;
        const int Side=ASanctumHall::Side(At.X,At.Y);
        const bool Safe=Side && (!B.SafeSide() || B.SafeSide()==Side);
        const bool Reach=At.Size2D()<=Sanctum::Reach;
        Box(24,24,290,108,Ink);
        Box(24,24,3,108,Gold);
        Text(TEXT("行 泉 使   沈 汀"),45,35,Gold,1.24f,false);
        Text(FString::Printf(TEXT("泉囊   %d"),P.Drinks),240,38,Paper,1.05f);
        Text(TEXT("生命"),44,68,Paper,1.08f,false);
        Text(TEXT("气力"),44,96,Paper,1.08f,false);
        Gauge(92,76,155,P.Life/100.f,Red);
        Gauge(92,104,155,P.Breath/100.f,Jade);
        Text(FString::FromInt(P.Life),277,66,Paper);
        Text(FString::FromInt(int(P.Breath)),277,94,Paper);
        // Keep the crown and eyes below a shallower status strip. Spare
        // text goes beside the action, clear of the hands and the centre.
        const bool Tall=AltarView::Original();
        const bool Warn=B.Time<2 || (B.Time>=6 && B.Time<8);
        const FString Tide=B.Time<2 ? FString::Printf(TEXT("双环    %.1f 秒"),2-B.Time) :
            B.Time<6 ? (B.Open() ? TEXT("莲座已开") : TEXT("莲瓣合拢")) :
            B.Time<8 ? FString::Printf(TEXT("浪至    %.1f 秒"),8-B.Time) : B.Time<10 ? TEXT("潮顶") : TEXT("退潮");
        const FString Shell=B.Broken ? TEXT("已破甲") : B.Window>0 ?
            FString::Printf(TEXT("开甲  %.1f 秒"),B.Window) : FString::Printf(TEXT("自开  %d / 2"),B.Missed);
        const FString Name=FString::Printf(TEXT("邑 姜 之 影      /      第 %s 潮      %d"),B.Phase==1 ? TEXT("一") : TEXT("二"),B.Mist);
        const FString Condition=Tide+TEXT("      ·      ")+Shell+(R.Locked==13 ? TEXT("    /    已锁定") : TEXT(""));
        if (AltarView::Zhaoying())
        {
            // Keep a clear centre line over the crown at the side landing.
            // The left and right panels end 314 units from the screen edge.
            Box(Mid-304,9,608,45,Ink);
            Text(Name,Mid-149,13,Gold,1.10f);
            Box(Mid-4,17,1,15,Track);
            Text(Condition,Mid+147,13,Warn ? Gold : Paper,1.04f);
            Gauge(Mid-287,40,574,B.Mist/1000.f,B.Open() ? Jade : Red);
        }
        else
        {
            Box(Mid-244,Tall ? 24 : 10,488,Tall ? 109 : 69,Ink);
            Text(Name,Mid,Tall ? 33 : 13,Gold,Tall ? 1.31f : 1.10f);
            Gauge(Mid-214,Tall ? 66 : 38,428,B.Mist/1000.f,B.Open() ? Jade : Red);
            Text(Condition,Mid,Tall ? 89 : 49,Warn ? Gold : Paper,Tall ? 1.14f : 1.04f);
        }
        Box(W-313,24,289,108,Ink);
        Box(W-27,24,3,108,Jade);
        Text(B.Clean ? TEXT("Q   铜楔已用   ·   清水") : Wedge ? TEXT("Q   镇水铜楔   ·   净水") : TEXT("Q   铜楔未取得"),W-168,36,Wedge ? Jade : Faint);
        Text(B.Broken ? TEXT("G   主柱已用   ·   破甲") : Pillar ? TEXT("G   盘龙柱   ·   破甲") : TEXT("G   龙柱未布置"),W-168,67,Pillar ? Gold : Faint);
        Text(B.SafeSide()<0 ? TEXT("本轮安全台   /   左侧") : B.SafeSide()>0 ? TEXT("本轮安全台   /   右侧") :
            TEXT("本轮安全台   /   两侧"),W-168,99,Safe ? Jade : Paper,1.03f);
        const TCHAR* Hint=B.Time>=5.6 && B.Time<10 ? (Safe ? TEXT("站稳    ·    等潮水退去") :
            TEXT("沿台阶登上青环高台    ·    或在浪至时闪避")) :
            B.Time>=10 ? TEXT("潮水正在退去    ·    返回莲座前的踏石") :
            !Reach ? (R.Locked==13 || At.Size2D()>1450 ? TEXT("进入莲座旁的金环") : TEXT("靠近莲座至金环内    ·    按 F 锁定")) :
            B.Time<2 ? TEXT("双环合拢前按右键回响") : B.Open() ? TEXT("左键施印    ·    气力不足时稍等片刻") :
            TEXT("两次错过双环后，莲瓣会自行张开");
        Box(Mid-316,H-121,632,43,Ink);
        Text(Hint,Mid,H-111,Safe ? Jade : Paper,1.22f);
        Box(Mid-386,H-63,772,37,Ink);
        Text(TEXT("左键  施印      右键  回响      Shift  闪避      F  锁定      1  饮泉      R  暂停或撤离"),Mid,H-55,Faint,1.10f);
        if (R.MessageFor>0)
        {
            const float Top=Tall ? 146.f : H-167.f;
            Box(Mid-220,Top,440,36,Ink);
            Text(R.Notice,Mid,Top+7,Gold,1.13f);
        }
    }
    if (R.Passage>0) Box(0,0,W,H,FLinearColor(.008,.033,.042,R.Passage*1.94f));
}

#include "Court.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"

void ACourtHUD::DrawJourneys(const ACourtRunner& R,float S,float W,float H)
{
    if (!Canvas || !GEngine || W<=0 || H<=0 || (!R.ContinueMenu && !R.AskRestart)) return;
    const bool Confirm=R.AskRestart;
    const bool Practice=Confirm && !R.ContinueMenu;
    const int Cursor=FMath::Clamp(int(R.Cursor),0,2);
    const float Width=556.f, Height=Confirm ? (Practice ? 306.f : 414.f) : 582.f;
    // Keep the open side of the courtyard visible. Court's minimum HUD
    // scale can exceed the available height in a small editor viewport.
    const float Fit=FMath::Min3(1.f,W/(Width+44.f),H/(Height+38.f));
    const float K=S*Fit;
    const float Left=FMath::Min(76.f,FMath::Max(20.f,(W/Fit-Width)*.078f));
    const float Top=(H/Fit-Height)*.5f;
    const FLinearColor Ink(.006,.021,.026,.946),Gold(1,.678,.244),Paper(.988,.951,.824),
        Jade(.24,.94,.78),Dust(.56,.716,.696),Rule(.195,.322,.304,.72),
        Gilt(.74,.485,.158,.85),Warn(1,.36,.222),Shade(.001,.005,.008,.34);
    auto Box=[&](float X,float Y,float A,float B,FLinearColor Color)
    {
        DrawRect(Color,(Left+X)*K,(Top+Y)*K,A*K,B*K);
    };
    auto Stroke=[&](float A,float B,float X,float Y,FLinearColor Color,float Weight=1.f)
    {
        DrawLine((Left+A)*K,(Top+B)*K,(Left+X)*K,(Top+Y)*K,Color,FMath::Max(1.f,Weight*K));
    };
    auto Diamond=[&](float X,float Y,float D,FLinearColor Color,float Weight=1.3f)
    {
        Stroke(X-D,Y,X,Y-D,Color,Weight);
        Stroke(X,Y-D,X+D,Y,Color,Weight);
        Stroke(X+D,Y,X,Y+D,Color,Weight);
        Stroke(X,Y+D,X-D,Y,Color,Weight);
    };
    // Fit the measured string inside its own column. Fallback Chinese
    // glyphs and the Latin digits in timestamps have very different widths.
    auto Label=[&](const FString& Value,float X,float Y,float Span,FLinearColor Color,float Size,float Alignment=0.f)
    {
        if (Value.IsEmpty()) return;
        float TW=0,TH=0;
        GetTextSize(Value,TW,TH,GEngine->GetMediumFont(),1.f);
        const float Scale=FMath::Min(Size,(Span-2.f)/FMath::Max(TW,1.f));
        DrawText(Value,Color,(Left+X+Alignment*(Span-Scale*TW))*K,(Top+Y-.5f*TH*Scale)*K,
                 GEngine->GetMediumFont(),Scale*K);
    };
    auto Key=[&](float X,float Y,const TCHAR* Chord,const TCHAR* Action,float Span,FLinearColor Accent)
    {
        Box(X,Y-13,27,26,FLinearColor(.052,.108,.112));
        Box(X,Y+12,27,1.4f,Accent);
        const TCHAR* Button=!R.Pad.UsingPad ? Chord : *Chord=='E' ? TEXT("A") :
            *Chord=='R' ? TEXT("B") : *Chord=='P' ? TEXT("Y") : TEXT("X");
        Label(Button,X,Y,27,Accent,1.23f,.5f);
        Label(Action,X+36,Y,Span-36,Accent,1.15f);
    };
    const TCHAR* Numerals[]={TEXT("一"),TEXT("二"),TEXT("三")};

    // Fine mitred corners and a stylised spring under a tiled roof.
    Box(6,8,Width,Height,Shade);
    Box(0,0,Width,Height,Ink);
    for (float U : {-1.f,1.f})
        for (float V : {-1.f,1.f})
        {
            const float X=U>0 ? 11.f : Width-11.f;
            const float Y=V>0 ? 11.f : Height-11.f;
            Stroke(X+U*31,Y,X+U*6,Y,Gilt,1.45f);
            Stroke(X+U*6,Y,X,Y+V*6,Gilt,1.45f);
            Stroke(X,Y+V*6,X,Y+V*31,Gilt,1.45f);
            Diamond(X+U*7,Y+V*7,3.5f,Gilt);
        }
    for (float D : {-1.f,1.f})
    {
        Stroke(57,36,57+D*14,46,Gold,2.1f);
        Stroke(57+D*14,46,57+D*24,44,Gold,2.1f);
        Stroke(57+D*13,49,57+D*13,57,Gilt,1.6f);
        for (int I=0;I<2;++I)
        {
            const float Y=62.f+I*7.f;
            Stroke(57,Y,57+D*11,Y-3,Jade,1.6f);
            Stroke(57+D*11,Y-3,57+D*21,Y,Jade,1.6f);
        }
    }
    Diamond(57,52,4,Jade,1.7f);
    Label(TEXT("晋 水 崇 影"),98,52,263,Paper,2.18f);
    Label(Practice ? TEXT("独 立 练 习") : TEXT("旅 程 册"),369,54,150,Gold,1.35f,1.f);
    Stroke(35,91,Width-35,91,Rule);
    Diamond(Width-35,91,3.5f,Gilt);

    auto Entry=[&](int Index,float Y,bool Selected)
    {
        const auto& Card=R.Cards[Index];
        const bool Stored=Card.Valid || Card.Manual;
        const auto Accent=Card.Damaged ? Warn : Selected ? Gold : Dust;
        if (Selected)
        {
            Box(26,Y,Width-52,96,FLinearColor(.04,.104,.104,.93));
            Box(26,Y,3,96,Accent);
            Stroke(29,Y,Width-26,Y,Gilt);
            Stroke(29,Y+96,Width-26,Y+96,Gilt);
            Stroke(Width-35,Y+38,Width-30,Y+48,Accent,2.f);
            Stroke(Width-30,Y+48,Width-35,Y+58,Accent,2.f);
        }
        Diamond(66,Y+48,24,Selected ? Accent : Rule,1.5f);
        Label(Numerals[Index],47,Y+48,38,Accent,1.24f,.5f);
        if (Card.Damaged)
        {
            Label(Card.Newer ? TEXT("需要新版游戏") : TEXT("记录损坏"),108,Y+31,230,Warn,1.45f);
            Label(Card.Newer ? TEXT("请先升级，记录已保留") : TEXT("无法读取此旅程"),108,Y+65,367,Dust,1.15f);
            return;
        }
        if (!Stored)
        {
            Label(TEXT("新旅程"),108,Y+48,239,Selected ? Paper : Dust,1.45f);
            Label(TEXT("空位"),380,Y+48,123,Dust,1.12f,1.f);
            return;
        }
        Label(Card.Place,108,Y+29,213,Paper,1.48f);
        Label(Card.Date,325,Y+29,178,Dust,1.12f,1.f);
        Label(FString::Printf(TEXT("拓片  %d / 6"),int(Card.Pages)),108,Y+66,101,Card.Pages==6 ? Jade : Dust,1.14f);
        Stroke(220,Y+59,220,Y+74,Rule);
        Label(Card.Elapsed,235,Y+66,143,Dust,1.15f);
        if (Card.Clear) Label(TEXT("已净泉"),390,Y+66,113,Jade,1.18f,1.f);
        else if (Card.Manual) Label(TEXT("有手动档"),390,Y+66,113,Selected ? Gold : Dust,1.08f,1.f);
    };

    const bool Notice=R.MessageFor>0 && !R.Notice.IsEmpty();
    if (Confirm)
    {
        if (!Practice) Entry(Cursor,112,true);
        const float Y=Practice ? 132.f : 240.f;
        const FString Question=Practice ? FString(TEXT("重新开始这次练习？")) :
            FString::Printf(TEXT("重新开始旅程%s？"),Numerals[Cursor]);
        Label(Question,38,Y,Width-76,Paper,1.58f);
        Label(Practice ? TEXT("本次练习进度将重置，旅程册不受影响。") :
              TEXT("此旅程的自动档和手动档都将被替换，无法撤销。"),
              38,Y+40,Width-76,Warn,1.21f);
        if (Notice) Label(R.Pad.Hint(R.Notice),38,Y+77,Width-76,Gold,1.14f);
        Stroke(37,Height-77,Width-37,Height-77,Rule);
        Key(39,Height-45,TEXT("R"),TEXT("取消"),168,Jade);
        Key(367,Height-45,TEXT("E"),TEXT("确认重开"),151,Warn);
        return;
    }

    if (Notice) Label(R.Pad.Hint(R.Notice),37,119,337,Gold,1.16f);
    else Label(TEXT("选择旅程"),37,119,250,Gold,1.32f);
    // Draw the two arrow keys explicitly, including on fonts without arrows.
    for (float D : {-1.f,1.f})
    {
        const float X=D<0 ? 404.f : 435.f;
        Box(X-12,107,24,24,FLinearColor(.052,.108,.112));
        Stroke(X,119-6*D,X,119+6*D,Dust,1.6f);
        Stroke(X-5,119+D,X,119+6*D,Dust,1.6f);
        Stroke(X+5,119+D,X,119+6*D,Dust,1.6f);
    }
    Label(TEXT("切换"),459,119,61,Dust,1.15f);
    for (int I=0;I<3;++I)
    {
        const float Y=148.f+I*104.f;
        Entry(I,Y,I==Cursor);
        if (I<2 && Cursor!=I && Cursor!=I+1) Stroke(37,Y+100,Width-37,Y+100,Rule);
    }

    const auto& Card=R.Cards[Cursor];
    if (Card.Manual && !Card.Damaged)
    {
        Key(38,485,TEXT("M"),TEXT("读取手动档"),155,Jade);
        Label(Card.ManualDetail,191,485,329,Paper,1.13f,1.f);
    }
    else if (Card.Damaged)
        Label(Card.Newer ? TEXT("此位置已保护，可切换其他旅程") : TEXT("可切换到其他旅程，或在此处重开"),38,485,Width-76,Dust,1.14f);
    else
        Label(Card.Valid ? TEXT("从最近的安全点继续") : TEXT("从山门开始"),38,485,Width-76,Dust,1.14f);
    Stroke(37,514,Width-37,514,Rule);
    if (!Card.Damaged)
        Key(38,544,TEXT("E"),Card.Valid || Card.Manual ? TEXT("继续旅程") : TEXT("开始旅程"),166,Gold);
    if (!Card.Newer && (Card.Valid || Card.Manual || Card.Damaged))
        Key(Card.Damaged ? 38.f : 223.f,544,TEXT("P"),TEXT("重开"),122,Card.Damaged ? Warn : Dust);
    if (R.FromPlay)
        Key(389,544,TEXT("R"),TEXT("返回游戏"),132,Paper);
}

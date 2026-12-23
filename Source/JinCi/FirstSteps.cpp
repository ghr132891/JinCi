#include "Court.h"
#include "GardenLife.h"
#include "RiverNotes.h"
#include "TempleWalk.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Engine/World.h"
#include "Engine/AssetManager.h"
#include "Engine/StreamableManager.h"
#include "Materials/MaterialInterface.h"
#include "GardenEdition.h"
#include "Quanan.h"
#include "Guihuan.h"
#include "Chixi.h"
#include "Zhongbai.h"
#include "Shixia.h"

using namespace JinCi;

// Queue the current walk finishes before pawn setup. Retain the handle only
// through the first build. Existing loads still handle late or missing assets.
void AJinCiMode::InitGame(const FString& MapName,const FString& Options,FString& ErrorMessage)
{
    Super::InitGame(MapName,Options,ErrorMessage);
#if !UE_BUILD_SHIPPING
    // Experimental only. Moving every load earlier worsened the long render wait.
    const auto* Cmd=FCommandLine::Get();
    if (!ErrorMessage.IsEmpty() || !JinCiGarden::Variant().Shoujing || IsRunningCommandlet() ||
        !UAssetManager::IsInitialized() || !FParse::Param(Cmd,TEXT("JinCiEntryProbe")) ||
        !FParse::Param(Cmd,TEXT("JinCiShoujingWarm"))) return;
    TArray<FSoftObjectPath> Paths;
    for (const TCHAR* Path:{
        TEXT("/Game/Yingling/M_YinglingWater.M_YinglingWater"),
        TEXT("/Game/Xili/M_XiliBank.M_XiliBank"),
        TEXT("/Game/Qiuying/M_QiuyingWater.M_QiuyingWater"),
        TEXT("/Game/Quanyi/M_QuanyiWater.M_QuanyiWater"),
        JinCiGarden::Variant().Yeying ? TEXT("/Game/Xingying/M_YeyingWater.M_YeyingWater") :
        JinCiGarden::Variant().Suibo ? TEXT("/Game/Xingying/M_SuiboWater.M_SuiboWater") :
            TEXT("/Game/Xingying/M_LianmaiWater.M_LianmaiWater"),
        JinCiGarden::Variant().Chengli ? TEXT("/Game/Chengli/M_ChengliWater.M_ChengliWater") :
        JinCiGarden::Variant().Quying ? TEXT("/Game/Quying/M_QuyingWater.M_QuyingWater") :
            TEXT("/Game/Taigen/M_SuhenWater.M_SuhenWater"),
        JinCiGarden::RoadPath(),
        TEXT("/Game/Taigen/M_QingjieCourt.M_QingjieCourt"),
        TEXT("/Game/Yuyuan/SM_YuyuanTiles.SM_YuyuanTiles"),
        TEXT("/Game/Yuyuan/M_YuyuanLime.M_YuyuanLime"),
        TEXT("/Game/Quanting/SM_QuantingLily.SM_QuantingLily"),
        TEXT("/Game/Tongqin/SM_Tongqin.SM_Tongqin"),
        TEXT("/Game/Tingwa/S_Tingwa.S_Tingwa"),
        TEXT("/Game/Quandeng/SM_Quandeng.SM_Quandeng"),
        TEXT("/Game/Quandeng/SM_QuandengShade.SM_QuandengShade"),
        TEXT("/Game/Chengyan/SM_Chengyan.SM_Chengyan"),
        TEXT("/Game/Yanying/SM_YanyingRoof.SM_YanyingRoof"),
        TEXT("/Game/Yanying/SM_YanyingSkirt.SM_YanyingSkirt"),
        TEXT("/Game/Liangquan/SM_Liangquan.SM_Liangquan"),
        TEXT("/Game/Liangquan/M_LiangquanWater_Guanquan.M_LiangquanWater_Guanquan"),
        TEXT("/Game/Yeju/M_YejuLeaf.M_YejuLeaf")})
        Paths.Emplace(Path);
    ApproachStart=FPlatformTime::Seconds();
    ApproachAssets=UAssetManager::GetStreamableManager().RequestAsyncLoad(MoveTemp(Paths));
#endif
}

#if WITH_EDITOR && PLATFORM_MAC
// Only direct starts lack the journey menu lead time. Keep the five
// finishes alive until Build takes the handle. Never wait for it there.
void AJinCiMode::PrepareApproachFinishes()
{
    if (ApproachAssets || !UAssetManager::IsInitialized() || GIsEditor ||
        !FApp::CanEverRender() || IsRunningCommandlet()) return;
    TArray<FSoftObjectPath> Paths;
    for (const TCHAR* Path:{
        JinCiGarden::RoadPath(),
        TEXT("/Game/Jieyin/M_JieyinCourt.M_JieyinCourt"),
        TEXT("/Game/Quandeng/M_QuandengStone.M_QuandengStone"),
        TEXT("/Game/Quandeng/M_QuandengPaper.M_QuandengPaper"),
        TEXT("/Game/Quandeng/M_QuandengBronze.M_QuandengBronze")})
        Paths.Emplace(Path);
    ApproachStart=FPlatformTime::Seconds();
    ApproachAssets=UAssetManager::GetStreamableManager().RequestAsyncLoad(MoveTemp(Paths),
        FStreamableDelegateWithHandle::CreateLambda([](TSharedPtr<FStreamableHandle> Handle)
        {
            if (!Handle || !Handle->IsActive()) return;
            TArray<UMaterialInterface*> Finishes;
            Handle->GetLoadedAssets(Finishes);
            int Queued=0;
            const double Begin=FPlatformTime::Seconds();
            for (auto* Finish:Finishes)
                if (Finish && !Finish->IsComplete() && !Finish->IsCompiling())
                {
                    Finish->CacheShaders(EMaterialShaderPrecompileMode::Background);
                    ++Queued;
                }
            UE_LOG(LogTemp,Display,TEXT("JC_YINCHI finishes=%d queued=%d ms=%.3f"),
                Finishes.Num(),Queued,(FPlatformTime::Seconds()-Begin)*1000.);
        }));
}
#endif

TSharedPtr<FStreamableHandle> AJinCiMode::TakeApproachAssets()
{
    if (ApproachAssets)
    {
        int32 Completed=0,Requested=0;
        ApproachAssets->GetLoadedCount(Completed,Requested);
        const double Lead=(FPlatformTime::Seconds()-ApproachStart)*1000.;
        if (FParse::Param(FCommandLine::Get(),TEXT("JinCiShoujingWarm")))
        {
            UE_LOG(LogTemp,Display,TEXT("JC_SHOUJING requested=%d completed=%d lead_ms=%.3f"),Requested,Completed,Lead);
        }
        else
        {
            UE_LOG(LogTemp,Display,TEXT("JC_YINCHI requested=%d completed=%d lead_ms=%.3f"),Requested,Completed,Lead);
        }
    }
    return MoveTemp(ApproachAssets);
}

void ACourtRunner::OpenApproach(bool AtExit)
{
    if (Hall || Gallery || !NotesActor) return;
    if (!WalkIn)
    {
        auto* Mode=GetWorld()->GetAuthGameMode<AJinCiMode>();
        const auto Assets=Mode ? Mode->TakeApproachAssets() : nullptr;
        if (IsValid(Garden)) Garden->PrepareWalk();
        WalkIn=GetWorld()->SpawnActor<ATempleWalk>();
        if (WalkIn) WalkIn->Build();
        if (!WalkIn || !WalkIn->Ready())
        {
            CloseApproach();
            UE_LOG(LogTemp,Error,TEXT("JC_FAIL missing approach materials"));
            return;
        }
    }
    ReturnToLane=false;
    EnteredYard=0;
    WalkIn->Visit.Begin(AtExit && JinCiGarden::Variant().Xianbian,River::Exit.X-300.,
        JinCiGarden::Variant().Jinglang ? River::Pages[1].X : 0.,River::Pages[1].Y);
    WalkIn->ResetRuler(Intro.Epilogue(Won));
    Quiet=false;
    Pass(AtExit ? River::Exit-FVector(300,0,0) : River::Gate,AtExit ? 180.f : 0.f,
         AtExit ? TEXT("回到水镜台  ·  沿石径寻访两院") : TEXT("山门听水  ·  上游还有钟声"));
    if (Controller) Controller->SetControlRotation(FRotator(-9,AtExit ? 180 : 0,0));
    UE_LOG(LogTemp,Display,TEXT("JC_APPROACH ready=%d visit=%d"),WalkIn->Ready(),AtExit);
}

void ACourtRunner::CloseApproach()
{
    // Covers a failed build, leaving before the first pose and world teardown.
    if (IsValid(Garden)) Garden->DiscardPreparedWalk();
    if (IsValid(WalkIn)) WalkIn->Destroy();
    WalkIn=nullptr;
    Intro.Warning=0;
}

int ACourtRunner::NearPage() const
{
    if (Gallery || Hall || InGust || Passage>0 || !GetCharacterMovement()->IsMovingOnGround()) return -1;
    const auto P=GetActorLocation()-FVector(0,0,90);
    for (int Id=0;Id<6;Id++)
        if ((Id<2)==(WalkIn!=nullptr) && (Id<3 || Routes(Progress).MainGate) &&
            FVector::Dist(P,River::Pages[Id])<175) return Id;
    return -1;
}

void ACourtRunner::CollectPage()
{
    const int Id=NearPage();
    if (Id<0) return;
    const bool Fresh=Intro.Note(Id);
    if (Fresh && Id==1 && WalkIn) WalkIn->PrintRipple(River::Pages[1]);
    if (WalkIn && WalkIn->HasRuler())
    {
        const auto* PC=Cast<APlayerController>(Controller);
        if (Id==0) WalkIn->ReadRuler(Intro.Epilogue(Won),PC && PC->IsInputKeyDown(EKeys::E),GetActorLocation());
        else if (Fresh && Intro.Epilogue(Won)) WalkIn->ResetRuler(true);
    }
    SelectedPage=Id;
    Flash(FString::Printf(TEXT("%s  ·  %d / 6    %s"),River::Titles[Id],Intro.Count(),
        Fresh ? TEXT("已拓印，按 Tab 回看") : TEXT("已收录，按 Tab 回看")),2.8f);
    if (JinCiGarden::Variant().Liumo)
    {
        PageNotice=Id;
        MessageFor=4.2f;
    }
    if (Id==5 && ChimeStand.IsValid()) RingYuling();
    else if (Fresh) Sound(Cue::Clear,River::Pages[Id]);
    UE_LOG(LogTemp,Display,TEXT("JC_RUBBING id=%d count=%d new=%d"),Id,Intro.Count(),int(Fresh));
}

void ACourtRunner::LessonStep(float Dt,bool Hit)
{
    if (!WalkIn) return;
    const auto Loc=GetActorLocation();
    // Hold the suggestion until the player has actually moved inwards.
    // A single threshold flickers when an oblique approach crosses it repeatedly.
    ReturnToLane=Loc.X>-19245. && Loc.X<-14855. &&
        FMath::Abs(Loc.Y)>(ReturnToLane ? 150. : 340.);
    // A player who crosses the east gate from the central road needs the
    // inward route. A pause under the lanterns must not flip it to the exit.
    const double Across=FMath::Abs(Loc.Y);
    const bool InsideTurn=FMath::Abs(Loc.X+9200.)<=370.;
    const auto Speed=GetVelocity();
    if (!JinCiGarden::Variant().Tingjing || Pad.UsingPad || WalkIn->Visit.Active ||
        Across<185. || Across>6180. || Loc.X< -15890. || Loc.X> -8750. ||
        (InsideTurn && Speed.Y*FMath::Sign(Loc.Y)<-100.) ||
        (!InsideTurn && (Across<4830. || Speed.X>100.)))
        EnteredYard=0;
    else if (InsideTurn && Across>210. && Across<1850. && Speed.Y*FMath::Sign(Loc.Y)>100.)
        EnteredYard=Loc.Y>0. ? 1 : -1;
    WalkIn->Visit.Advance(Loc.X,Loc.Y,River::Exit.X,JinCiGarden::Variant().Lianguang,Intro.Has(1),
        JinCiGarden::Variant().Chiwen,JinCiGarden::Variant().Shuguang,
        JinCiGarden::Variant().Shilu && !Pad.UsingPad && Locked==23 && FVector::Dist2D(Loc,River::Paper)<780.);
    if (Loc.Z<3310)
    {
        OpenApproach(false);
        return;
    }
    if (Passage>0) return;
    const bool Near=FVector::Dist2D(Loc,River::Paper)<780;
    const auto Event=Intro.Step(Dt,Spirit,Near,Locked==23,Hit);
    if (Hit)
    {
        Sound(Cue::Chime,River::Paper,.6f);
        FlashFor=.36f;
        EffectLocation=FocusPoint(23);
    }
    if (Event.Reflected)
    {
        Sound(Cue::Clear,River::Paper);
        Flash(TEXT("回响成功  ·  试试向一侧闪避"),1.1f);
    }
    else if (Event.Missed)
    {
        WalkIn->MissedEcho(River::Paper);
        Sound(Cue::Splash,River::Paper,.5f);
        Flash(JinCiGarden::Variant().Baiyi && !Pad.UsingPad ?
            TEXT("错过回响  ·  等下一次合环再按右键") : TEXT("水面轻震  ·  再试一次"),.85f);
    }
    if (Event.Changed)
    {
        UE_LOG(LogTemp,Display,TEXT("JC_LESSON learned=%d life=%d"),Intro.Lessons,Spirit.Life);
        if (Intro.Hint()==4)
        {
            Locked=-1;
            const bool Returning=JinCiGarden::Variant().Tinglu && !Pad.UsingPad &&
                WalkIn->Visit.Active && WalkIn->Visit.Gateward;
            Flash(Returning ? TEXT("纸偶归静") : TEXT("纸偶归静  ·  穿过台门，前往献殿"));
        }
    }
    for (int Id=0;Id<2;Id++)
    {
        const double Y=Id ? -5600. : 5600.;
        if (FMath::Abs(Loc.Y-Y)<780 && Loc.X>=-16950 && Loc.X<=-8450 && Intro.Learn(Id))
        {
            Sound(Cue::Chime,Loc);
            Flash(Id ? (WalkIn && WalkIn->HasMeasures() ?
                TEXT("南院  ·  量泉线索已记入手记") : TEXT("南院  ·  互倒到杯空或杯满才停")) :
                TEXT("北院  ·  听瓦线索已记入手记"),3.6f);
            UE_LOG(LogTemp,Display,TEXT("JC_YARD id=%d"),Id);
        }
    }
}

bool ACourtRunner::PractisingOnReturn() const
{
    return Locked==23 && WalkIn && WalkIn->Visit.Active && WalkIn->Visit.Gateward &&
        !Pad.UsingPad && JinCiGarden::Variant().Shilu && Intro.Hint()<4 &&
        FVector::Dist2D(GetActorLocation(),River::Paper)<780.;
}

FString ACourtRunner::PaperTip() const
{
    // F updates the target immediately. LessonStep consumes that change
    // on the next tick, so preview the corresponding page for this frame.
    const bool Context=WalkIn && JinCiGarden::Variant().Tinglu && !Pad.UsingPad;
    auto Display=Intro;
    if (Context && Locked==23) Display.Teach(0);
    const int Step=Display.Hint();
    const bool Relock=(Step==1 || Step==2) && Locked!=23 && Intro.Warning<=0;
    if (Context)
    {
        if (Step==4 && WalkIn->Visit.Active && WalkIn->Visit.Gateward)
            return TEXT("试印完成  ·  可沿石道去第三渠");
        if (JinCiGarden::Variant().Shilu && Locked==23 && Step==1 && Intro.Warning<=0)
        {
            if (Spirit.Motion==MoveKind::Seal && Spirit.Aim==23) return TEXT("施印中，留意金环");
            const int Gap=SealGap();
            if (Gap>0) return FString::Printf(TEXT("再靠近 %.1f 米，按左键施印"),.1*Gap);
            if (Gap<0 || !CanSee(23,Zhongbai::Reach)) return TEXT("绕开遮挡，靠近纸偶");
            return TEXT("已在范围内，按左键施印");
        }
        if (JinCiGarden::Variant().Baiyi && Step==2 && Locked==23)
            return TEXT("双环将合时按右键回响");
        if (Step==0 || Relock)
        {
            const auto Delta=River::Paper-GetActorLocation();
            if (Delta.Size2D()<1.) return TEXT("退开一步，面向纸偶");
            if (FVector::DotProduct(GetControlRotation().Vector().GetSafeNormal2D(),Delta)<=0.)
                return TEXT("转向纸偶，可练习试印");
            if (ChooseBell(850)!=23) return TEXT("绕开遮挡，面向纸偶");
            if (Step==2 && JinCiGarden::Variant().Baiyi) return TEXT("按 F 继续回响练习");
            return Relock ? TEXT("按 F 重新锁定，接着试印") : TEXT("按 F 锁定纸偶，开始练习");
        }
    }
    return Relock ? TEXT("按 F 重新锁定，接着试印") : River::Tips[Step];
}

bool ACourtRunner::CanFaceThirdChannel() const
{
    if (!JinCiGarden::Variant().Taimu || !WalkIn || !WalkIn->Visit.Active || !WalkIn->Visit.Gateward ||
        !WalkIn->HasChannels() || Pad.UsingPad || Locked>=0 || !Spirit.Ready() || Reading ||
        Intro.Warning>0 || !GetCharacterMovement()->IsMovingOnGround() || GetVelocity().SizeSquared2D()>=100.)
        return false;
    const FVector At=GetActorLocation();
    return At.X>=-23600. && At.X<=-20100. && FMath::Abs(At.Y)<=135. && At.Z>=3660. && At.Z<=3750.;
}

bool ACourtRunner::TurningToThirdChannel() const
{
    const auto* PC=Cast<APlayerController>(Controller);
    if (!PC || !PC->IsInputKeyDown(EKeys::Q) || !CanFaceThirdChannel() ||
        PC->IsInputKeyDown(EKeys::W) || PC->IsInputKeyDown(EKeys::S) ||
        PC->IsInputKeyDown(EKeys::A) || PC->IsInputKeyDown(EKeys::D)) return false;
    float X,Y;
    PC->GetInputMouseDelta(X,Y);
    return X==0.f && Y==0.f && FMath::Abs(FRotator::NormalizeAxis(180.-PC->GetControlRotation().Yaw))>.01;
}

const TCHAR* ACourtRunner::YardHint(bool Detail) const
{
    if (!WalkIn) return nullptr;
    const FVector At=GetActorLocation();
    if (Detail && JinCiGarden::Variant().Guihuan && !Pad.UsingPad && At.Z>=3660. && At.Z<=3750. &&
        (WalkIn->Visit.Active || GetCharacterMovement()->IsMovingOnGround()))
    {
        // The old straight-ahead instruction points into the opposite yard
        // when the camera still faces across the avenue.
        if (PractisingOnReturn()) return TEXT("按 F 解除锁定，可继续前往第三渠");
        if (JinCiGarden::Variant().Xianchu && !WalkIn->Visit.Active)
        {
            const auto Window=Guihuan::FromWindow(At.X,At.Y,GetControlRotation().Yaw,JinCiGarden::Variant().Xianhuan);
            if (Window.Path==Guihuan::Leg::Window) return TEXT("先向侧窗移开几步，留出绕柱的位置");
            if (Window.Path==Guihuan::Leg::Lane) return TEXT("从两根朱柱之间退回石道，再转向金环");
            if (Window.Path==Guihuan::Leg::Axis && At.X> -6814.) return TEXT("沿门扇横移，越过内柱后退到金环");
            if (Window.Path==Guihuan::Leg::Axis) return TEXT("沿柱前石道走到朱门中央的金环");
        }
        if (JinCiGarden::Variant().Shixia && WalkIn->HasChannels() &&
            Shixia::Approach(At.X,FShequ::Centre(2)) && !WalkIn->Visit.Active)
        {
            if (JinCiGarden::Variant().Puting && (FMath::Abs(At.Y)>440. || WalkIn->CanalSide))
                return TEXT("两盏石灯之间是通路，过灯后沿石道靠近青衣纸偶");
            return TEXT("沿石道下缓坡过第三渠，朝相反方向可回水镜台");
        }
        const auto Back=WalkIn->Visit.Guide(At.X,At.Y,GetControlRotation().Yaw,JinCiGarden::Variant().Baiwan);
        if (Back.Path==Xianbian::Leg::Avenue) return TEXT("沿石道回到两院之间，转身可重入献殿");
        if (Back.Path==Xianbian::Leg::Junction) return TEXT("任选一侧院门，或沿中轴直行回水镜台");
        if (Back.Path==Xianbian::Leg::Theatre) return TEXT("沿两池之间的石道穿过台门，倒字在北侧柱旁");
        if (Back.Path==Xianbian::Leg::Rim) return WalkIn->Visit.Gateward ?
            TEXT("先从石灯旁回到路中，再沿石道前往第三渠") : TEXT("先从石灯旁回到路中，再沿石道前往水镜台");
        if (Back.Path==Xianbian::Leg::Centre && JinCiGarden::Variant().Shilu && Intro.Hint()==4)
            return TEXT("回到石道中央，前往第三渠");
        if (Back.Path==Xianbian::Leg::Centre) return Intro.Has(1) ?
            TEXT("倒字已收录，按 Tab 回看手记，或回到池面中央") : TEXT("回到池面中央，沿石道去山门");
        if (Back.Path==Xianbian::Leg::Channels && JinCiGarden::Variant().Tinglu)
        {
            if (At.X>=-20100. && Intro.Hint()!=4 && FVector::Dist2D(At,River::Paper)<780.)
                return TEXT("可在纸偶前试印，或沿石道去第三渠");
            if (TurningToThirdChannel()) return TEXT("对准后按 W 沿两列石灯之间的石道前行");
            if (CanFaceThirdChannel() && FMath::Abs(FRotator::NormalizeAxis(GetControlRotation().Yaw-180.))>1.)
                return TEXT("按住 Q 面向第三渠，松开即可停转");
            return TEXT("沿两列石灯之间的石道走向第三渠");
        }
        if (Back.Path==Xianbian::Leg::Channels) return At.X< -20100. ?
            TEXT("沿两列石灯之间的石道走向山门前的浅渠") : TEXT("可随纸偶练习，或穿过浅池走向山门");
        if (Back.Path==Xianbian::Leg::Print && JinCiGarden::Variant().Lianqu)
        {
            if (Intro.Has(1)) return TEXT("倒字已收录，按 Tab 回看手记");
            return NearPage()==1 ? TEXT("按 E 拓下倒字，也可略过卷轴前往第三渠") :
                TEXT("靠近北柱旁的卷轴可拓印，沿石道继续走可去第三渠");
        }
        if (Back.Path==Xianbian::Leg::Print && JinCiGarden::Variant().Lianguang)
            return TEXT("在北侧柱旁找卷轴，按 E 拓印，或直行去山门");
        if (Back.Path==Xianbian::Leg::Print) return Intro.Has(1) ?
            TEXT("倒字已收录，按 Tab 回看手记") : TEXT("靠近金色水纹按 E 拓下倒字，或直行返回山门");
        if (Back.Path==Xianbian::Leg::South) return TEXT("走近石案按 E 试水，按住可俯看");
        if (Back.Path==Xianbian::Leg::North) return TEXT("按住 Ctrl 缓行，听听瓦声的变化");
        const auto Route=Guihuan::Guide(At.X,At.Y,GetControlRotation().Yaw,River::Exit.X,
            JinCiGarden::Variant().Xianfang,At.Z-River::Exit.Z-90.,JinCiGarden::Variant().Shicong,
            JinCiGarden::Variant().Chijiao,JinCiGarden::Variant().Liyuan,JinCiGarden::Variant().Yehu,
            JinCiGarden::Variant().Tanwen);
        if (Route.Path==Guihuan::Leg::Shore) return TEXT("沿池边走到石灯后方，再绕回中央石道");
        if (Route.Path==Guihuan::Leg::Lamp) return TEXT("先沿池边走过石灯，再转向中央石道");
        if (Route.Path==Guihuan::Leg::Lane) return TEXT("离开石丛，回到两侧绿植之间的石道");
        if (Route.Path==Guihuan::Leg::Axis) return TEXT("从两盏石灯之间穿过，回到中央石道");
        if (Route.Path==Guihuan::Leg::Ring) return TEXT("金环在朱门前的地面上，走近后按 E 入殿");
        if (At.X>=-9750. && At.X<=-8650. && FMath::Abs(At.Y)>1900. && FMath::Abs(At.Y)<=2930.)
            return TEXT("穿过灯笼下方，沿石道走向中轴");
    }
    const auto& Cups=WalkIn->Measure();
    switch (YardAt(At.X,At.Y,WalkIn->HasMeasures(),WalkIn->NearMeasures(At),
                   Cups.Busy,Cups.Played,Cups.TargetSmall==3))
    {
    case YardCue::Listen:
        if (WalkIn->HasListeningTiles())
        {
            if (ListeningTiles::Within(At.X,At.Y))
            {
                if (JinCiGarden::Variant().Tingqiu && !Pad.UsingPad)
                {
                    const auto& Heard=WalkIn->ListeningPractice();
                    if (Heard.SoundFor>0.)
                    {
                        if (!Heard.LastQuiet)
                            return Detail ? TEXT("按住 Ctrl 连续缓行过三块青瓦    ·    按 Tab 查看线索") :
                                TEXT("脚步声响亮");
                        if (Heard.Count>=3)
                            return Detail ? TEXT("缓行练习完成    ·    地宫涉水时也可按住 Ctrl 降低声响") :
                                TEXT("轻步过瓦    3 / 3");
                        if (Heard.Count==2)
                            return Detail ? TEXT("保持缓行，再走一块青瓦") : TEXT("轻步过瓦    2 / 3");
                        return Detail ? TEXT("继续按住 Ctrl，缓行过另外两块青瓦") : TEXT("轻步过瓦    1 / 3");
                    }
                    if (Heard.Learned)
                        return Detail ? TEXT("地宫涉水时也可按住 Ctrl 降低声响    ·    按 Tab 查看线索") :
                            TEXT("已学会轻步过瓦");
                    return Detail ? TEXT("按住 Ctrl，连续缓行过三块不同的青瓦") : TEXT("听瓦    ·    试着放轻脚步");
                }
                if (Quiet) return Detail ? TEXT("松开 Ctrl 试试疾步    ·    按 Tab 查看线索") :
                    TEXT("缓行中，瓦声轻微");
                return Detail ? TEXT("按住 Ctrl 缓行，放轻脚步    ·    按 Tab 查看线索") :
                    TEXT("听听脚下的瓦声");
            }
            if (At.X>ListeningTiles::X(2)+34.4)
                return Detail ? TEXT("沿院墙前行    ·    按 Tab 查看线索") : TEXT("穿过另一侧院门");
            return Detail ? TEXT("走上碑前青瓦，按住 Ctrl 缓行    ·    按 Tab 查看线索") :
                TEXT("走近碑前青瓦，听脚步回响");
        }
        return Detail ? TEXT("按住 Ctrl 缓行，听听瓦声的变化    ·    按 Tab 查看线索") :
            TEXT("沿院墙前行，留意脚下瓦声");
    case YardCue::SeekCups:
        if (JinCiGarden::Variant().Chixi && !Pad.UsingPad &&
            Chixi::Exit(At.X,At.Y,GetControlRotation().Yaw).Section==Chixi::Leg::Pools)
            return Detail ? TEXT("可直接前往另一侧院门    ·    也可折返试水") : TEXT("沿池去院门");
        return Detail ? TEXT("走近铜杯后按 E 试水    ·    也可沿院墙继续前行") :
            TEXT("可到石案旁试引泉水");
    case YardCue::TryCups:
        if (!Detail && !Pad.UsingPad && JinCiGarden::Variant().Tongxiu)
        {
            const FVector Delta=WalkIn->MeasureOrigin()-At;
            const int Side=Quanan::CupSide(Delta.X,Delta.Y,GetControlRotation().Yaw);
            if (Side) return Side<0 ? TEXT("向左转看双杯  ·  按 E 试水") : TEXT("向右转看双杯  ·  按 E 试水");
        }
        return Detail ? TEXT("沿院墙也可直接前往另一侧院门") : TEXT("试一试，泉流何时停止？");
    case YardCue::Pouring:
        return Detail ? TEXT("引泉中，请观察两杯水位") : TEXT("观察两杯的水位变化");
    case YardCue::SmallFull:
        return Detail ? TEXT("可再次引水，或沿院墙前行") : TEXT("小杯已满，泉流停止");
    case YardCue::LargeEmpty:
        return Detail ? TEXT("可再次引水，或沿院墙前行") : TEXT("大杯已空，泉流停止");
    case YardCue::AlongWall:
        if (Detail && JinCiGarden::Variant().Tingyu && !Pad.UsingPad && At.Y<0.)
        {
            const auto Leg=Chixi::ArchExit(At.X,At.Y,GetControlRotation().Yaw).Section;
            if (Leg==Chixi::Leg::Centre || Leg==Chixi::Leg::ClearPier)
                return TEXT("避开拱门立柱，从两柱之间穿过");
            if (Leg==Chixi::Leg::Arch) return TEXT("穿过拱门后继续直走，到转角再去院门");
            if (Leg==Chixi::Leg::Bend) return TEXT("前方转向挂灯笼的院门，回到中央石道");
        }
        return Detail ? TEXT("穿过另一侧院门，回到中央石道    ·    按 Tab 查看手记") :
            TEXT("沿院墙前往另一侧院门");
    case YardCue::Return:
        return Detail ? TEXT("回到中央石道后，循金环进入献殿") : TEXT("穿过院门，返回中央石道");
    default:
        return nullptr;
    }
}

bool ACourtRunner::FollowingScroll() const
{
    if (!WalkIn || !JinCiGarden::Variant().Lushi || Pad.UsingPad || WalkIn->Visit.Active ||
        Locked>=0 || Intro.Warning>0 || Reading) return false;
    const auto At=GetActorLocation();
    if (At.X<River::Paper.X || At.X>=-18400. || At.Y<=-525. || At.Y>=1000. ||
        At.Z<3660. || At.Z>3750.) return false;
    // Turning back towards the paper puppet restores its lesson panel.
    return FVector::DotProduct(GetControlRotation().Vector().GetSafeNormal2D(),
        (River::Paper-At).GetSafeNormal2D())<.35;
}

// The lantern gates straddle the paving only beyond the long pools.
// Keep the returning pilgrimage and the two yard puzzles in charge.
FString ACourtRunner::LongPoolHint(bool Detail) const
{
    if (!WalkIn || !JinCiGarden::Variant().Tingjing || Pad.UsingPad || Reading ||
        Locked>=0 || Intro.Warning>0 || WalkIn->Visit.Active || !GetCharacterMovement()->IsMovingOnGround()) return {};
    const auto P=GetActorLocation();
    const double Side=FMath::Abs(P.Y);
    if (P.Z<3660. || P.Z>3750.) return {};
    const double Yaw=GetControlRotation().Yaw;
    static constexpr const TCHAR* Keys[]={TEXT("W"),TEXT("W+D"),TEXT("D"),TEXT("S+D"),
        TEXT("S"),TEXT("S+A"),TEXT("A"),TEXT("W+A")};
    if (EnteredYard && P.Y*EnteredYard>185.)
    {
        const bool North=EnteredYard>0;
        const double Turn=North ? 5740. : 5500.;
        const bool West=Side>=Turn || P.X< -9570.;
        const bool Gate=Side<=2900.;
        if (Detail)
        {
            if (Gate) return TEXT("穿过两根红柱之间的院门");
            if (!West) return TEXT("先沿池端走到转角，再沿院墙前行");
            return North ? TEXT("沿池走到碑前，按住 Ctrl 缓行听瓦") : TEXT("从拱门中间穿过，走近石案按 E 试水");
        }
        // Begin the westward leg in line with the south arch, leaving
        // room for the runner to coast to a stop clear of both piers.
        const double DX=West ? -1. : 0.;
        const double DY=West ? 0. : EnteredYard;
        const int K=FInkReading::Bearing(DX,DY,Yaw);
        const double Off=FRotator::NormalizeAxis((West ? 180. : EnteredYard*90.)-Yaw-45.*K);
        const TCHAR* Goal=North ? TEXT("北院听瓦") : TEXT("南院试水");
        if (FMath::Abs(Off)>4.)
            return FString::Printf(TEXT("%s  ·  向%s转 %d°"),Goal,Off>0. ? TEXT("右") : TEXT("左"),int32(FMath::RoundToInt(FMath::Abs(Off))));
        return FString::Printf(TEXT("%s  ·  按 %s %s"),Goal,Keys[K],
            Gate ? TEXT("穿过院门") : West ? TEXT("沿池前行") : TEXT("到池边转角"));
    }
    if (P.X< -14855. || P.X> -8650. || Side>2900.) return {};
    if (P.X< -10800. && Side<510.)
    {
        if (Detail) return Intro.Has(1) ? TEXT("南院试水  ·  北院听瓦  ·  过长池后再转弯") :
            TEXT("若要补拓倒字，可沿原路返回水镜台北柱");
        return FString::Printf(TEXT("%s 去献殿  ·  过池后可访两院"),Keys[FInkReading::Bearing(1.,0.,Yaw)]);
    }
    if (FMath::Abs(P.X+9200.)<=370.)
    {
        const int North=FInkReading::Bearing(0.,1.,Yaw);
        if (Side<=210. && Detail)
            return FString::Printf(TEXT("%s 南院试水    ·    %s 北院听瓦    ·    %s 去献殿"),
                Keys[(North+4)%8],Keys[North],Keys[(North+6)%8]);
    }
    if (Detail && Side<510.) return TEXT("从两盏石灯之间通过，找两侧挂灯笼的院门");
    return {};
}

FString ACourtRunner::ApproachGoal() const
{
    const auto At=GetActorLocation();
    static constexpr const TCHAR* Keys[]={TEXT("W"),TEXT("W+D"),TEXT("D"),TEXT("S+D"),
        TEXT("S"),TEXT("S+A"),TEXT("A"),TEXT("W+A")};
    if (TurningToThirdChannel()) return TEXT("正在转向第三渠  ·  松开 Q 停转");
    // Pass starts just above the ground. Do not flash the entrance cue
    // while the returning runner settles onto the paving.
    if (WalkIn && WalkIn->Visit.Active && !Pad.UsingPad && At.Z>=3660. && At.Z<=3750.)
    {
        // A channel key would walk away from the locked practice target.
        if (PractisingOnReturn())
        {
            if (Intro.Hint()<=1 && SealGap()>0)
            {
                const auto To=River::Paper-At;
                const int K=Guosun::Direction(To.X,To.Y,GetControlRotation().Yaw);
                return FString::Printf(TEXT("试印  ·  按 %s 靠近纸偶"),Keys[K]);
            }
            return TEXT("水镜台  ·  试印练习");
        }
        const auto Route=WalkIn->Visit.Guide(At.X,At.Y,GetControlRotation().Yaw,JinCiGarden::Variant().Baiwan);
        switch (Route.Path)
        {
        case Xianbian::Leg::Avenue:
            if (Route.Key>=0) return FString::Printf(TEXT("回访两院  ·  按 %s 沿石道走"),Keys[Route.Key]);
            return FString::Printf(TEXT("回访两院  ·  向%s转 %d°"),Route.Turn>0. ? TEXT("右") : TEXT("左"),
                FMath::Max(1,FMath::RoundToInt32(FMath::Abs(Route.Turn))));
        case Xianbian::Leg::Junction:
            if (Route.Key>=0)
                return FString::Printf(TEXT("南院试水 %s  ·  北院听瓦 %s"),Keys[(Route.Key+4)%8],Keys[Route.Key]);
            return TEXT("南院试水  ·  北院听瓦");
        case Xianbian::Leg::Rim:
        case Xianbian::Leg::Centre:
        case Xianbian::Leg::Channels:
        case Xianbian::Leg::Theatre:
        case Xianbian::Leg::Print:
        {
            const bool Page=Route.Path==Xianbian::Leg::Print;
            if (Page && Intro.Has(1)) return TEXT("水镜台倒字  ·  已收录");
            if (Page && NearPage()==1) return TEXT("水镜台倒字  ·  按 E 拓印");
            if (Page && JinCiGarden::Variant().Lianqu && FMath::Abs(At.Y)<=135. && Route.Key>=0)
            {
                // Both options are usable from the axis. Only show a direct
                // channel key if the drift also clears the west lamp line.
                const double Yaw=GetControlRotation().Yaw;
                const int K=Guosun::Direction(-1.,0.,Yaw);
                const double A=FMath::DegreesToRadians(Yaw+K*45.-180.);
                if (FMath::Abs(At.Y-(At.X+23600.)*FMath::Tan(A))<=310.)
                    return FString::Printf(TEXT("%s 靠近倒字  ·  %s 去第三渠"),Keys[Route.Key],Keys[K]);
            }
            const TCHAR* Target=(Route.Path==Xianbian::Leg::Centre || Route.Path==Xianbian::Leg::Rim) ? TEXT("回中轴") :
                Route.Path==Xianbian::Leg::Channels ? TEXT("第三渠") : Page ? TEXT("倒字") : TEXT("水镜台");
            // The next hint takes over before the channel itself.
            const double Range=Route.Path==Xianbian::Leg::Channels ? At.X-FShequ::Centre(2) : Route.Range;
            if (Route.Key>=0) return FString::Printf(TEXT("%s  ·  按 %s  %.1f 米"),Target,Keys[Route.Key],Range*.01);
            return FString::Printf(TEXT("%s  ·  向%s转 %d°"),Target,Route.Turn>0. ? TEXT("右") : TEXT("左"),
                FMath::Max(1,FMath::RoundToInt32(FMath::Abs(Route.Turn))));
        }
        case Xianbian::Leg::South: return TEXT("南院  ·  沿池寻找铜杯");
        case Xianbian::Leg::North: return TEXT("北院  ·  寻找听音砖");
        default: break;
        }
    }
    if (const auto Lane=LongPoolHint(false); !Lane.IsEmpty()) return Lane;
    if (WalkIn && JinCiGarden::Variant().Guihuan && !Pad.UsingPad && At.Z>=3660. && At.Z<=3750. &&
        GetCharacterMovement()->IsMovingOnGround())
    {
        if (JinCiGarden::Variant().Xianchu && !WalkIn->Visit.Active)
        {
            const auto Window=Guihuan::FromWindow(At.X,At.Y,GetControlRotation().Yaw,JinCiGarden::Variant().Xianhuan);
            if (Window.Path!=Guihuan::Leg::None)
            {
                const TCHAR* Aim=Window.Path==Guihuan::Leg::Lane ? TEXT("先退到柱前") :
                    Window.Path==Guihuan::Leg::Window ? TEXT("移向侧窗") :
                    At.X> -6814. ? TEXT("沿门绕过内柱") : TEXT("绕柱回金环");
                if (Window.Key>=0) return FString::Printf(TEXT("%s  ·  按 %s"),Aim,Keys[Window.Key]);
                return FString::Printf(TEXT("%s  ·  向%s转 %d°"),Aim,Window.Turn>0. ? TEXT("右") : TEXT("左"),
                    FMath::RoundToInt32(FMath::Abs(Window.Turn)));
            }
        }
        const auto Route=Guihuan::Guide(At.X,At.Y,GetControlRotation().Yaw,River::Exit.X,
            JinCiGarden::Variant().Xianfang,At.Z-River::Exit.Z-90.,JinCiGarden::Variant().Shicong,
            JinCiGarden::Variant().Chijiao,JinCiGarden::Variant().Liyuan,JinCiGarden::Variant().Yehu,
            JinCiGarden::Variant().Tanwen);
        if (Route.Path!=Guihuan::Leg::None)
        {
            const TCHAR* Goal=Route.Path==Guihuan::Leg::Shore ? TEXT("沿池去石灯") :
                Route.Path==Guihuan::Leg::Lamp ? TEXT("绕过石灯") :
                Route.Path==Guihuan::Leg::Lane ? TEXT("绕开石丛") :
                Route.Path==Guihuan::Leg::Axis ? TEXT("金环  ·  先回中轴") : TEXT("前往金环");
            const bool FromGate=JinCiGarden::Variant().Jieyin && At.X>=-9750. && At.X<=-8650. &&
                FMath::Abs(At.Y)<=200.;
            const bool FromLamp=JinCiGarden::Variant().Cenci && Guihuan::LookMotion::FromLamp(At.X,At.Y);
            if (JinCiGarden::Variant().Tingli && BankLook.Changing(Route.Path,FromGate || FromLamp)) return Goal;
            if (Route.Key<0)
                return FString::Printf(TEXT("%s  ·  向%s转 %d°"),Goal,Route.Turn>0. ? TEXT("右") : TEXT("左"),
                    FMath::Max(1,FMath::RoundToInt32(FMath::Abs(Route.Turn))));
            return FString::Printf(TEXT("%s  ·  按 %s  %.1f m"),Goal,Keys[Route.Key],Route.Travel*.01);
        }
    }
    if (WalkIn && JinCiGarden::Variant().Chixi && !Pad.UsingPad && WalkIn->HasMeasures() &&
        !WalkIn->NearMeasures(At) && At.Z>=3660. && At.Z<=3750. && GetCharacterMovement()->IsMovingOnGround())
    {
        const double Yaw=GetControlRotation().Yaw;
        const auto Exit=JinCiGarden::Variant().Mencai ? Chixi::BothGates(At.X,At.Y,Yaw,JinCiGarden::Variant().Dengsha) :
            JinCiGarden::Variant().Mendao ? Chixi::GatePath(At.X,At.Y,Yaw) :
            JinCiGarden::Variant().Xingwan ? Chixi::LanternExit(At.X,At.Y,Yaw) :
            JinCiGarden::Variant().Tingyu ? Chixi::ArchExit(At.X,At.Y,Yaw) :
            Chixi::Exit(At.X,At.Y,Yaw);
        if (Exit.Section!=Chixi::Leg::None)
        {
            const TCHAR* Goal=Exit.Section==Chixi::Leg::Rejoin ? TEXT("回到院门石道") :
                Exit.Section==Chixi::Leg::Gate ?
                (JinCiGarden::Variant().Xingwan && Exit.Key<0 && FMath::Abs(At.Y)>=4870. ? TEXT("面向灯笼院门") : TEXT("穿院门回石道")) :
                Exit.Section==Chixi::Leg::ClearPier ? TEXT("先离开门柱") :
                Exit.Section==Chixi::Leg::Centre ? TEXT("对准拱门中央") :
                Exit.Section==Chixi::Leg::Arch ? TEXT("穿过池边拱门") :
                Exit.Section==Chixi::Leg::Bend ? TEXT("直走到转角") : TEXT("沿池去院门");
            if (Exit.Key>=0)
                return FString::Printf(TEXT("%s  ·  按 %s"),Goal,Keys[Exit.Key]);
            return FString::Printf(TEXT("%s  ·  向%s转 %d°"),Goal,Exit.Turn>0. ? TEXT("右") : TEXT("左"),
                FMath::Max(1,FMath::RoundToInt32(FMath::Abs(Exit.Turn))));
        }
    }
    if (WalkIn && JinCiGarden::Variant().Quanan && !Pad.UsingPad && WalkIn->HasMeasures() &&
        !WalkIn->Measure().Played && !WalkIn->NearMeasures(At) && GetCharacterMovement()->IsMovingOnGround())
    {
        const FVector Delta=WalkIn->MeasureOrigin()-At;
        const auto Cue=FMath::Abs(Delta.Z)<130. ?
            Quanan::Approach(Delta.X,Delta.Y,GetControlRotation().Yaw) : Quanan::Advice{};
        if (Cue.Key>=0)
        {
            return FString::Printf(TEXT("可选试水  ·  按 %s  %.1f m"),Keys[Cue.Key],Cue.Travel*.01);
        }
        if (Cue.Turn!=0.)
            return FString::Printf(TEXT("试水  ·  视角向%s转 %d°"),Cue.Turn>0 ? TEXT("右") : TEXT("左"),
                FMath::RoundToInt32(FMath::Abs(Cue.Turn)));
    }
    if (const TCHAR* Hint=YardHint(false)) return Hint;
    if (WalkIn && WalkIn->HasChannels() && !Pad.UsingPad)
    {
        if (JinCiGarden::Variant().Yingqu && GetCharacterMovement()->IsMovingOnGround())
        {
            using Line=FShequ::Line;
            const bool Last=JinCiGarden::Variant().Huiguang && FShequ::Between(At.X,true);
            const bool Pool=JinCiGarden::Variant().Puting && FShequ::PoolRoad(At.X);
            const auto Path=Pool ? FShequ::PoolEntry(At.X,At.Y,WalkIn->CanalSide) :
                FShequ::Align(At.X,At.Y,WalkIn->CanalSide,Last);
            if (Path!=Line::Free)
            {
                const bool Inward=Path==Line::In;
                const double Bias=FMath::Abs(At.Y)<650. ? .4 : 0.;
                const int K=FInkReading::Bearing(Inward ? Bias : Path==Line::Back ? -1. : 1.,
                    Inward ? (At.Y>0. ? -1. : 1.) : 0.,GetControlRotation().Yaw);
                if (Pool)
                    return FString::Printf(TEXT("%s  ·  按 %s"),Inward ? TEXT("回石道去水镜台") :
                        Path==Line::Back ? TEXT("退到石灯前") : TEXT("绕到石灯后"),Keys[K]);
                if (Last)
                {
                    const int Prev=FInkReading::Bearing(-1.,0.,GetControlRotation().Yaw);
                    if (!Inward)
                        return FString::Printf(TEXT("先绕开石灯  ·  按 %s"),Keys[K]);
                    return FString::Printf(TEXT("%s 回石道  ·  %s 回第二渠"),Keys[K],Keys[Prev]);
                }
                return FString::Printf(TEXT("%s  ·  按 %s"),Inward ? TEXT("回石道去第二渠") : TEXT("先绕开石灯"),Keys[K]);
            }
        }
        const auto Guide=WalkIn->CrossingHint(At,GetControlRotation().Yaw);
        if (!Guide.IsEmpty() && NearPage()!=0) return Guide;
    }
    if (WalkIn && WalkIn->HasRuler())
    {
        const auto To=River::Pages[0]-At;
        const bool Clear=Intro.Epilogue(Won);
        // An optional rubbing must not send a player back across the water
        // without also showing the path ahead. Wet and landing cues win above.
        if (JinCiGarden::Variant().Quchi && !Pad.UsingPad && WalkIn->HasChannels() &&
            GetCharacterMovement()->IsMovingOnGround() && FMath::Abs(At.Y)<750.)
        {
            const double FromWater=At.X-FShequ::Centre(0);
            const int K=FInkReading::Bearing(1.,0.,GetControlRotation().Yaw);
            if (!Intro.Has(0) && FromWater>120. && To.Size2D()<875.)
                return FString::Printf(TEXT("%s 去第二渠  ·  %s 回渠尺"),Keys[K],Keys[(K+4)%8]);
            if (Intro.Has(0) && !Intro.Has(1) && !Clear && FromWater< -120. && FromWater>= -940.)
            {
                // The solid gauge foot spans Y -623 to -549. Leave room
                // for the capsule and for its turn after releasing E.
                if (At.X< -28020. && At.Y< -440. && At.Y> -670.)
                {
                    const int Side=FInkReading::Bearing(0.,At.Y< -586. ? -1. : 1.,GetControlRotation().Yaw);
                    return FString::Printf(TEXT("按 %s 绕开渠尺"),Keys[Side]);
                }
                return FString::Printf(TEXT("按 %s 过第一渠，前往水镜台"),Keys[K]);
            }
        }
        // The gauge is left of the inner pillar. First clear the gate on
        // the centre paving, then steer to the rubbing instead of the canal.
        const bool Guide=JinCiGarden::Variant().Yinchi && !Pad.UsingPad && !Intro.Has(0) &&
            At.Z>=3660. && At.Z<=3750. && FMath::Abs(At.Y)<1120.;
        if (Guide && At.X< -28840.)
        {
            const bool Centre=WalkIn->Ruler.CentreGate(At.Y);
            const int K=FInkReading::Bearing(Centre ? 0. : 1.,Centre ? -At.Y : 0.,GetControlRotation().Yaw);
            return FString::Printf(TEXT("%s  ·  按 %s"),Centre ? TEXT("回到门洞中央") : TEXT("穿山门寻渠尺"),Keys[K]);
        }
        if ((To.Size2D()<875. || (Guide && At.X< -28300.)) &&
            (!Intro.Has(0) || (Clear && !WalkIn->Ruler.Reviewed)))
        {
            if (NearPage()==0) return Clear ? TEXT("泉水已清，重看墨线") : TEXT("拓下渠尺的水痕");
            const int I=FInkReading::Bearing(To.X,To.Y,Controller ? Controller->GetControlRotation().Yaw : 0.);
            static const TCHAR* Direction[]={TEXT("前方"),TEXT("右前方"),TEXT("右侧"),TEXT("右后方"),
                TEXT("后方"),TEXT("左后方"),TEXT("左侧"),TEXT("左前方")};
            const int Metres=FMath::Max(1,FMath::RoundToInt32(To.Size2D()/100.));
            if (Guide)
            {
                const int K=WalkIn->Ruler.TowardsRuler(To.X,To.Y,GetControlRotation().Yaw);
                return FString::Printf(TEXT("渠尺  ·  %s %d 米  ·  按 %s"),Direction[I],Metres,Keys[K]);
            }
            return FString::Printf(TEXT("渠尺  ·  %s %d 米"),Direction[I],Metres);
        }
    }
    if (At.X<-28300 && (!Intro.Has(0) || !WalkIn || !WalkIn->HasRuler())) return TEXT("循石道前行，查看渠尺");
    if (JinCiGarden::Variant().Shixia && WalkIn && WalkIn->HasChannels() && !Pad.UsingPad &&
        Shixia::Approach(At.X,FShequ::Centre(2)))
    {
        const int K=FInkReading::Bearing(1.,0.,GetControlRotation().Yaw);
        return FString::Printf(TEXT("%s 去水镜台  ·  %s 回第三渠 %.1f 米"),
            Keys[K],Keys[(K+4)%8],(At.X-FShequ::Centre(2))*.01);
    }
    if (At.X<-23600 && At.X>FShequ::Centre(0)+120. && WalkIn && WalkIn->HasChannels() &&
        !Pad.UsingPad && JinCiGarden::Variant().Yushi)
    {
        // Locate the player, including a retreat or a journey resumed on the
        // far bank. The short landing cue and the earlier ruler prompt win.
        const int K=FInkReading::Bearing(1.,0.,GetControlRotation().Yaw);
        const int Bank=At.X>FShequ::Centre(2)+120. ? 2 : At.X>FShequ::Centre(1)+120. ? 1 : 0;
        static const TCHAR* Next[]={TEXT("第二渠"),TEXT("第三渠"),TEXT("水镜台")};
        static const TCHAR* Prior[]={TEXT("第一渠"),TEXT("第二渠"),TEXT("第三渠")};
        if (Bank==1 && JinCiGarden::Variant().Qupan && At.X<FShequ::Centre(2)-120.)
        {
            if (FMath::Abs(At.Y)>510.)
            {
                const int Inward=FInkReading::Bearing(0.,-At.Y,GetControlRotation().Yaw);
                return FString::Printf(TEXT("%s 回石道  ·  %s 回第二渠"),Keys[Inward],Keys[(K+4)%8]);
            }
            return FString::Printf(TEXT("%s 去第三渠  ·  %s 回第二渠 %.1f 米"),
                Keys[K],Keys[(K+4)%8],(At.X-FShequ::Centre(1))*.01);
        }
        return FString::Printf(TEXT("%s 去%s  ·  %s 回%s"),Keys[K],Next[Bank],Keys[(K+4)%8],Prior[Bank]);
    }
    if (At.X<-23600) return TEXT("跨过三道浅渠，前往水镜台");
    if (JinCiGarden::Variant().Taiyin && WalkIn && !Pad.UsingPad && !WalkIn->Visit.Active &&
        Intro.Has(1) && !Reading && Locked<0 && Intro.Warning<=0 &&
        At.X>-19245. && At.X<-14855. && FMath::Abs(At.Y)<695. && At.Z>=3660. && At.Z<=3750.)
    {
        // Keep the reverse route and side visits free. Point back between
        // the lamp rows only after clearing the pillar beside the rubbing.
        const double Yaw=GetControlRotation().Yaw;
        if (FInkReading::Bearing(1.,0.,Yaw)==0)
        {
            if (ReturnToLane)
            {
                const int Inward=FInkReading::Bearing(1.,At.Y>0. ? -1. : 1.,Yaw);
                return FString::Printf(TEXT("%s 回到石道中央  ·  前往献殿"),Keys[Inward]);
            }
            return TEXT("沿两排石灯之间的石道前往献殿");
        }
    }
    if (FollowingScroll())
    {
        // Past the puppet the lesson remains optional. Let the scroll win
        // at arm's reach and never steer back into an already collected page.
        if (Intro.Has(1)) return TEXT("倒字已收录  ·  沿石道前往献殿");
        if (NearPage()==1) return TEXT("按 E 拓下倒字  ·  也可沿石道去献殿");
        if (At.X<=River::Pages[1].X+170.)
        {
            const auto Delta=River::Pages[1]-At;
            const int K=FInkReading::Bearing(Delta.X,Delta.Y,GetControlRotation().Yaw);
            return FString::Printf(TEXT("北柱倒字  ·  按 %s 靠近  %.1f 米"),Keys[K],Delta.Size2D()*.01);
        }
        return TEXT("可回台门北柱拓印，或继续去献殿");
    }
    if (WalkIn && !Pad.UsingPad && JinCiGarden::Variant().Puze && !WalkIn->Visit.Active &&
        At.X>=-23600. && At.X<-18400. && FMath::Abs(At.Y)<530. && At.Z>=3660. && At.Z<=3750.)
    {
        // Leave the practice panel free to explain lock, seal and retry.
        // Once learned, point through the gate instead of prescribing more practice.
        if (Intro.Hint()==4 && !Intro.Has(1) && At.X<River::Pages[1].X)
            return TEXT("穿过台门，留意北侧柱旁的倒字");
        const auto To=River::Paper-At;
        const double Distance=To.Size2D();
        if (Intro.Hint()<4 && To.X>0. && Distance>=780.)
            return FString::Printf(TEXT("沿石道靠近青衣纸偶  ·  %.1f 米"),Distance*.01);
        if (Intro.Hint()<4 && Distance<780. && Locked==23)
            return TEXT("试印中  ·  按 F 解除锁定");
    }
    if (At.X<-20600) return TEXT("沿石道靠近青衣纸偶");
    if (At.X<-18400) return Intro.Hint()==4 ? TEXT("穿过台门，前往献殿") : TEXT("随纸偶试印，或从台下穿过");
    if (At.X<-9750) return TEXT("直行至献殿，左右可访两院");
    if (WalkIn && JinCiGarden::Variant().Huanwen && !Pad.UsingPad)
    {
        if (Nearby()==Action::ToCourt) return TEXT("已到金环  ·  按 E 入献殿");
        if (FVector::DistSquared2D(At,River::Exit)<FMath::Square(River::EntryRadius))
            return TEXT("已到金环  ·  稍候入殿");
        return TEXT("回到朱门前，走进地面金环");
    }
    return TEXT("前往金环，按 E 入献殿");
}

void ACourtRunner::WalkTest(float Dt)
{
#if !UE_BUILD_SHIPPING
    const auto P=GetActorLocation();
    auto Next=[&]()
    {
        UE_LOG(LogTemp,Display,TEXT("JC_WALK stage=%d p=%s"),WalkStage,*P.ToString());
        ++WalkStage;
        StageTime=0;
    };
    auto Fail=[&]()
    {
        UE_LOG(LogTemp,Error,TEXT("JC_FAIL walk=%d p=%s life=%d lessons=%d clues=%d pages=%d nearby=%d"),
            WalkStage,*P.ToString(),Spirit.Life,Intro.Lessons,Intro.Clues,Intro.Rubbings,int(Nearby()));
        FPlatformMisc::RequestExit(false);
    };
    if (StageTime>24) { Fail(); return; }
    if (Passage>0) return;
    auto Reach=[&](double X,double Y)
    {
        const FVector D(X-P.X,Y-P.Y,0);
        if (D.Size2D()<34)
        {
            GetCharacterMovement()->StopMovementImmediately();
            return GetCharacterMovement()->IsMovingOnGround();
        }
        AddMovementInput(D.GetSafeNormal2D());
        return false;
    };
    auto Walk=[&](double X,double Y){ if (Reach(X,Y)) Next(); };
    auto Print=[&](int Id)
    {
        if (Reach(River::Pages[Id].X-79,River::Pages[Id].Y) && Nearby()==Action::Rubbing)
        {
            Use();
            if (!Intro.Has(Id)) { Fail(); return; }
            Next();
        }
    };
    const double Y=SneakTest ? -5600 : 5600;
    switch (WalkStage)
    {
    case 0: if (SneakTest) Next(); else Print(0); break;
    case 1: Walk(-20160,0); break;
    case 2:
        if (SneakTest) { Next(); break; }
        if (Intro.Hint()==4 && Spirit.Ready())
        {
            if (Spirit.Life!=100) { Fail(); return; }
            Next(); break;
        }
        if (!Spirit.Ready()) break;
        if (Intro.Hint()==0) Locked=ChooseBell(850);
        else if (Intro.Hint()==1) BeginMotion(MoveKind::Seal,FVector::ZeroVector);
        else if (Intro.Hint()==2 && Intro.Warning>0 && Intro.Warning<.12f)
            BeginMotion(MoveKind::Echo,FVector::ZeroVector);
        else if (Intro.Hint()==3) BeginMotion(MoveKind::Dodge,FVector::RightVector);
        break;
    case 3: if (SneakTest) Next(); else Print(1); break;
    case 4: Walk(-19760,0); break;
    case 5: Walk(-16100,0); break;
    case 6: Walk(-16100,Y); break;
    case 7:
        if (SneakTest && WalkIn->HasMeasures() && !WalkIn->Measure().Played)
        {
            if (Nearby()!=Action::Measure) { Fail(); return; }
            Use();
            if (!WalkIn->Measure().Busy) { Fail(); return; }
        }
        Walk(-9200,Y);
        break;
    case 8: Walk(-9200,0); break;
    case 9:
        if (SneakTest && WalkIn->HasMeasures() && (WalkIn->Measure().Busy || WalkIn->Measure().Small!=3.)) { Fail(); return; }
        if (Reach(-7060,0) && Nearby()==Action::ToCourt) { Use(); Next(); }
        break;
    case 10:
        if (WalkIn || !Intro.Knows(SneakTest ? 1 : 0) || (SneakTest ? Intro.Lessons!=0 : Intro.Hint()!=4))
        {
            Fail(); return;
        }
        if (!SneakTest) Print(2);
        else Next();
        break;
    case 11:
        if (!Reach(-4200,0)) break;
        UE_LOG(LogTemp,Display,TEXT("JC_WALK_COMPLETE lessons=%d clues=%d pages=%d"),Intro.Lessons,Intro.Clues,Intro.Rubbings);
        Stage=0;
        StageTime=0;
        break;
    }
#endif
}

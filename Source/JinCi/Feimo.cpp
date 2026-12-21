#include "Feimo.h"
#include "Components/StaticMeshComponent.h"
#include "Court.h"
#include "GardenEdition.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Camera/PlayerCameraManager.h"
#include "ProceduralMeshComponent.h"
#include "InputKeyEventArgs.h"
#include "UnrealClient.h"

namespace PondSpray
{
    constexpr double Tau=2.*UE_DOUBLE_PI;
    const FVector Up(0,0,1);
    FVector Ray(double Angle) { return FVector(FMath::Cos(Angle),FMath::Sin(Angle),0.); }

    // Fixed topology per wake slot. Only live sections stream vertices. A
    // falling bead disappears at its own water contact, not at the ring TTL.
    struct FFilm
    {
        TArray<FVector> Points,Normals;
        TArray<FColor> Colours;
        TArray<int32> Indices;
        bool Initial=false;
        void Point(FVector P,FVector N,double Density,double Froth)
        {
            Points.Add(P);
            Normals.Add(N);
            Colours.Emplace(uint8(255.*FMath::Clamp(Density,0.,1.)),uint8(255.*FMath::Clamp(Froth,0.,1.)),0,255);
        }
        void Quad(int A,int B,int C,int D)
        {
            if (Initial) Indices.Append({A,B,C,A,C,D});
        }
        void Sample(const JinCi::Feimo::Burst& B,FVector Origin,double Age,int Slot)
        {
            using JinCi::Feimo::Lift;
            const double K=B.Strength;
            const int Samples=Slot ? 56 : 136;
            const int Drops=Slot ? 19 : 68;
            FRandomStream Random(9413+Slot*1387);
            auto R=[&](){ return double(Random.GetFraction()); };
            const FVector Forward=Ray(B.Yaw);
            const int N=Samples*5+Drops*12;
            Points.Reserve(N); Normals.Reserve(N); Colours.Reserve(N);

            // A continuous rim breaks first where the film is thinnest.
            // The impact pushes the near and far sides at different rates.
            const double Seconds=FMath::Min(Age,.45);
            const FVector O=Origin+Forward*(Seconds*K*98.);
            for (int I=0; I<Samples; ++I)
            {
                const double A=Tau*I/Samples;
                const FVector D=Ray(B.Yaw+A),Side(-D.Y,D.X,0.);
                const double Phase=A+Slot*1.73;
                const double Broad=FMath::Sin(3.*Phase+.5)+.52*FMath::Cos(5.*Phase);
                const double Fold=FMath::Sin(9.*Phase+.83)+.61*FMath::Cos(14.*Phase+.19);
                const double Fine=FMath::Sin(21.*Phase+Seconds*8.);
                const double T=FMath::Max(0.,Seconds-.013*(1.+Fold*.54));
                const double V=K*(125.+23.*Broad+26.*Fold+11.*Fine+R()*16.);
                const double Radius=14.+K*(10.+T*(104.+16.*Broad+18.*Fold)+1.6*Fine);
                const double H=FMath::Max(0.,Lift(V,T));
                const double Alpha=FMath::Min(1.,H*.51);
                const double Eddy=R();
                const double Foam=.54+.35*Eddy+.16*Fine;
                for (int J=0; J<5; ++J)
                {
                    const double U=J==4 ? 1. : J==3 ? .94 : J==2 ? .69 : J==1 ? .23 : 0.;
                    const double Offset=K*(10.*U+2.*U*Fold-.8*Fine-8.*(1.-U)*(1.-U));
                    const FVector P=O+D*(Radius+Offset)+Side*(U*K*(2.*Broad+1.3*Fine))+Up*(H*U-.6);
                    const FVector Normal=(D+Up*(1.6-2.7*U+.29*Fine)+Side*(Fold*.41+.29*Fine)).GetSafeNormal();
                    const double Film=J==4 ? .77 : J==3 ? .56 : J==2 ? .21 : J==1 ? .41 : .08;
                    const int Index=Points.Num();
                    Point(P,Normal,Alpha*Film*(.67+.45*Eddy),J>=3 ? Foam : .13+.2*Eddy);
                    if (J)
                    {
                        const int Prev=I ? Index-5 : (Samples-1)*5+J;
                        Quad(Prev-1,Index-1,Index,Prev);
                    }
                }
            }

            // Ballistic droplets elongate along the instantaneous velocity.
            // Decelerating and returning beads round off at the apex.
            for (int I=0; I<Drops; ++I)
            {
                const double A=B.Yaw+Tau*(I+R())/Drops;
                const FVector D=Ray(A),Side(-D.Y,D.X,0.);
                const double T=FMath::Max(0.,Age-.064*R());
                const double V=K*(138.+181.*R());
                const double H=Lift(V,T);
                const FVector Flow=D*(K*(56.+R()*163.))+Forward*(K*84.);
                const FVector P=Origin+D*(13.+R()*14.)+Flow*T+Up*FMath::Max(0.,H);
                const FVector Axis=(Flow+Up*(V-980.*T)).GetSafeNormal();
                const FVector Cross=FVector::CrossProduct(Axis,Side).GetSafeNormal();
                const FVector Across=FVector::CrossProduct(Cross,Axis);
                const double Fade=FMath::Clamp(H*.41,0.,1.);
                const double Size=R();
                const double W=(.27+Size*Size*.90)*K*Fade;
                const double Length=W*(1.1+FMath::Abs(V-980.*T)*.0051);
                const int Start=Points.Num();
                Point(P-Axis*Length,-Axis,Fade,.33);
                for (int J=0; J<2; ++J)
                    for (int L=0; L<5; ++L)
                    {
                        const double Turn=Tau*L/5.;
                        const FVector Nrm=Across*FMath::Cos(Turn)+Cross*FMath::Sin(Turn);
                        const double Along=J ? .36 : -.51;
                        Point(P+Nrm*(W*(J ? 1. : .71))+Axis*(Along*Length),
                            (Nrm+Axis*Along).GetSafeNormal(),Fade,J ? .49 : .19);
                    }
                Point(P+Axis*Length,Axis,Fade,.72);
                if (Initial) for (int L=0; L<5; ++L)
                {
                    const int A0=Start+1+L,A1=Start+1+(L+1)%5;
                    Quad(A0,A1,A1+5,A0+5);
                    Indices.Append({Start,A1,A0,Start+11,A0+5,A1+5});
                }
            }
        }
    };
}

void ACourtRunner::InstallSpray()
{
    auto* Film=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Yingbo/M_FeimoSplash.M_FeimoSplash"));
    if (!Film) return;
    auto* Mesh=NewObject<UProceduralMeshComponent>(this);
    Mesh->SetupAttachment(RootComponent);
    Mesh->SetAbsolute(true,true,true);
    Mesh->SetWorldLocation(FVector::ZeroVector);
    Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Mesh->SetCanEverAffectNavigation(false);
    Mesh->SetGenerateOverlapEvents(false);
    Mesh->SetCastShadow(false);
    Mesh->SetVisibility(false);
    Mesh->SetTranslucentSortPriority(2);
    for (int I=0; I<4; ++I) Mesh->SetMaterial(I,Film);
    if (JinCiGarden::Variant().Fenshui)
        if (auto* Edge=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Yingbo/M_FenshuiEdge.M_FenshuiEdge")))
        {
            WaterEdge=Mesh->CreateDynamicMaterialInstance(4,Edge);
            if (WaterEdge.IsValid())
                UE_LOG(LogTemp,Display,TEXT("JC_FENSHUI material=%s collision=%d"),*Edge->GetName(),int(Mesh->GetCollisionEnabled()));
        }
    Mesh->RegisterComponent();
    SprayMesh=Mesh;
    UE_LOG(LogTemp,Display,TEXT("JC_FEIMO material=%s collision=%d"),*Film->GetName(),int(Mesh->GetCollisionEnabled()));
}

void ACourtRunner::UpdateSpray(int Slot,double TideZ)
{
    auto* Mesh=SprayMesh.Get();
    if (!Mesh) return;
    if (Slot>=0)
    {
        const auto Velocity=GetVelocity();
        auto& B=Spray[Slot];
        B.Strength=JinCi::Feimo::Strength(WaterContact.Immersed,WaterContact.Wading,Velocity.Size(),Slot==0);
        B.Yaw=FMath::Atan2(Velocity.Y,Velocity.X);
        B.Level=TideZ;
        if (B.Strength>0.)
        {
            const auto& R=WaterContact.Rings[Slot];
            Sound(Cue::Splash,FVector(R.X,R.Y,TideZ),float(B.Strength*(Slot==0 ? .87 : .55)));
        }
    }
    bool Visible=false;
    for (int I=0; I<4; ++I)
    {
        const auto& R=WaterContact.Rings[I];
        const auto& B=Spray[I];
        if (!B.Live(R.Age,TideZ))
        {
            if (Mesh->IsMeshSectionVisible(I)) Mesh->SetMeshSectionVisible(I,false);
            continue;
        }
        Visible=true;
        PondSpray::FFilm Film;
        Film.Initial=!Mesh->GetProcMeshSection(I) || Mesh->GetProcMeshSection(I)->ProcVertexBuffer.IsEmpty();
        Film.Sample(B,FVector(R.X,R.Y,B.Level),R.Age,I);
        if (Film.Initial)
            Mesh->CreateMeshSection(I,Film.Points,Film.Indices,Film.Normals,{},Film.Colours,{},false);
        else
            Mesh->UpdateMeshSection(I,Film.Points,Film.Normals,{},Film.Colours,{});
        if (!Mesh->IsMeshSectionVisible(I)) Mesh->SetMeshSectionVisible(I,true);
    }
    if (WaterEdge.IsValid())
    {
        if (Bow.Active) DrawWaterEdge(TideZ);
        else if (Mesh->GetProcMeshSection(4) && Mesh->IsMeshSectionVisible(4))
            Mesh->SetMeshSectionVisible(4,false);
        Visible|=Bow.Active;
    }
    if (Visible!=Mesh->IsVisible()) Mesh->SetVisibility(Visible);
}

void ACourtRunner::DrawWaterEdge(double TideZ)
{
    auto* Mesh=SprayMesh.Get();
    auto* Film=WaterEdge.Get();
    if (!Mesh || !Film) return;
    const FVector Facing=GetActorForwardVector();
    static const FName Keel(TEXT("Keel")),Flow(TEXT("Flow"));
    static const FName Trace[]={TEXT("Trace0"),TEXT("Trace1"),TEXT("Trace2"),TEXT("Trace3"),TEXT("Trace4")};
    Film->SetVectorParameterValue(Keel,FLinearColor(Facing.X,Facing.Y,Bow.Clock,Bow.Depth));
    Film->SetVectorParameterValue(Flow,FLinearColor(Bow.U,Bow.V,Bow.Speed,FMath::Min(1.,Bow.Depth*3.5)));
    for (int I=0;I<5;++I)
    {
        const auto& H=Bow.History[I];
        Film->SetVectorParameterValue(Trace[I],FLinearColor(H.X,H.Y,H.Age,H.Gain));
    }

    // Local contact only. Main hall reflections continue through the thin
    // translucent film. Do not resubmit stationary geometry on every tick.
    constexpr double Radius=175.;
    const FVector P(Bow.X,Bow.Y,TideZ+.45);
    static const TArray<FVector2D> UV={{-Radius,-Radius},{Radius,-Radius},{Radius,Radius},{-Radius,Radius}};
    auto* Sheet=Mesh->GetProcMeshSection(4);
    const bool Initial=!Sheet || Sheet->ProcVertexBuffer.IsEmpty();
    if (Initial || !Sheet->ProcVertexBuffer[0].Position.Equals(P+FVector(-Radius,-Radius,0.),.01))
    {
        TArray<FVector> Points;
        for (const auto& V:UV) Points.Add(P+FVector(V.X,V.Y,0.));
        if (Initial) Mesh->CreateMeshSection(4,Points,{0,2,1,0,3,2},{},UV,{},{},false);
        else Mesh->UpdateMeshSection(4,Points,{},UV,{},{});
    }
    if (!Mesh->IsMeshSectionVisible(4)) Mesh->SetMeshSectionVisible(4,true);
}

#if !UE_BUILD_SHIPPING
void ACourtRunner::SprayRoute(float Dt)
{
    const int Frame=TestInput++,Shot=Frame/120,Step=Frame%120;
    static const bool Timing=FParse::Param(FCommandLine::Get(),TEXT("JinCiFeimoTiming"));
    auto* PC=CastChecked<APlayerController>(Controller);
    static const bool Study=FParse::Param(FCommandLine::Get(),TEXT("JinCiFenshuiStudy"));
    const bool East=Shot==2;
    static const bool Stairs=FParse::Param(FCommandLine::Get(),TEXT("JinCiZhaojieStudy"));
    const bool Brake=Stairs && Frame>=810;
    const bool Side=Study && Frame>=690 && !Brake;
    const bool Timeout=Shot>=3 && !Side && !Brake;
    const bool Rescue=Frame>=540 && !Side && !Brake;
    const int Local=Brake ? Frame-810 : Side ? Frame-690 : Rescue ? Frame-540 : Timeout ? Frame-360 : Step;
    if (Brake && Local>=270)
    {
        if (Wet>0 || WaterContact.Active() || Progress.Phase!=JinCi::PondPhase::Exposed)
            UE_LOG(LogTemp,Error,TEXT("JC_FAIL stair drain"));
        UE_LOG(LogTemp,Display,TEXT("JC_FEIMO_END frames=720 timeout=1 rescue=1 brake=1 drain=1"));
        FPlatformMisc::RequestExit(false);
        return;
    }
    if (Side && Local>=120)
    {
        UE_LOG(LogTemp,Display,TEXT("JC_FEIMO_END frames=480 timeout=1 rescue=1"));
        FPlatformMisc::RequestExit(false);
        return;
    }
    if (!Local)
    {
        ReturnToStart(true);
        SetActorLocationAndRotation({Brake ? -3610. : East ? 3440. : -3440.,0,Brake ? 345. : 245.},FRotator(0,East ? 180. : 0.,0),
            false,nullptr,ETeleportType::TeleportPhysics);
        PC->SetViewTarget(this);
        PC->SetControlRotation(FRotator(-24,Side ? 90. : 0.,0));
        if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=Shot!=1;
        if (Shot==1) ArtCamera({-2720,-227,235},{-2995,0,150},61);
    }
    if (Local>=32) Controls(*PC,Dt);
    auto Key=[&](FKey K,bool Down)
    {
        PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
    };
    if (Brake)
    {
        if (Local==31 || Local==78) Key(EKeys::W,Local==31);
        if (Local==42 || Local==99) Key(EKeys::LeftControl,Local==42);
        if (Local==100 || Local==138) Key(EKeys::S,Local==100);
        if (Local==150)
        {
            Progress.Phase=JinCi::PondPhase::Draining;
            GetCharacterMovement()->StopMovementImmediately();
            if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=false;
            ArtCamera({2660,375,452},{3090,0,83},64);
        }
    }
    else if (Local==31 || Local==72) Key(Side ? EKeys::A : East ? EKeys::S : EKeys::W,Local==31);
    if (!Brake && !Timeout && (Local==72 || Local==109)) Key(Side ? EKeys::D : East ? EKeys::W : EKeys::S,Local==72);
    if (Rescue && (Local==140 || Local==141)) Key(EKeys::R,Local==140);
    if (Local<30) return;
    const auto At=GetActorLocation();
    auto* Mesh=SprayMesh.Get();
    int Mask=0;
    if (Mesh && Mesh->IsVisible())
        for (int I=0; I<4; ++I)
            if (Mesh->IsMeshSectionVisible(I) && !Mesh->GetProcMeshSection(I)->ProcVertexBuffer.IsEmpty()) Mask|=1<<I;
    const auto Hint=Prompt();
    UE_LOG(LogTemp,Display,TEXT("JC_FEIMO_RUN shot=%d step=%d x=%.2f y=%.2f z=%.2f wet=%.3f shallow=%d mask=%d hint=%s"),
        Brake ? 6 : Side ? 5 : Rescue ? 4 : FMath::Min(3,Shot),Local,At.X,At.Y,At.Z,Wet,int(WaterContact.Wading),Mask,*Hint);
    if (Study)
    {
        const auto Eye=PC->PlayerCameraManager->GetCameraLocation();
        const bool Live=Mesh && Mesh->IsVisible() && Mesh->GetProcMeshSection(4) && Mesh->IsMeshSectionVisible(4);
        int N=0;
        for (const auto& H:Bow.History) if (H.Gain>0.) ++N;
        UE_LOG(LogTemp,Display,TEXT("JC_FENSHUI_RUN edge=%d depth=%.3f speed=%.3f crests=%d eye=%.2f,%.2f,%.2f"),
            int(Live),Bow.Depth,Bow.Speed,N,Eye.X,Eye.Y,Eye.Z);
        if (Brake)
        {
            int Shown=0;
            for (const auto& Sheet:StairWater)
                if (Sheet.IsValid() && !Sheet->bHiddenInGame) ++Shown;
            UE_LOG(LogTemp,Display,TEXT("JC_ZHAOJIE_RUN step=%d quiet=%d speed=%.2f drain=%.3f shown=%d"),
                Local,int(Quiet),GetVelocity().Size2D(),Drain,Shown);
        }
        if (!Timing && Local%2==0 && !Rescue && (!Timeout || Local<150))
        {
            const int Index=(Brake ? 480 : Side ? 390 : Timeout ? 270 : Shot*90)+Local-30;
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
                FString::Printf(TEXT("Feimo/Feimo_%04d.png"),Index/2),false,false);
        }
    }
    if (Timeout)
    {
        if (!Rescue && Local==170)
        {
            if (At.X>-4000. || Wet>0 || Mask || WaterContact.Active())
                UE_LOG(LogTemp,Error,TEXT("JC_FAIL deep water timeout"));
        }
        if (Rescue && Local==146)
        {
            if (At.X>-4000. || Wet>0 || Mask || WaterContact.Active())
                UE_LOG(LogTemp,Error,TEXT("JC_FAIL keyboard rescue"));
            if (Study) return;
            UE_LOG(LogTemp,Display,TEXT("JC_FEIMO_END frames=270 timeout=1 rescue=1"));
            FPlatformMisc::RequestExit(false);
        }
        return;
    }
    if (Timing || Study) return;
    FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
        FString::Printf(TEXT("Feimo/Feimo_%04d.png"),Shot*90+Step-30),false,false);
}
#endif

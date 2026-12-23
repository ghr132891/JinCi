#include "Shiyin.h"
#include "GardenEdition.h"
#include "Court.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"
#include "InputKeyEventArgs.h"
#include "UnrealClient.h"

void ACourtRunner::InstallPrints()
{
#if !UE_BUILD_SHIPPING
    if (FParse::Param(FCommandLine::Get(),TEXT("JinCiOldShiyin"))) return;
#endif
    auto* Film=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Yingbo/M_ShiyinStep.M_ShiyinStep"));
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
    Mesh->SetMaterial(0,Film);
    Mesh->RegisterComponent();
    Prints=Mesh;
    UE_LOG(LogTemp,Display,TEXT("JC_SHIYIN material=%s collision=%d"),*Film->GetName(),int(Mesh->GetCollisionEnabled()));
}

void ACourtRunner::UpdatePrints()
{
    auto* Mesh=Prints.Get();
    if (!Mesh) return;
    const auto* Move=GetCharacterMovement();
    const bool Walking=Shoes.Water>.08f && !WaterContact.Immersed && Move->IsMovingOnGround() &&
        Spirit.Motion!=JinCi::MoveKind::Dodge && GetVelocity().SizeSquared2D()>25.*25.;
    auto& Tracks=Shoes.Trail;
    for (int Foot=0;Foot<2;++Foot)
    {
        FVector Anchor;
        float Yaw=0;
        if (!Walking || !Visual.PlantedFoot(Foot,Anchor,Yaw))
        {
            Tracks.Held[Foot]=false;
            continue;
        }
        if (Tracks.Held[Foot] || FVector::DistSquared2D(Anchor,GetActorLocation())>40.*40.) continue;
        if (Shoes.Avenue)
        {
            if (FMath::Abs(GetActorLocation().Z-3692.)>5.) continue;
            const int Id=Shoes.Pave(Foot,Anchor.X,Anchor.Y,Yaw);
#if !UE_BUILD_SHIPPING
            if (Id>=0 && (Capturing || Testing))
            {
                const auto& Tile=Shoes.Stones[Id];
                UE_LOG(LogTemp,Display,TEXT("JC_YUSHI_STEP frame=%d id=%d foot=%d x=%.2f y=%.2f lo=%.2f hi=%.2f water=%.3f"),
                    TestInput,Id,Foot,Anchor.X,Anchor.Y,Tile.Low,Tile.High,Tile.Moisture);
            }
#else
            (void)Id;
#endif
            continue;
        }
        if (FMath::Abs(Anchor.Y)>392. || FMath::Abs(Anchor.X)<3000.) continue;
        // The anchor is the ankle. Project it onto the solid stone rather
        // than the overlying sheet. Keep the quad on this single tread.
        const FCollisionQueryParams Query(NAME_None,false,this);
        auto FloorAt=[&](double Offset,double& Height)
        {
            const FVector P=Anchor+FVector(Offset,0,0);
            FHitResult Hit;
            if (!GetWorld()->LineTraceSingleByChannel(Hit,P+FVector(0,0,42),P-FVector(0,0,46),
                ECC_Visibility,Query) || Hit.bStartPenetrating || Hit.ImpactNormal.Z<.998) return false;
            Height=Hit.ImpactPoint.Z;
            return true;
        };
        double Height=0;
        if (!FloorAt(0,Height) || Height<=Shoes.Tide+.5 ||
            Height>411.) continue;
        const int Slot=Tracks.Plant(Foot,true,Anchor.X,Anchor.Y,Yaw);
        if (Slot<0) continue;
        auto Limit=[&](double Side)
        {
            double Start=0,End=21.,H=0;
            if (FloorAt(End*Side,H) && FMath::Abs(Height-H)<.6) return End*Side;
            for (int N=0;N<5;++N)
            {
                const double Mid=(Start+End)*.5;
                if (FloorAt(Mid*Side,H) && FMath::Abs(Height-H)<.6) Start=Mid;
                else End=Mid;
            }
            return Start*Side;
        };
        auto& Stone=Shoes.Stones[Slot];
        Stone={float(Limit(-1.)),float(Limit(1.)),float(Height+.38),Shoes.Water,Foot};
#if !UE_BUILD_SHIPPING
        if (Capturing || Testing)
            UE_LOG(LogTemp,Display,TEXT("JC_SHIYIN_STEP frame=%d id=%d foot=%d x=%.2f y=%.2f z=%.2f lo=%.2f hi=%.2f water=%.3f"),
                TestInput,Slot,Foot,Anchor.X,Anchor.Y,Height,Stone.Low,Stone.High,Stone.Moisture);
#endif
    }
    // On the first dry approach frame submit the real translucent batch once.
    // No trail entry is created. The next dry tick hides it, and the first
    // actual step replaces all vertices using the same fixed index buffer.
    const bool Warm=WalkIn && JinCiGarden::Variant().Puze && !Mesh->GetProcMeshSection(0) &&
        !Tracks.Active() && !Shoes.Active();
    if (!Tracks.Active() && !Warm)
    {
        if (Mesh->IsVisible()) Mesh->SetVisibility(false);
        return;
    }

    constexpr int Count=JinCi::FSiltTrail::Count;
    const bool Initial=!Mesh->GetProcMeshSection(0);
    TArray<FVector> Points;
    TArray<FVector2D> UV;
    TArray<FColor> Tint;
    TArray<int32> Indices;
    Points.Reserve(4*Count); UV.Reserve(4*Count); Tint.Reserve(4*Count);
    for (int I=0;I<Count;++I)
    {
        const auto& Mark=Tracks.Marks[I];
        const auto& Stone=Shoes.Stones[I];
        const double C=FMath::Cos(Mark.Yaw),S=FMath::Sin(Mark.Yaw);
        const FColor Colour(uint8(255*FMath::Clamp(Mark.Age/JinCi::FShiyin::Lifetime,0.f,1.f)),
            uint8(255*Stone.Moisture),Stone.Foot ? 255 : 0,255);
        for (int N=0;N<4;++N)
        {
            const double X=(N==0 || N==3) ? Stone.Low : Stone.High;
            const double Y=N<2 ? -21. : 21.;
            if (Warm && I==0)
                Points.Add(GetActorLocation()+FVector(N==0 || N==3 ? -7. : 7.,N<2 ? -7. : 7.,-80.));
            else Points.Add(Mark.Age>=0 ? FVector(Mark.X+X,Mark.Y+Y,Stone.Z) : GetActorLocation());
            UV.Add(FVector2D(C*X+S*Y,C*Y-S*X));
            Tint.Add(Warm ? FColor::Transparent : Colour);
        }
        const int A=4*I;
        if (Initial) Indices.Append({A,A+2,A+1,A,A+3,A+2});
    }
    if (Initial) Mesh->CreateMeshSection(0,Points,Indices,{},UV,Tint,{},false);
    else Mesh->UpdateMeshSection(0,Points,{},UV,Tint,{});
    if (!Mesh->IsVisible()) Mesh->SetVisibility(true);
#if !UE_BUILD_SHIPPING
    if (Warm) UE_LOG(LogTemp,Display,TEXT("JC_PUZE_FILM warm=1 marks=0 collision=%d"),int(Mesh->GetCollisionEnabled()));
#endif
}

#if !UE_BUILD_SHIPPING
void ACourtRunner::PrintRoute(float Dt)
{
    const int Frame=TestInput++,Shot=FMath::Min(3,Frame/180),Step=Frame-180*Shot;
    static const bool Timing=FParse::Param(FCommandLine::Get(),TEXT("JinCiShiyinTiming"));
    auto* PC=CastChecked<APlayerController>(Controller);
    const bool East=Shot==2;
    if (!Step)
    {
        ReturnToStart(true);
        SetActorLocationAndRotation({East ? 3440. : -3440.,0,245},FRotator(0,East ? 180. : 0.,0),
            false,nullptr,ETeleportType::TeleportPhysics);
        PC->SetViewTarget(this);
        PC->SetControlRotation(FRotator(-34,0,0));
        if (auto* HUD=PC->GetHUD()) HUD->bShowHUD=Shot!=1;
        if (Shot==1) ArtCamera({-3065,-186,457},{-3350,0,155},58);
    }
    if (Step>=32) Controls(*PC,Dt);
    auto Key=[&](FKey K,bool Down)
    {
        PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,Down ? IE_Pressed : IE_Released,Down ? 1.f : 0.f));
    };
    if (Step==31 || Step==72) Key(East ? EKeys::S : EKeys::W,Step==31);
    if (Step==72 || Step==(Shot==3 ? 109 : 147)) Key(East ? EKeys::W : EKeys::S,Step==72);
    if (Shot==1 && (Step==94 || Step==150)) Key(EKeys::LeftControl,Step==94);
    if (Shot==3 && (Step==130 || Step==140)) Key(EKeys::W,Step==130);
    if (Step<30) return;
    const FVector At=GetActorLocation(),Eye=PC->PlayerCameraManager->GetCameraLocation();
    const bool On=Prints.IsValid() && Prints->IsVisible();
    UE_LOG(LogTemp,Display,TEXT("JC_SHIYIN_RUN shot=%d step=%d x=%.2f y=%.2f z=%.2f wet=%.3f shallow=%d film=%d eye=%.2f,%.2f,%.2f hint=%s"),
        Shot,Step,At.X,At.Y,At.Z,Wet,int(WaterContact.Wading),int(On),Eye.X,Eye.Y,Eye.Z,*Prompt());
    if (Step>=280)
    {
        UE_LOG(LogTemp,Display,TEXT("JC_SHIYIN_END frames=600 water=%.2f film=%d"),Shoes.Water,int(On));
        FPlatformMisc::RequestExit(false);
    }
    if (!Timing && Step<180)
        FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/
            FString::Printf(TEXT("Shiyin/Shiyin_%04d.png"),Shot*150+Step-30),false,false);
}
#endif

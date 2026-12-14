#include "PilgrimVisual.h"
#include "GameFramework/Character.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "UObject/ConstructorHelpers.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

void FPilgrimVisual::Create(ACharacter* Owner)
{
    auto Joint = [Owner](const FString& Label, USceneComponent* Parent, const FVector& Offset)
    {
        const FString Name = TEXT("SM_Pilgrim_") + Label;
        auto* Piece = Owner->CreateDefaultSubobject<UStaticMeshComponent>(FName(*Name));
        Piece->SetupAttachment(Parent);
        Piece->SetRelativeLocation(Offset);
        Piece->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Piece->SetGenerateOverlapEvents(false);
        Piece->SetCanEverAffectNavigation(false);
        Piece->SetMobility(EComponentMobility::Movable);
        // An initial import may run before any of the meshes exist.
        if (IsRunningCommandlet() && FParse::Param(FCommandLine::Get(),TEXT("JinCiImportPilgrim"))) return Piece;
        const FString Asset = TEXT("/Game/Pilgrim/") + Name + TEXT(".") + Name;
        ConstructorHelpers::FObjectFinder<UStaticMesh> Mesh(*Asset);
        Piece->SetStaticMesh(Mesh.Object);
        return Piece;
    };
    Waist = Joint(TEXT("Waist"), Owner->GetRootComponent(), {0,0,1});
    Chest = Joint(TEXT("Chest"), Waist.Get(), {0,0,9});
    Head = Joint(TEXT("Head"), Chest.Get(), {0,0,52});
    Scarf = Joint(TEXT("Scarf"), Chest.Get(), {-11,-7,45});
    auto Pair = [&](FSide& Side, const FString& Suffix, double S)
    {
        Side.Thigh = Joint(TEXT("Thigh")+Suffix, Waist.Get(), {0,10*S,0});
        Side.Shin = Joint(TEXT("Shin")+Suffix, Side.Thigh.Get(), {0,0,-43});
        Side.Foot = Joint(TEXT("Foot")+Suffix, Side.Shin.Get(), {0,0,-38});
        Side.Arm = Joint(TEXT("Arm")+Suffix, Chest.Get(), {0,20*S,41});
        Side.Forearm = Joint(TEXT("Forearm")+Suffix, Side.Arm.Get(), {0,2*S,-29});
    };
    Pair(Left,TEXT("L"),-1);
    Pair(Right,TEXT("R"),1);
}

void FPilgrimVisual::Animate(float Dt, float Speed, bool Airborne, float Dodge, float Seal, float Guard, float Hit)
{
    if (!Waist.IsValid()) return;
    auto Wave = [](float Progress)
    {
        return FMath::Sin(PI*FMath::Clamp(Progress,0.f,1.f));
    };
    const float Roll = Wave(Dodge), Cast = Wave(Seal), Block = Wave(Guard), Recoil = Wave(Hit);
    Lift = FMath::FInterpTo(Lift,Airborne ? 1.f : 0.f,Dt,16.f);
    Motion = FMath::FInterpTo(Motion,FMath::Clamp(Speed/530.f,0.f,1.f),Dt,13.f);
    Cycle = FMath::Fmod(Cycle + FMath::Min(Speed,680.f)*Dt*.025f, 2.f*PI);
    Breath = FMath::Fmod(Breath + Dt*2.3f,2.f*PI);
    const float Run = Motion*(1-Lift)*(1-Roll), Sway = Run*FMath::Sin(Cycle);
    const float Bend = Roll*34+Recoil*12+Block*9;
    const float Bob = Run*(2.9f*FMath::Cos(2*Cycle)-1.6f) + .33f*FMath::Sin(Breath);
    const float Drop = 81.f*(1.f-FMath::Cos(FMath::DegreesToRadians(Bend)));
    Waist->SetRelativeLocationAndRotation({0,1.2f*Sway,1+Bob-Drop}, FRotator(0,-5*Sway,0));
    Chest->SetRelativeRotation(FRotator(-8*Run-39*Roll-8*Lift+16*Recoil-5*Cast+FMath::Cos(Breath),
        15*Sway-28*Cast+12*Block,4*Sway-9*Roll));
    Head->SetRelativeRotation(FRotator(6*Run+16*Roll+4*Lift-11*Recoil, -9*Sway+21*Cast, -3*Sway));
    Scarf->SetRelativeRotation(FRotator(-Motion*31-19*Lift-11*Roll+3*FMath::Sin(2*Breath)-7*Sway,
        6*Sway+7*FMath::Sin(Breath), 4*FMath::Cos(Breath)+10*Sway));
    auto Pose = [&](FSide& Side, float S)
    {
        const float Reach = S*Sway;
        const float Flex = Run*FMath::Max(0.f,S*FMath::Cos(Cycle));
        const float Hip = 37*Reach+28*Flex+Lift*(27+S*24)+Bend;
        const float Knee = -64*Flex-9*Run-Lift*(52-S*9)-2*Bend;
        Side.Thigh->SetRelativeRotation(FRotator(Hip,0,-S*(2+9*Roll)));
        Side.Shin->SetRelativeRotation(FRotator(Knee,0,0));
        Side.Foot->SetRelativeRotation(FRotator(-Hip-Knee-19*Flex-25*Lift,0,0));
        const float Extend = S>0 ? Cast : Block;
        const float Brace = S>0 ? Block : Cast;
        Side.Arm->SetRelativeRotation(FRotator(-7-35*Reach-14*Lift-24*Roll+90*Extend+44*Brace+19*Recoil,
            -S*12*Extend, -S*(7+48*Lift+18*Roll+17*Brace)));
        Side.Forearm->SetRelativeRotation(FRotator(16+Motion*36+16*Lift+25*Roll+6*Extend+54*Brace,
            -S*(28*Extend+54*Brace), 0));
    };
    Pose(Left,-1);
    Pose(Right,1);
}

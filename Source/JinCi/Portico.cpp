#include "Court.h"
#include "Components/BoxComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"

void ACourtRunner::DressHall(UStaticMeshComponent* Frame,UStaticMeshComponent* Doors,UStaticMeshComponent* Orb)
{
    // Author in the two existing mesh spaces. The paired knockers must inherit
    // the moving gate actor's visibility, including after loading a journal.
    TArray<UStaticMesh*> Fittings;
    for (auto Suffix:{TEXT("Panels"),TEXT("Treads"),TEXT("Sill"),TEXT("Pulls"),TEXT("Screen"),TEXT("Lotus")})
    {
        const FString Path=FString::Printf(TEXT("/Game/Portico/SM_Portico%s.SM_Portico%s"),Suffix,Suffix);
        auto* Mesh=LoadObject<UStaticMesh>(nullptr,*Path);
        if (!Mesh)
        {
            UE_LOG(LogTemp,Warning,TEXT("JC_PORTICO missing %s, retaining original hall"),Suffix);
            return;
        }
        Fittings.Add(Mesh);
    }
    auto Add=[&](int32 Index,UStaticMeshComponent* Base)
    {
        auto* Part=NewObject<UStaticMeshComponent>(Base->GetOwner());
        Part->SetupAttachment(Base);
        Part->SetMobility(Base->Mobility);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->SetGenerateOverlapEvents(false);
        Part->SetCanEverAffectNavigation(false);
        Part->SetCastShadow(false);
        Part->SetHiddenInGame(Index>=4);
        Part->SetStaticMesh(Fittings[Index]);
        Part->RegisterComponent();
        CourtDecor.Add(Part);
        return Part;
    };
    Add(0,Frame);
    Add(1,Frame);
    Add(2,Frame);
    Knockers=Add(3,Doors);
    Backcloth=Add(4,Frame);
    Votive=Add(5,Frame);
    Orb->SetVisibility(false);

    // Keep the step up to the original altar and the 240 cm interaction radius.
    // Only the inner volume stops the pawn. The spring arm, traces and area
    // triggers still use the map. The nearest approach at x=4569 is in range.
    auto* Plinth=NewObject<UBoxComponent>(Frame->GetOwner());
    Plinth->SetupAttachment(Frame);
    Plinth->SetMobility(Frame->Mobility);
    Plinth->InitBoxExtent(FVector(146,247,176));
    Plinth->SetRelativeLocation(FVector(240,0,220));
    Plinth->SetCanEverAffectNavigation(false);
    Plinth->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    Plinth->SetCollisionResponseToAllChannels(ECR_Ignore);
    Plinth->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
    Plinth->SetGenerateOverlapEvents(false);
    Plinth->CanCharacterStepUpOn=ECB_No;
    Plinth->RegisterComponent();

    // A short pool of warm light over the jade. No shadow map or per-frame animation.
    auto* Light=NewObject<USpotLightComponent>(Frame->GetOwner());
    Light->SetupAttachment(Frame);
    Light->SetMobility(EComponentMobility::Movable);
    const FVector Source(-200,-233,528),Target(185,18,218);
    Light->SetRelativeLocationAndRotation(Source,(Target-Source).Rotation());
    Light->SetIntensityUnits(ELightUnits::Candelas);
    Light->SetIntensity(152);
    Light->SetAttenuationRadius(900);
    Light->SetInnerConeAngle(19);
    Light->SetOuterConeAngle(40);
    Light->SetSourceRadius(42);
    Light->SetLightColor(FLinearColor(1.f,.817f,.583f));
    Light->SetCastShadows(false);
    Light->SetVisibility(false);
    Light->RegisterComponent();
    SanctuaryLight=Light;
    UE_LOG(LogTemp,Display,TEXT("JC_PORTICO meshes=6 lotus_proxy=%d blocker=%d lamp=1"),
        int(Orb->IsVisible()),int(Plinth->GetCollisionResponseToChannel(ECC_Pawn)==ECR_Block));
}

void ACourtRunner::ShowOffering(bool Open)
{
    if (OfferingShown==Open || !Votive.IsValid() || !Backcloth.IsValid() || !SanctuaryLight.IsValid()) return;
    OfferingShown=Open;
    Votive->SetHiddenInGame(!Open);
    Backcloth->SetHiddenInGame(!Open);
    SanctuaryLight->SetVisibility(Open);
}

#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "LotusStage.generated.h"

namespace JinCi { struct Sanctum; }
namespace Lotus
{
    inline const FVector Center(15000,0,7000);
    inline const FVector Entrance=Center+FVector(-1100,0,0);
    inline const FVector Return(4470,0,195);
    inline const FVector Core=Center+FVector(-110,0,191);
}

UCLASS()
class ALotusStage : public AActor
{
    GENERATED_BODY()
public:
    ALotusStage();
    bool Build();
    void Refresh(const JinCi::Sanctum& Boss,float Clock,float Dt);
private:
    UPROPERTY()
    TArray<TObjectPtr<class UStaticMesh>> Shapes;
    UPROPERTY()
    TArray<TObjectPtr<class UMaterialInterface>> Surfaces;
    using Piece=class UStaticMeshComponent;
    Piece* Create(int Id,int Paint=-1);
    Piece *Idol=nullptr,*Throne=nullptr,*Lock=nullptr,*Stain=nullptr;
    Piece *Head=nullptr,*Arms[2]={},*Eddies[2]={},*Spring=nullptr;
    Piece *Petals[8]={},*Flood[3]={},*Pads[2]={},*Foam[2]={};
    Piece *Falls[2]={};
    Piece *Edge=nullptr,*Ring=nullptr,*Halo=nullptr,*Afterglow=nullptr,*Impact=nullptr;
    Piece *Pillar=nullptr,*Bronze=nullptr,*Heart=nullptr;
    class UPointLightComponent* Glow=nullptr;
    UPointLightComponent* SpringLight=nullptr;
    float LotusAngle=0,ImpactTime=-1,PurifyTime=-1;
    bool WasClean=false,WasBroken=false,OriginalGold=false,LotusGold=false;
    const TCHAR* FigureFolder() const;
};

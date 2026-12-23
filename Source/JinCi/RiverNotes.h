#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RiverNotes.generated.h"

namespace JinCi { struct Prologue; }
namespace River
{
    inline constexpr double EntryRadius=265.;
    inline const FVector Gate(-30400,0,3600),Exit(-7000,0,3600),Paper(-19800,0,3600);
    inline const FVector Home(-4200,0,425),Return(-4780,0,410);
    inline const FVector Pages[6]={
        {-28100,-490,3600},{-19350,550,3600},{-4110,436,410},
        {1720,-1900,-700},{370,-5665,-700},{2470,2400,1400}};
    inline constexpr float Facing[]={90,-90,-90,160,90,-90};
    inline const TCHAR* const Titles[]={TEXT("山门渠尺"),TEXT("水镜台倒字"),TEXT("献殿铜盘"),
        TEXT("飞梁桥墩"),TEXT("前殿壁画"),TEXT("上层风铃")};
    inline const TCHAR* const Notes[]={TEXT("渠尺没动。墨线向上多走了一格。"),
        TEXT("这一个「归」字，连我落笔时的顿挫都学了去。"),TEXT("南半的铜色浅些，像是被人来回摸过。"),
        TEXT("一座桥在水上走，四条路在水下交会。"),TEXT("画上有的东西，水里未必肯照实。"),
        TEXT("我按住铃舌，梁下还响了一声。")};
    inline const TCHAR* const Tips[]={TEXT("靠近纸偶，按 F 锁定"),TEXT("在四米内按左键施印"),
        TEXT("青环与金环重合前按右键回响"),TEXT("按住 WASD 方向键，再按 Shift 闪避"),TEXT("试印完成  ·  穿过水镜台，前往献殿")};
}

UCLASS()
class ARiverNotes : public AActor
{
    GENERATED_BODY()
public:
    ARiverNotes();
    bool Build();
    FTransform PaperPose() const;
    class UTexture2D* InkAtlas() const { return Prints.Get(); }
#if WITH_EDITOR
    UStaticMesh* CypressMesh() const { return Shapes.IsValidIndex(2) ? Shapes[2].Get() : nullptr; }
#endif
    void Refresh(const JinCi::Prologue& Pages,bool Approach,bool Low,float Clock);
    void RevealTrunk(FVector Eye,FVector Target,FVector ArmEnd);
    int32 RevealedTree() const { return Through; }
private:
    UPROPERTY()
    TArray<TObjectPtr<class UStaticMesh>> Shapes;
    UPROPERTY()
    TObjectPtr<class UTexture2D> Prints;
    UPROPERTY()
    TArray<TObjectPtr<class UMaterialInstanceDynamic>> Ink;
    UPROPERTY(Transient)
    TObjectPtr<class UMaterialInstanceDynamic> Rind;
    int32 RindSlot=INDEX_NONE,Through=INDEX_NONE;
    FVector LastTarget=FVector::ZeroVector;
    int32 Silk=INDEX_NONE;
    uint8 Printed=0;
    using Part=class UStaticMeshComponent;
    Part* Make(int Model);
    Part *Puppet=nullptr,*Glint=nullptr,*Ring=nullptr,*Wave=nullptr,*Back=nullptr;
    Part *Paper[6]={},*Halo[6]={},*Trees[20]={};
    bool Grove=false;
};

#include "Court.h"
#include "WaterPalace.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/Crc.h"

using namespace JinCi;
namespace Expedition
{
    // Two alternating journals. Only a stable phase and a safe floor are stored.
    constexpr int LegacySize=19, Entries=21;
    // The trailer is always the final eight bytes, including for v1 journals.
    static int Size(const TArray<uint8>& Record) { return Record.Num()-8; }
    static uint32 Read(const TArray<uint8>& Record,int Offset)
    {
        uint32 N=0;
        for (int K=0;K<4;K++) N|=uint32(Record[Offset+K])<<(K*8);
        return N;
    }
    static void Write(TArray<uint8>& Record,uint32 N)
    {
        for (int K=0;K<4;K++) Record.Add(uint8(N>>(8*K)));
    }
    static bool Valid(const TArray<uint8>& Data)
    {
        const int N=Size(Data);
        if ((N!=LegacySize && N!=Entries) || Data[0]!='J' || Data[1]!='C' ||
            Data[2]!=(N==LegacySize ? 1 : 2) ||
            Read(Data,N+4)!=FCrc::MemCrc32(Data.GetData(),N+4)) return false;
        if (N==Entries)
        {
            // 9 cleared projections, one cloak preference and the gate latch.
            if (Data[20]>7 || (Data[3]!=3 && (Data[19] || Data[20])) ||
                ((Data[20]&2) && !Data[5]) || ((Data[20]&4) && !Data[17])) return false;
        }
        if (Data[3]>3 || Data[3]==2 || Data[4]>3 || Data[5]>1 || Data[6]>1 || Data[7]>3 ||
            Data[12]>5 || Data[13]>3 || Data[14]>63 || Data[15]>1 || Data[16]>3 || Data[17]>1 || Data[18]>16) return false;
        if (Data[18])
        {
            const int Value=Data[18]-1,Actual=Value&3,Prepared=Value>>2;
            if (!Data[15] || (Actual&Prepared)!=Actual || (Prepared&(Data[5]+2*Data[6]))!=Prepared) return false;
        }
        Shrine Puzzle;
        for (int I=0;I<4;I++)
        {
            if (Data[8+I]>3) return false;
            Puzzle.Faces[I]=Data[8+I];
        }
        Puzzle.Large=Data[12]; Puzzle.Small=Data[13];
        if (Data[3]==0 && Data[4]) return false;
        if (Data[3]!=3 && (Data[5] || Data[6] || Data[7] || Data[14] || Data[15] || Data[16] || Data[17])) return false;
        if (Data[3]==3 && Data[4]!=3) return false;
        if ((!Puzzle.Aligned() && (Data[7]>1 || Puzzle.Large || Puzzle.Small)) ||
            (!Puzzle.Solved() && (Data[7]>2 || (Data[14]&32))) || (Data[5] && !(Data[14]&32))) return false;
        if (Puzzle.Large>0 && Puzzle.Large<5 && Puzzle.Small>0 && Puzzle.Small<3) return false;
        return true;
    }
    static uint32 Latest(const FString& Prefix,TArray<uint8>& Best)
    {
        uint32 Serial=0;
        for (const TCHAR* Suffix : {TEXT("_A"),TEXT("_B")})
        {
            TArray<uint8> Attempt;
            if (UGameplayStatics::DoesSaveGameExist(Prefix+Suffix,0) &&
                UGameplayStatics::LoadDataFromSlot(Attempt,Prefix+Suffix,0) &&
                Valid(Attempt) && Read(Attempt,Size(Attempt))>Serial)
            {
                Serial=Read(Attempt,Size(Attempt));
                Best=MoveTemp(Attempt);
            }
        }
        return Serial;
    }
}

void ACourtRunner::Remember(bool Force)
{
    using namespace Expedition;
    if (Capturing || (!Force && (Time<NextSave || Progress.Phase==PondPhase::Flooded))) return;
    if (Turning>0) { if (Force) Flash(TEXT("请等兽首停稳再保存")); return; }
    const auto Stable=OnLoad(Progress);
    const int Zone=Depth();
    const int Station=Zone==1 && GetActorLocation().Y>-4210 ? 0 : Zone;
    uint8 Mask=0;
    for (int I=0;I<6;I++) if (!Below.Foes[I].Mist) Mask|=1<<I;
    TArray<uint8> Data={'J','C',2,uint8(Stable.Phase),uint8(Bells[0].Cleared()+2*Bells[1].Cleared()),
        uint8(Stable.HasWedge),uint8(Stable.PillarReady),uint8(Station)};
    for (int V:Puzzle.Faces) Data.Add(uint8(V));
    // One plus the two masks distinguishes a direct clear from a legacy arrival.
    const int Ending=Record.Won() ? 1+Record.Outcome+(Record.Available<<2) : 0;
    Data.Append({uint8(Puzzle.Large),uint8(Puzzle.Small),Mask,uint8(Won),uint8(Crown.BirdMask()),uint8(Crown.Won()),uint8(Ending)});
    const int Gate=Watch.Mask() | (Cloak && Equipped ? 512 : 0) | (Sluice ? 1024 : 0);
    Data.Add(uint8(Gate)); Data.Add(uint8(Gate>>8));
    const uint32 Mark=FCrc::MemCrc32(Data.GetData(),Data.Num());
    if (!Force && Mark==LastMark) return;

    TArray<uint8> Old;
    const uint32 Serial=Latest(Journal,Old)+1;
    Write(Data,Serial);
    Write(Data,FCrc::MemCrc32(Data.GetData(),Data.Num()));
    const FString Slot=Journal+(Serial%2 ? TEXT("_A") : TEXT("_B"));
    TArray<uint8> Verify;
    const bool OK=Valid(Data) && UGameplayStatics::SaveDataToSlot(Data,Slot,0) &&
        UGameplayStatics::LoadDataFromSlot(Verify,Slot,0) && Verify==Data;
    SaveFailed=!OK;
    if (!OK)
    {
        Flash(TEXT("保存失败  ·  三秒后重试"));
        NextSave=Time+3;
        LastMark=0;
    }
    else
    {
        LastMark=Mark;
        NextSave=0;
        if (Force) Flash(TEXT("旅程已保存"));
    }
    if (OK) UE_LOG(LogTemp,Display,TEXT("JC_SAVE %u floor=%d"),Serial,Station);
}

void ACourtRunner::Recover()
{
    TArray<uint8> D;
    const uint32 Serial=Expedition::Latest(Journal,D);
    if (!Serial) { Flash(TEXT("暂无可恢复的旅程")); return; }
    ReturnToStart(true);
    Progress.Phase=PondPhase(D[3]);
    for (int I=0;I<2;I++) if (D[4]&(1<<I)) Bells[I].Clean(100);
    Progress.HasWedge=Cloak=D[5]!=0;
    Progress.PillarReady=D[6]!=0;
    // Older records awarded the pillar directly. Preserve those journeys.
    Crown.Restore(D[16],D[17]!=0 || Progress.PillarReady);
    for (int I=0;I<4;I++) Puzzle.Faces[I]=D[8+I];
    Puzzle.Large=D[12]; Puzzle.Small=D[13];
    GalleryFlow=Puzzle.Solved() ? 1 : 0;
    if (D[2]==2)
    {
        const int Gate=D[19]+(D[20]<<8);
        Watch.Restore(Gate&511);
        Equipped=(Gate&512)!=0;
        Sluice=(Gate&1024)!=0;
    }
    else Equipped=Cloak;
    for (int I=0;I<6;I++) if (D[14]&(1<<I)) Below.Foes[I].Mist=0;
    if (Below.Won()) Below.Level=2;
    // Earlier prototypes recorded only "reached main hall". Keep those saves playable.
    Won=D[18] && Record.RestoreEnding((D[18]-1)&3,(D[18]-1)>>2);
    Boss=Record;
    Drain=Routes(Progress).MainGate ? 3.5f : 0;
    Sync();
    LastMark=FCrc::MemCrc32(D.GetData(),Expedition::Size(D));
    ReturnToStart(false);
    if (D[7]==1) Pass(Palace::First+FVector(-215,54,0),-90,TEXT("返回镇水前殿"));
    if (D[7]==2) Pass(Palace::Second+FVector(0,1040,20),-90,TEXT("返回引泉回廊"));
    if (D[7]==3)
    {
        DrySpot=Palace::Third+FVector(0,1140,270);
        Pass(DrySpot,-90,TEXT("返回听水潭"));
    }
    Flash(TEXT("已恢复旅程  ·  返回安全点"));
    UE_LOG(LogTemp,Display,TEXT("JC_LOAD %u floor=%d"),Serial,Depth());
}

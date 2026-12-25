#include "Court.h"
#include "WaterPalace.h"
#include "RafterGallery.h"
#include "TempleWalk.h"
#include "GardenEdition.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/Crc.h"
#include "GameFramework/PlayerController.h"
#include "Misc/DateTime.h"
#include "InputCoreTypes.h"

using namespace JinCi;
namespace Expedition
{
    // Two alternating journals. Only a stable phase and a safe floor are stored.
    constexpr int LegacySize=19, GateSize=21, IntroSize=25, Entries=37;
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
    // Version 5 reserves the surface station 3 for the bridge. Keep the
    // exact v4 length, generation and trailer. Earlier games protect v5.
    static bool BridgeRecord(const TArray<uint8>& Data)
    {
        return Size(Data)==Entries && Data[2]==5 && Data[24]==3;
    }
    // A different approach direction at the same landing needs a
    // distinct marker. Old builds protect unknown versions from writes.
    static bool GatewardRecord(const TArray<uint8>& Data)
    {
        return Size(Data)==Entries && Data[2]==6 && Data[24]==4;
    }
    // Transit is staged in B3 in both directions. Remember the departure
    // landing, never the in-flight coordinates. Keep the existing trailer.
    // Codes 5/6 are below/above, 7/8 preserve the same stops with lotus rest.
    static bool LiftRecord(const TArray<uint8>& Data)
    {
        return Size(Data)==Entries && Data[2]==7 && Data[24]>=5 && Data[24]<=8 &&
            Data[3]==3 && Data[7]==0 && (Data[14]&32);
    }
    static bool Valid(const TArray<uint8>& Data)
    {
        const int N=Size(Data);
        if ((N!=LegacySize && N!=GateSize && N!=IntroSize && N!=Entries) || Data[0]!='J' || Data[1]!='C' ||
            Data[2]!=(N==LegacySize ? 1 : N==GateSize ? 2 : N==IntroSize ? 3 : BridgeRecord(Data) ? 5 : GatewardRecord(Data) ? 6 : LiftRecord(Data) ? 7 : 4) ||
            Read(Data,N+4)!=FCrc::MemCrc32(Data.GetData(),N+4)) return false;
        if (N>=IntroSize && (Data[21]>63 || Data[22]>3 || Data[23]>15 ||
            (Data[24]>2 && !LiftRecord(Data) && !GatewardRecord(Data) && (!BridgeRecord(Data) || Data[3]!=3)) ||
            (Data[24] && Data[7]) || (Data[3]!=3 && (Data[21]&56)))) return false;
        if (N>=GateSize)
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
    static bool Newer(const FString& Prefix)
    {
        for (const auto* Suffix : {TEXT("_A"),TEXT("_B"),TEXT("_M"),TEXT("_N")})
        {
            TArray<uint8> D;
            if (UGameplayStatics::DoesSaveGameExist(Prefix+Suffix,0) &&
                UGameplayStatics::LoadDataFromSlot(D,Prefix+Suffix,0) && D.Num()>=3 &&
                D[0]=='J' && D[1]=='C' && D[2]>4 && !BridgeRecord(D) && !GatewardRecord(D) && !LiftRecord(D)) return true;
        }
        return false;
    }
    static uint32 Generation(const TArray<uint8>& Data)
    {
        return Size(Data)==Entries ? Read(Data,33) : 0;
    }
    static uint32 Latest(const FString& Prefix,TArray<uint8>& Best,bool Manual=false)
    {
        uint32 Serial=0;
        Best.Reset();
        for (const TCHAR* Suffix : {Manual ? TEXT("_M") : TEXT("_A"),Manual ? TEXT("_N") : TEXT("_B")})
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

    // Autosaves and manual saves each retain a verified previous copy. The
    // generation changes only on confirmed replacement of a journey.
    static bool Commit(const FString& Prefix,TArray<uint8>& Data,uint32 Seconds,uint32 GenerationId,bool Manual)
    {
        if (Data.Num()!=IntroSize || Newer(Prefix)) return false;
        TArray<uint8> Old;
        const uint32 Serial=Latest(Prefix,Old,Manual)+1;
        if (!Serial) return false;
        Write(Data,Seconds);
        Write(Data,uint32(FDateTime::UtcNow().ToUnixTimestamp()));
        Write(Data,GenerationId);
        Write(Data,Serial);
        Write(Data,FCrc::MemCrc32(Data.GetData(),Data.Num()));
        const FString Slot=Prefix+(Manual ? (Serial%2 ? TEXT("_M") : TEXT("_N")) :
                                          (Serial%2 ? TEXT("_A") : TEXT("_B")));
        TArray<uint8> Verify;
        return Valid(Data) && UGameplayStatics::SaveDataToSlot(Data,Slot,0) &&
            UGameplayStatics::LoadDataFromSlot(Verify,Slot,0) && Verify==Data;
    }

    static uint32 Load(const FString& Prefix,TArray<uint8>& Best,bool Manual)
    {
        if (Newer(Prefix)) return 0;
        TArray<uint8> Auto,Backup;
        const uint32 A=Latest(Prefix,Auto);
        const uint32 B=Latest(Prefix,Backup,true);
        if (B && (!A || Generation(Backup)>Generation(Auto) ||
                  (Manual && Generation(Backup)==Generation(Auto))))
        {
            Best=MoveTemp(Backup);
            return B;
        }
        if (Manual || !A) return 0;
        Best=MoveTemp(Auto);
        return A;
    }

    static FJinCiJourneyCard Describe(const TArray<uint8>& Data)
    {
        FJinCiJourneyCard Card;
        Card.Valid=true;
        Card.Clear=Data[18]!=0;
        const TCHAR* Floor[]={TEXT("献殿"),TEXT("镇水前殿"),TEXT("引泉回廊"),TEXT("听水潭")};
        Card.Place=Data[7]==0 && Data[3]==1 ? TEXT("南廊机关") : Floor[Data[7]];
        if (Data[2]>=3)
        {
            if (LiftRecord(Data)) Card.Place=(Data[24]&1) ? TEXT("听水潭 · 回程台") : TEXT("殿前桥面 · 回程台");
            else if (BridgeRecord(Data)) Card.Place=TEXT("飞梁莲心");
            else if (GatewardRecord(Data)) Card.Place=TEXT("水镜台 · 回第三渠");
            else if (Data[24]) Card.Place=Data[24]==1 ? TEXT("山门听水") : TEXT("水镜台");
            Prologue Pages;
            Pages.Restore(Data[21],Data[22],Data[23]);
            Card.Pages=Pages.Count();
        }
        if (Data[2]>=4)
        {
            const uint32 Seconds=Read(Data,25);
            Card.Elapsed=FString::Printf(TEXT("%02u:%02u:%02u"),Seconds/3600,Seconds/60%60,Seconds%60);
            Card.Stamp=Read(Data,29);
            const auto Local=FDateTime::FromUnixTimestamp(Card.Stamp)+(FDateTime::Now()-FDateTime::UtcNow());
            Card.Date=Local.ToString(TEXT("%Y.%m.%d  %H:%M"));
        }
        else
        {
            Card.Date=TEXT("旧版旅程");
            Card.Elapsed=TEXT("--:--:--");
        }
        return Card;
    }
}

void ACourtRunner::Snapshot(TArray<uint8>& Data) const
{
    const auto Stable=OnLoad(Progress);
    const int Zone=Depth();
    const int Station=Zone==1 && GetActorLocation().Y>-4210 ? 0 : Zone;
    uint8 Mask=0;
    for (int I=0;I<6;I++) if (!Below.Foes[I].Mist) Mask|=1<<I;
    Data={'J','C',4,uint8(Stable.Phase),uint8(Bells[0].Cleared()+2*Bells[1].Cleared()),
        uint8(Stable.HasWedge),uint8(Stable.PillarReady),uint8(Station)};
    for (int V:Puzzle.Faces) Data.Add(uint8(V));
    // One plus the two masks distinguishes a direct clear from a legacy arrival.
    const int Ending=Record.Won() ? 1+Record.Outcome+(Record.Available<<2) : 0;
    Data.Append({uint8(Puzzle.Large),uint8(Puzzle.Small),Mask,uint8(Won),uint8(Crown.BirdMask()),uint8(Crown.Won()),uint8(Ending)});
    const int Gate=Watch.Mask() | (Cloak && Equipped ? 512 : 0) | (Sluice ? 1024 : 0);
    Data.Add(uint8(Gate)); Data.Add(uint8(Gate>>8));
    const bool Lotus=LotusRest && Progress.Phase==PondPhase::Exposed && !WalkIn && !Zone;
    if (Lotus) Data[2]=5;
    const bool Gateward=WalkIn && WalkIn->Visit.Active && WalkIn->Visit.Gateward &&
        GetActorLocation().X>=-21200. && JinCiGarden::Variant().Hanan;
    if (Gateward) Data[2]=6;
    int Entrance=WalkIn ? (Gateward ? 4 : GetActorLocation().X<-21200 ? 1 : 2) : Lotus ? 3 : 0;
    if (Stable.Phase==PondPhase::Exposed && Below.Won() && !WalkIn && !Hall && !Gallery)
    {
        const FVector Foot=GetActorLocation()-FVector(0,0,90);
        const bool AtTop=Riding ? Riding<0 : FVector::Dist(Foot,Palace::Landing)<183.;
        const bool AtBottom=Riding ? Riding>0 : FVector::Dist(Foot,Palace::Third+Palace::Lift)<178.;
        if (Riding || ((AtTop || AtBottom) && Hoist.CanBoard(AtTop)))
        {
            Data[2]=7;
            Data[7]=0;
            Entrance=(AtTop ? 6 : 5)+(LotusRest ? 2 : 0);
        }
    }
    Data.Append({uint8(Intro.Rubbings),uint8(Intro.Clues),uint8(Intro.Lessons),uint8(Entrance)});
}

void ACourtRunner::InitPractice()
{
    // Remember the requested practice entry without overwriting progress on launch.
    PracticeLoft=Gallery!=nullptr;
    Snapshot(PracticeStart);
    LastMark=FCrc::MemCrc32(PracticeStart.GetData(),PracticeStart.Num());
    TArray<uint8> Previous;
    if (Expedition::Load(Journal,Previous,false)) BookGeneration=Expedition::Generation(Previous);
}

bool ACourtRunner::Remember(bool Force,bool Manual)
{
    using namespace Expedition;
    // The entrance itself is progress, even without a lesson or rubbing.
    if (Capturing || (!Force && Time<NextSave)) return false;
    if (Manual) UpdateLotusRest();
    if (Manual && !AtRest())
    {
        Flash(TEXT("请先脱离交锋，在安全点站稳后按 F5"));
        return false;
    }
    if (Turning>0) { if (Force) Flash(TEXT("请等兽首停稳再保存")); return false; }
    TArray<uint8> Data;
    Snapshot(Data);
    const uint32 Mark=FCrc::MemCrc32(Data.GetData(),Data.Num());
    if (!Force && Mark==LastMark) return true;
    const bool OK=Commit(Journal,Data,uint32(ElapsedPlay),BookGeneration,Manual);
    if (Manual)
    {
        Flash(OK ? TEXT("手动记录已保存  ·  按 F8 载入") : TEXT("手动保存失败  ·  请检查可用空间"));
        return OK;
    }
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
    if (OK) UE_LOG(LogTemp,Display,TEXT("JC_SAVE %u floor=%d"),Read(Data,Entries),int(Data[7]));
    return OK;
}

bool ACourtRunner::Recover(bool Manual)
{
    TArray<uint8> D;
    const uint32 Serial=Expedition::Load(Journal,D,Manual);
    if (!Serial)
    {
        Flash(Manual ? TEXT("此旅程没有可用的手动记录") : TEXT("暂无可恢复的旅程"));
        return false;
    }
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
    if (D[2]>=2)
    {
        const int Gate=D[19]+(D[20]<<8);
        Watch.Restore(Gate&511);
        Equipped=(Gate&512)!=0;
        Sluice=(Gate&1024)!=0;
    }
    else Equipped=Cloak;
    if (D[2]>=3) Intro.Restore(D[21],D[22],D[23]);
    for (int I=0;I<6;I++) if (D[14]&(1<<I)) Below.Foes[I].Mist=0;
    if (Below.Won()) Below.Level=2;
    // Earlier prototypes recorded only "reached main hall". Keep those saves playable.
    Won=D[18] && Record.RestoreEnding((D[18]-1)&3,(D[18]-1)>>2);
    Boss=Record;
    Drain=Routes(Progress).MainGate ? 3.5f : 0;
    Sync();
    if (D[2]>=4)
    {
        ElapsedPlay=Expedition::Read(D,25);
        BookGeneration=Expedition::Generation(D);
        // Merely reading a manual record must not replace the autosave.
        LastMark=FCrc::MemCrc32(D.GetData(),Expedition::IntroSize);
    }
    const bool AtLift=Expedition::LiftRecord(D);
    LotusRest=Expedition::BridgeRecord(D) || (AtLift && D[24]>=7);
    ReturnToStart(false);
    Hoist.Upper=AtLift && !(D[24]&1);
    if (AtLift)
    {
        if (D[24]&1)
        {
            DrySpot=Palace::Third+Palace::Lift;
            Pass(DrySpot,90,TEXT("返回听水潭回程台"));
        }
        else Pass(Palace::Landing,0,TEXT("返回殿前回程台"));
    }
    else if (D[2]>=3 && D[24] && !LotusRest)
    {
        OpenApproach(false);
        if (WalkIn && Expedition::GatewardRecord(D))
        {
            // OpenApproach set the page anchors. Start measuring reversal
            // at this landing and let the player face the puppet to retry.
            auto& Visit=WalkIn->Visit;
            Visit.Active=Visit.Gateward=Visit.Rejoined=true;
            Visit.West=-20370.;
            Pass({Visit.West,0,3600},0,TEXT("返回水镜台  ·  沿石道可回第三渠"));
        }
        else if (WalkIn && D[24]==2) Pass({-20370,0,3600},0,TEXT("返回水镜台"));
    }
    if (D[7]==1) Pass(Palace::First+FVector(-215,54,0),-90,TEXT("返回镇水前殿"));
    if (D[7]==2) Pass(Palace::Second+FVector(0,1040,20),-90,TEXT("返回引泉回廊"));
    if (D[7]==3)
    {
        DrySpot=Palace::Third+FVector(0,1140,270);
        Pass(DrySpot,-90,TEXT("返回听水潭"));
    }
    Flash(Manual ? TEXT("已载入手动记录  ·  返回安全点") : TEXT("已恢复旅程  ·  返回安全点"));
    UE_LOG(LogTemp,Display,TEXT("JC_LOAD %u floor=%d"),Serial,Depth());
    return true;
}

bool ACourtRunner::VerifyPriorJournals() const
{
#if !UE_BUILD_SHIPPING
    using namespace Expedition;
    for (int Version : {1,2,3})
    {
        const int N=Version==1 ? LegacySize : Version==2 ? GateSize : IntroSize;
        // Construct both previous layouts independently. Never write to an actual slot.
        TArray<uint8> Data;
        Data.SetNumZeroed(N);
        Data[0]='J'; Data[1]='C'; Data[2]=uint8(Version); Data[3]=3; Data[4]=3;
        Data[6]=1; Data[15]=1;
        if (Version==3) { Data[21]=63; Data[22]=3; Data[23]=15; Data[24]=2; }
        if (Version>=2) { Data[17]=1; Data[18]=11; Data[19]=4; Data[20]=4; }
        Write(Data,5678);
        Write(Data,FCrc::MemCrc32(Data.GetData(),Data.Num()));
        if (!Valid(Data) || Read(Data,Size(Data))!=5678) return false;
        Data[4]^=1;
        if (Valid(Data)) return false;
    }
    // Verify the location marker independently of the record checksum.
    for (int Version : {4,5})
    {
        TArray<uint8> D;
        D.SetNumZeroed(Entries);
        D[0]='J'; D[1]='C'; D[2]=Version; D[3]=3; D[4]=3; D[24]=Version==5 ? 3 : 0;
        Write(D,91);
        Write(D,FCrc::MemCrc32(D.GetData(),D.Num()));
        if (!Valid(D) || BridgeRecord(D)!=(Version==5)) return false;
        if (Version==5 && Describe(D).Place!=TEXT("飞梁莲心")) return false;
        for (int Field : {2,3,7,24})
        {
            auto Bad=D;
            if (Field==2) Bad[2]=Version==5 ? 4 : 5;
            if (Field==3) Bad[3]=0;
            if (Field==7) Bad[7]=Version==5 ? 1 : 4;
            if (Field==24) Bad[24]=Version==5 ? 2 : 3;
            Bad.SetNum(Entries+4);
            Write(Bad,FCrc::MemCrc32(Bad.GetData(),Bad.Num()));
            if (Valid(Bad)) return false;
        }
    }
    for (int Phase : {0,3})
    {
        TArray<uint8> D;
        D.SetNumZeroed(Entries);
        D[0]='J'; D[1]='C'; D[2]=6; D[3]=Phase; D[4]=Phase; D[23]=3; D[24]=4;
        Write(D,98);
        Write(D,FCrc::MemCrc32(D.GetData(),D.Num()));
        if (!Valid(D) || !GatewardRecord(D) || Describe(D).Place!=TEXT("水镜台 · 回第三渠")) return false;
        for (int Field : {2,7,23,24})
        {
            auto Bad=D;
            Bad[Field]=Field==2 ? 4 : Field==7 ? 1 : Field==23 ? 16 : 2;
            Bad.SetNum(Entries+4);
            Write(Bad,FCrc::MemCrc32(Bad.GetData(),Bad.Num()));
            if (Valid(Bad)) return false;
        }
    }
    for (int Stop : {5,6,7,8})
    {
        TArray<uint8> D;
        D.SetNumZeroed(Entries);
        D[0]='J'; D[1]='C'; D[2]=7; D[3]=3; D[4]=3; D[24]=Stop;
        D[9]=2; D[10]=3; D[11]=1; D[12]=4; D[13]=3; D[14]=32;
        Write(D,100);
        Write(D,FCrc::MemCrc32(D.GetData(),D.Num()));
        const TCHAR* Place=(Stop&1) ? TEXT("听水潭 · 回程台") : TEXT("殿前桥面 · 回程台");
        if (!Valid(D) || !LiftRecord(D) || Describe(D).Place!=Place) return false;
        for (int Field : {2,3,7,14,24})
        {
            auto Bad=D;
            Bad[Field]=Field==2 ? 4 : Field==7 ? 3 : Field==24 ? 9 : 0;
            Bad.SetNum(Entries+4);
            Write(Bad,FCrc::MemCrc32(Bad.GetData(),Bad.Num()));
            if (Valid(Bad)) return false;
        }
    }
    UE_LOG(LogTemp,Display,TEXT("JC_HUITAI_RECORD docks=4 invalid=20"));
    UE_LOG(LogTemp,Display,TEXT("JC_HANAN_RECORD stations=2 invalid=8"));
    UE_LOG(LogTemp,Display,TEXT("JC_GUILIAN_RECORD compatible=4,5 invalid=8"));
    UE_LOG(LogTemp,Display,TEXT("JC_PRIOR_JOURNAL versions=1,2,3"));
#endif
    return true;
}

FString ACourtRunner::JournalName(int Id) const
{
    // Slot one retains its historic name so existing games remain visible.
    return Id ? Profile+FString::Printf(TEXT("_Journey%d"),Id+1) : Profile;
}

void ACourtRunner::ListJourneys(bool DuringPlay)
{
    using namespace Expedition;
    FromPlay=DuringPlay;
    ContinueMenu=true;
    AskRestart=false;
    MessageFor=0;
    Cursor=DuringPlay ? CurrentBook : 0;
    int FirstValid=-1,Empty=-1;
    for (int Id=0;Id<3;Id++)
    {
        const FString Prefix=JournalName(Id);
        auto& Card=Cards[Id];
        Card={};
        TArray<uint8> D;
        if (Newer(Prefix))
        {
            Card.Newer=Card.Damaged=true;
            continue;
        }
        if (Load(Prefix,D,false))
        {
            Card=Describe(D);
            if (FirstValid<0 || Cards[FirstValid].Stamp<Card.Stamp) FirstValid=Id;
            if (Load(Prefix,D,true))
            {
                const auto M=Describe(D);
                Card.Manual=true;
                Card.ManualDetail=FString::Printf(TEXT("%s    %d / 6    %s"),*M.Place,M.Pages,*M.Date);
            }
        }
        else
        {
            for (const auto* Suffix : {TEXT("_A"),TEXT("_B"),TEXT("_M"),TEXT("_N")})
                if (UGameplayStatics::DoesSaveGameExist(Prefix+Suffix,0)) Card.Damaged=true;
            if (!Card.Damaged && Empty<0) Empty=Id;
        }
    }
    if (!DuringPlay) Cursor=FirstValid>=0 ? FirstValid : FMath::Max(0,Empty);
}

bool ACourtRunner::SelectJourney(bool Manual,bool Start)
{
    using namespace Expedition;
    const FString Prefix=Practice ? Journal : JournalName(Cursor);
    if (Newer(Prefix)) { Flash(TEXT("记录来自新版游戏，请先升级")); return false; }
    if (Start)
    {
        if (!AskRestart && (Cards[Cursor].Valid || Cards[Cursor].Damaged)) return false;
        // Keep the active world intact until a fresh checkpoint can be read back.
        TArray<uint8> Old,Other;
        Latest(Prefix,Old);
        Latest(Prefix,Other,true);
        const uint32 Fresh=FMath::Max(Generation(Old),Generation(Other))+1;
        TArray<uint8> Blank;
        Blank.SetNumZeroed(IntroSize);
        Blank[0]='J'; Blank[1]='C'; Blank[2]=4;
        Shrine NewShrine;
        for (int I=0;I<4;I++) Blank[8+I]=uint8(NewShrine.Faces[I]);
        Blank[24]=1;
        if (Practice) Blank=PracticeStart;
        if (!Fresh || !Commit(Prefix,Blank,0,Fresh,false))
        {
            Flash(TEXT("无法写入新记录，原旅程已保留"));
            return false;
        }
    }
    const FString Previous=Journal;
    Journal=Prefix;
    if (!Recover(Manual)) { Journal=Previous; return false; }
    CurrentBook=Cursor;
    FromPlay=false;
    if (Start && Practice && PracticeLoft) OpenLoft();
    if (Start && Practice && FinalOnly) ConfirmHall();
    if (Start) Flash(Practice ? TEXT("练习重开") : TEXT("山门听水  ·  上游还有钟声"));
    return true;
}

bool ACourtRunner::JourneyControls(APlayerController& PC)
{
    if (!AskRestart && !ContinueMenu) return false;
    auto Tap=[&](FKey K)
    {
        if (PC.WasInputKeyJustPressed(K)) return true;
        if (K==EKeys::E) return Pad.Accept || PC.WasInputKeyJustPressed(EKeys::Enter);
        if (K==EKeys::R) return Pad.Cancel || PC.WasInputKeyJustPressed(EKeys::Escape);
        if (K==EKeys::Up) return Pad.NavY<0;
        if (K==EKeys::Down) return Pad.NavY>0;
        if (K==EKeys::P) return Pad.Extra;
        return K==EKeys::M && Pad.Interact;
    };
    if (AskRestart)
    {
        if (Tap(EKeys::R) || Tap(EKeys::Tab)) { AskRestart=false; MessageFor=0; }
        else if (Tap(EKeys::E)) SelectJourney(false,true);
        return true;
    }
    if (FromPlay && (Tap(EKeys::R) || Tap(EKeys::Tab)))
    {
        FromPlay=ContinueMenu=false;
        MessageFor=0;
        return true;
    }
    if (Tap(EKeys::Up) || Tap(EKeys::Down))
    {
        Cursor=(Cursor+(Tap(EKeys::Up) ? 2 : 1))%3;
        MessageFor=0;
        return true;
    }
    const auto& Card=Cards[Cursor];
    const bool ManualKey=PC.WasInputKeyJustPressed(EKeys::M) || PC.WasInputKeyJustPressed(EKeys::F8);
    if (Card.Newer)
    {
        if (Tap(EKeys::P) || Tap(EKeys::E) || ManualKey || Tap(EKeys::F9)) Flash(TEXT("请先升级游戏，再读取这段旅程"));
        return true;
    }
    if (Tap(EKeys::P) && (Card.Valid || Card.Damaged)) { AskRestart=true; MessageFor=0; }
    else if ((ManualKey || Tap(EKeys::M)) && Card.Manual) SelectJourney(true,false);
    else if (ManualKey) Flash(TEXT("此旅程没有可用的手动记录"));
    else if (Tap(EKeys::E) || Tap(EKeys::F9))
    {
        if (Card.Damaged) Flash(TEXT("记录损坏，按 P 可重开此旅程"));
        else if (Card.Valid || Tap(EKeys::E)) SelectJourney(false,!Card.Valid);
        else Flash(TEXT("暂无自动档，按 E 开始旅程"));
    }
    return true;
}

bool ACourtRunner::VerifyBooks()
{
#if !UE_BUILD_SHIPPING
    // Every destructive corruption case runs under its own temporary prefix.
    if (!Testing || !WalkIn || !AtRest() || !Intro.Epilogue(Won)) return false;
    Profile=FString(TEXT("JinCi_JourneyTest_"))+FGuid::NewGuid().ToString();
    Journal=JournalName(0);
    auto Exercise=[&]()
    {
        ElapsedPlay=3662;
        if (!Remember(true) || !Remember(true,true)) return false;
        Locked=23;
        if (Remember(true,true)) return false;
        Locked=-1;
        Intro.Learn(1);
        if (!Remember(true,true) || !Remember()) return false;
        // Damage the newest manual copy. Continue must still use the newest
        // auto record, while M must use the previous valid manual copy.
        if (!UGameplayStatics::SaveDataToSlot(TArray<uint8>{1,2,3},Journal+TEXT("_N"),0)) return false;
        ListJourneys(false);
        if (Cursor!=0 || !Cards[0].Manual || !Cards[0].Clear || Cards[0].Pages!=6 ||
            Cards[0].Elapsed!=TEXT("01:01:02") || Cards[1].Valid || Cards[2].Valid) return false;
        if (!SelectJourney(false,false) || !Intro.Knows(1) || !Won) return false;
        ListJourneys(true);
        if (!SelectJourney(true,false) || Intro.Knows(1) || !Intro.Knows(0) || !Won) return false;
        if (Remember(true,true)) return false; // The pawn hasn't landed.
        ListJourneys(true);
        Cursor=1;
        if (!SelectJourney(false,true) || Won || Intro.Count() || !WalkIn) return false;
        Intro.Note(0);
        if (!Remember()) return false;
        ListJourneys(true);
        Cursor=2;
        if (!SelectJourney(false,true) || Intro.Count()) return false;
        Intro.Note(1); Intro.Note(2);
        if (!Remember()) return false;
        ListJourneys(true);
        if (Cards[0].Pages!=6 || Cards[1].Pages!=1 || Cards[2].Pages!=2) return false;
        Cursor=0;
        if (SelectJourney(false,true)) return false;
        AskRestart=true;
        if (!SelectJourney(false,true) || Intro.Count() || Won || Recover(true)) return false;
        ListJourneys(true);
        if (Cards[0].Manual || Cards[0].Clear || Cards[1].Pages!=1 || Cards[2].Pages!=2) return false;
        Cursor=2;
        if (!SelectJourney(false,false) || Intro.Rubbings!=6) return false;
        // No lessons, clues, or pages. Both transitions must leave a checkpoint.
        Intro={};
        CloseApproach();
        ReturnToStart(false);
        if (!Remember() || !Recover() || WalkIn || Intro.Count()) return false;
        OpenApproach(true);
        if (!Remember() || !Recover() || !WalkIn || GetActorLocation().X<=-21200 ||
            Intro.Lessons || Intro.Rubbings || Intro.Clues) return false;

        // A newer save in a mixed-version pair must survive even an explicit restart.
        const FString Protected=JournalName(1)+TEXT("_B");
        TArray<uint8> Future={'J','C',5,42},Check;
        if (!UGameplayStatics::SaveDataToSlot(Future,Protected,0)) return false;
        ListJourneys(true);
        Cursor=1;
        AskRestart=true;
        if (!Cards[1].Newer || SelectJourney(false,true) || !UGameplayStatics::LoadDataFromSlot(Check,Protected,0) ||
            Check!=Future) return false;
        Practice=true;
        for (int Mode=0;Mode<3;Mode++)
        {
            ReturnToStart(true);
            if (Mode)
            {
                Progress.Phase=PondPhase::Exposed;
                Bells[0].Clean(100); Bells[1].Clean(100);
                Drain=3.5f;
                Sync();
                if (Mode==1) Pass(Palace::First+FVector(136,190,0),-90,TEXT("练习回归"));
                else OpenLoft();
            }
            const uint32 Previous=Expedition::Latest(Journal,Check);
            InitPractice();
            if (!Remember() || Expedition::Latest(Journal,Check)!=Previous || BookGeneration==0) return false;
            AskRestart=true;
            if (!SelectJourney(false,true) || WalkIn || (Mode==1)!=(Depth()==1) ||
                (Mode==2)!=(Gallery!=nullptr) || (Mode>0)!=Routes(Progress).MainGate) return false;
        }
        UE_LOG(LogTemp,Display,TEXT("JC_PRACTICE_RESET entries=3 launch_preserves=1 future_guard=1"));
        return true;
    };
    const bool Passed=Exercise();
    for (int Id=0;Id<3;Id++)
        for (const auto* Suffix : {TEXT("_A"),TEXT("_B"),TEXT("_M"),TEXT("_N")})
            if (UGameplayStatics::DoesSaveGameExist(JournalName(Id)+Suffix,0))
                UGameplayStatics::DeleteGameInSlot(JournalName(Id)+Suffix,0);
    if (!Passed) return false;
    UE_LOG(LogTemp,Display,TEXT("JC_BOOKS slots=3 manual_fallback=1 overwrite=guarded empty_path=1"));
#endif
    return true;
}

#include "TempleWalk.h"
#include "GardenEdition.h"
#include "PilgrimVisual.h"
#include "Engine/Texture2D.h"
#include "Math/Float16Color.h"
#include "Misc/App.h"
#include "RHITypes.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "ProceduralMeshComponent.h"

namespace ListeningGrove
{
    const FVector Up(0,0,1);
    struct FFans
    {
        FProcMeshSection Mesh;
        FRandomStream Stream{82014};
        int Leaves=0;
        double Pick(double A,double B) { return A+(B-A)*Stream.GetFraction(); }

        void Fan(FVector P,double Angle,double L)
        {
            const FVector Ahead(FMath::Cos(Angle),FMath::Sin(Angle),0.),Side(-Ahead.Y,Ahead.X,0.);
            const FVector2D Seed(Pick(0,30),Pick(0,35));
            const double Twist=Pick(-.41,.41),Cup=Pick(.11,.32),Span=Pick(.93,1.38);
            const double Split=Pick(.12,.40);
            const FLinearColor Gold=FLinearColor::FromSRGBColor(FColor::FromHex(
                Pick(0,1)<.21 ? TEXT("B26B26") : Pick(0,1)<.39 ? TEXT("F2A22D") : TEXT("EFC448")));
            const auto Dye=Gold*float(Pick(.67,1.04));
            auto Put=[&](FVector Q,FVector Normal,double U,double V,float Light)
            {
                FProcMeshVertex& Vert=Mesh.ProcVertexBuffer.AddDefaulted_GetRef();
                Vert.Position=Q;
                Vert.Normal=Normal.GetSafeNormal();
                Vert.Tangent=FProcMeshTangent((Side-Vert.Normal*FVector::DotProduct(Side,Vert.Normal)).GetSafeNormal(),false);
                Vert.UV0={U,V};
                Vert.UV1={P.X,P.Y};
                Vert.UV2=Seed;
                Vert.Color=(Dye*Light).ToFColor(false);
                Mesh.SectionLocalBox+=Q;
            };
            // The petiole lies on the stone. Fan ribs turn up and out from a
            // common shoulder. The split and curled tips vary on each leaf.
            const int K=Mesh.ProcVertexBuffer.Num();
            Put(P-Ahead*(L*.66)-Side*.069,Up,-.02,0.,.42f);
            Put(P-Ahead*(L*.66)+Side*.069,Up,.02,0.,.52f);
            Put(P+Ahead*.25-Side*.12,Up,-.02,.06,.66f);
            Put(P+Ahead*.25+Side*.12,Up,.02,.06,.76f);
            // Match GardenLife's clockwise front faces. The two-sided
            // foliage shader flips shading normals on the underside.
            Mesh.ProcIndexBuffer.Append({K,K+3,K+2,K,K+1,K+3});
            Put(P,Up,0.,.02,.65f);
            constexpr int Ribs=14;
            for (int Row=1; Row<=3; ++Row)
            {
                const double T=Row/3.;
                for (int I=0; I<=Ribs; ++I)
                {
                    const double U=2.*I/Ribs-1.;
                    const double A=Span*U+.12*Twist;
                    const double Flute=FMath::Sin(2.46*I+Seed.Y);
                    const double Cleft=I==Ribs/2 ? Split : 0.;
                    const double R=L*T*(1.-.24*U*U+.029*Flute+.12*Twist*U-T*T*Cleft);
                    const FVector Rad=Ahead*FMath::Cos(A)+Side*FMath::Sin(A);
                    const double Rise=Cup*FMath::Square(U+Twist)+.056*(1.+Flute);
                    const FVector Q=P+Rad*R+Up*(R*T*Rise+L*T*(1.-T)*.14);
                    const FVector Normal=Up-Rad*(2.*T*Rise)-Side*(2.*Cup*T*(U+Twist));
                    Put(Q,Normal,U,T,float(.73+.23*T+.09*Flute+.054*U));
                    if (I)
                    {
                        const int Q1=Mesh.ProcVertexBuffer.Num()-1;
                        if (Row==1) Mesh.ProcIndexBuffer.Append({K+4,Q1,Q1-1});
                        else
                        {
                            const int Q0=Q1-Ribs-1;
                            Mesh.ProcIndexBuffer.Append({Q0-1,Q1,Q1-1,Q0-1,Q0,Q1});
                        }
                    }
                }
            }
            ++Leaves;
        }

        void Drift()
        {
            // Keep the raised lotus and guide studs legible. Match the
            // underlying Tongqin instances' sub-centimetre settlement.
            for (int I=0; I<5; ++I)
            for (int J=0; J<4; ++J)
            {
                const int N=Stream.RandRange(3,7);
                for (int K=0; K<N; ++K)
                {
                    const double X=(I-2)*72.+Pick(-23.,23.);
                    const double Y=J*99.+(Stream.GetFraction()<.5 ? -1. : 1.)*Pick(28.,39.);
                    const double A=Pick(-3.14,3.14),Length=Pick(4.6,8.1);
                    Fan({X,Y,3.27-.08*((I*7+J*3)%6)},A,Length);
                }
            }
            // Little wakes of leaves against the edges, densest on the
            // northern tree side. Keep the approach and all collisions free.
            for (int I=0; I<23; ++I)
            {
                const bool Ends=I>=13;
                const double X=Ends ? Pick(-196.,196.) : (I%3 ? -1. : 1.)*Pick(213.,255.);
                const double Y=Ends ? (I%4 ? Pick(382.,441.) : Pick(-126.,-80.)) : Pick(-42.,325.);
                const int N=Stream.RandRange(4,10);
                for (int K=0; K<N; ++K)
                {
                    const double A=Pick(-3.14,3.14),Length=Pick(4.4,8.6);
                    const double DX=Pick(-20.,20.),DY=Pick(-29.,29.);
                    Fan({X+DX,Y+DY,.18+.022*K},A,Length);
                }
            }
        }
    };
}

void ATempleWalk::SetFans()
{
    auto* Source=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Tingwa/M_TingqiuFan.M_TingqiuFan"));
    if (!Source) return;
    FallenFans=UMaterialInstanceDynamic::Create(Source,this);
    if (!FallenFans) return;
    ListeningGrove::FFans F;
    F.Drift();
    F.Mesh.SectionLocalBox=F.Mesh.SectionLocalBox.ExpandBy(14.);
    auto* Cover=NewObject<UProceduralMeshComponent>(this);
    Cover->SetupAttachment(RootComponent);
    Cover->SetRelativeTransform(FTransform(FVector(JinCi::ListeningTiles::X(0),JinCi::ListeningTiles::Y(0),3600.))
        .GetRelativeTransform(GetActorTransform()));
    Cover->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Cover->SetGenerateOverlapEvents(false);
    Cover->SetCanEverAffectNavigation(false);
    Cover->SetCastShadow(true);
    Cover->SetMaterial(0,FallenFans);
    Cover->SetProcMeshSection(0,F.Mesh);
    Cover->RegisterComponent();
    Parts.Add(Cover);
    if (JinCiGarden::Variant().Xinglu) SetRoadFans(Source);
    UE_LOG(LogTemp,Display,TEXT("JC_TINGQIU leaves=%d triangles=%d material=%s shadow=%d collision=%d"),
        F.Leaves,F.Mesh.ProcIndexBuffer.Num()/3,*Source->GetName(),int(Cover->CastShadow),int(Cover->GetCollisionEnabled()));
}

void ATempleWalk::UpdateFans(int Changed)
{
    static const FName Names[]={TEXT("Step0"),TEXT("Step1"),TEXT("Step2"),TEXT("Step3"),TEXT("Step4"),TEXT("Step5")};
    for (int I=0; I<6; ++I)
    {
        if (!(Changed & (1<<I))) continue;
        const auto& W=EchoSteps.Wave[I];
        FallenFans->SetVectorParameterValue(Names[I],FLinearColor(W.X,W.Y,W.Lift(),0));
    }
}

void ATempleWalk::SetRoadFans(UMaterialInterface* Source)
{
    ListeningGrove::FFans F;
    F.Stream.Initialize(48173);
    // A broken windrow leads from the ginkgo skirt onto seven raised lanes.
    // Leave the brass edges, lamp base, channel caps and curb unobstructed.
    auto Place=[&](double X,double Y,double Angle,double L)
    {
        const double Side=FMath::Abs(Y);
        if (FMath::Abs(X)>507. || Side>1175. || (Side>436. && Side<538.) ||
            (Side>538. && std::hypot(X+380.,Side-603.)<108.)) return;
        for (const auto& Root:FanRoots)
            if (FVector2D::DistSquared(Root,{X,Y})<32.) return;
        const double Z=Side>538. ? .095 : 1.49;
        FanRoots.Add({X,Y});
        const int First=F.Mesh.ProcVertexBuffer.Num();
        F.Fan({X,Y,Z},Angle,L);
        for (int I=First;I<F.Mesh.ProcVertexBuffer.Num();++I)
        {
            auto& V=F.Mesh.ProcVertexBuffer[I];
            V.UV3={V.Position.X-X,V.Position.Y-Y};
        }
    };
    // Individually curled overlapping fans along the tree side. Progressively
    // smaller groups and larger gaps across the centre of the stone path.
    for (int I=0;I<56;++I)
    {
        const bool Edge=I>=44;
        const double T=(I+F.Pick(0.,1.))/44.;
        const double Y=Edge ? (I<53 ? -401. : 395.) : -1160.+T*1582.;
        const double X=Edge ? F.Pick(-434.,427.) : -256.+T*487.+98.*FMath::Sin(10.*T)+F.Pick(-108.,108.);
        const int Count=Edge ? 12 : Y< -250. ? 10 : Y<160. ? 6 : 4;
        const double A=F.Pick(-1.,3.7);
        for (int K=0;K<Count;++K)
        {
            const double U=X+F.Pick(-72.,72.),V=Y+F.Pick(-33.,33.);
            const double Angle=A+F.Pick(-1.9,1.9),Length=F.Pick(5.3,9.8);
            Place(U,V,Angle,Length);
        }
    }
    using Flight=JinCi::FLuodi;
    if (JinCiGarden::Variant().Luodi && FanRoots.Num()<=Flight::Width)
    {
        auto* Finish=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Tingwa/M_LuodiFan.M_LuodiFan"));
        auto* MID=Finish ? UMaterialInstanceDynamic::Create(Finish,this) : nullptr;
        TArray<uint8> Blank;
        Blank.SetNumZeroed(Flight::Width*sizeof(FFloat16Color));
        auto* Map=MID ? UTexture2D::CreateTransient(Flight::Width,1,PF_FloatRGBA,NAME_None,Blank) : nullptr;
        if (Map)
        {
            Map->SRGB=false;
            Map->NeverStream=true;
            Map->Filter=TF_Nearest;
            Map->AddressX=TA_Clamp;
            Map->AddressY=TA_Clamp;
            Map->UpdateResource();
            MID->SetTextureParameterValue(TEXT("LeafFlight"),Map);
            if (MID->K2_GetTextureParameterValue(TEXT("LeafFlight"))==Map)
            {
                LeafFlight=Map;
                RoadFans=MID;
                Source=Finish;
                Landing.SetNum(FanRoots.Num());
                // Use one texel for all vertices emitted at the same anchor.
                int Id=-1;
                for (auto& V:F.Mesh.ProcVertexBuffer)
                {
                    if (Id<0 || V.UV1!=FanRoots[Id]) ++Id;
                    check(FanRoots.IsValidIndex(Id) && V.UV1==FanRoots[Id]);
                    V.UV1={(Id+.5)/Flight::Width,.5};
                }
                check(Id+1==FanRoots.Num());
            }
        }
    }
    if (!RoadFans) RoadFans=UMaterialInstanceDynamic::Create(Source,this);
    if (!RoadFans) return;
    F.Mesh.SectionLocalBox=F.Mesh.SectionLocalBox.ExpandBy(LeafFlight ? 55. : 15.);
    auto* Cover=NewObject<UProceduralMeshComponent>(this);
    Cover->SetupAttachment(RootComponent);
    Cover->SetRelativeTransform(FTransform(FVector(JinCi::FXinglu::Origin,0,3600.)).GetRelativeTransform(GetActorTransform()));
    Cover->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Cover->SetGenerateOverlapEvents(false);
    Cover->SetCanEverAffectNavigation(false);
    Cover->SetCastShadow(true);
    Cover->SetCullDistance(5200.f);
    Cover->SetMaterial(0,RoadFans);
    Cover->SetProcMeshSection(0,F.Mesh);
    Cover->RegisterComponent();
    Parts.Add(Cover);
    UE_LOG(LogTemp,Display,TEXT("JC_XINGLU leaves=%d triangles=%d material=%s shadow=%d collision=%d"),
        F.Leaves,F.Mesh.ProcIndexBuffer.Num()/3,*Source->GetName(),int(Cover->CastShadow),int(Cover->GetCollisionEnabled()));
}

void ATempleWalk::PublishLeaves()
{
    if (!LeafFlight || !FApp::CanEverRender() || !LeafFlight->GetResource()) return;
    constexpr int Width=JinCi::FLuodi::Width;
    constexpr int Pitch=Width*sizeof(FFloat16Color);
    static const FUpdateTextureRegion2D Region(0,0,0,0,Width,1);
    auto* Values=new FFloat16Color[Width];
    for (int I=0;I<Landing.Num();++I)
    {
        const auto& P=Landing[I].Now;
        Values[I]=FFloat16Color(FLinearColor(P.X,P.Y,P.Z,P.Turn));
    }
    for (int I=Landing.Num();I<Width;++I) Values[I]=FFloat16Color(FLinearColor::Transparent);
    LeafFlight->UpdateTextureRegions(0,1,&Region,Pitch,sizeof(FFloat16Color),reinterpret_cast<uint8*>(Values),
        [](uint8* Bytes,const FUpdateTextureRegion2D*){ delete[] reinterpret_cast<FFloat16Color*>(Bytes); });
}

#if !UE_BUILD_SHIPPING
void ATempleWalk::StartLeafTake()
{
    if (!LeafFlight) return;
    for (auto& Leaf:Landing) Leaf={};
    LeafReturn=0;
    Airborne=false;
    LeafSteps={};
    PublishLeaves();
}
#endif

void ATempleWalk::BrushFans(const FPilgrimVisual& Pose,FVector At,FVector Travel,double Dt,bool Walking,bool Slow)
{
    if (!RoadFans || !(Dt>0.)) return;
    using Road=JinCi::FXinglu;
    int Changed=LeafSteps.Tick(Dt);
    const bool Near=FMath::Abs(At.X-Road::Origin)<633. && At.Y> -1300. && At.Y<571. && FMath::Abs(At.Z-3692.)<5.;
    if (!Near) LeafSteps.Show=0.;
    if (!LeafSteps.Show) LeafReturn=0;
    const FVector Direction=Travel.GetSafeNormal2D();
    for (int Foot=0;Foot<2;++Foot)
    {
        FVector Ankle=FVector::ZeroVector;
        float Yaw=0;
        const bool Down=Near && Walking && Pose.PlantedFoot(Foot,Ankle,Yaw) &&
            FVector::DistSquared2D(Ankle,At)<1600.;
        const FVector2D P(Ankle.X-Road::Origin,Ankle.Y);
        if (!LeafSteps.Strike(Foot,Down,P.X,P.Y)) continue;
        double Gap=58.*58.;
        int Moved=0,Prior=0;
        for (int I=0;I<FanRoots.Num();++I)
        {
            const auto& R=FanRoots[I];
            if (!LeafFlight)
            {
                Gap=FMath::Min(Gap,FVector2D::DistSquared(R,P));
                continue;
            }
            auto& L=Landing[I];
            const double D=FVector2D::DistSquared(R+FVector2D(L.Now.X,L.Now.Y),P);
            if (D>=58.*58.) continue;
            Gap=FMath::Min(Gap,D);
            if (D<40.*40. && L.Returning(Direction.X,Direction.Y)) ++Prior;
            if (L.Launch(I,R.X,R.Y,P.X,P.Y,Direction.X,Direction.Y,Slow)) ++Moved;
        }
        if (Gap>=58.*58.) continue;
        const int Slot=LeafSteps.Kick(P.X,P.Y,Slow);
        Changed|=1<<Slot;
        if (Moved) Airborne=true;
        if (Prior>=2 && FMath::Abs(Direction.X)>.7) LeafReturn=Direction.X>0 ? 1 : -1;
        else if (LeafReturn*Direction.X<=0.) LeafReturn=0;
#if !UE_BUILD_SHIPPING
        if (FParse::Param(FCommandLine::Get(),TEXT("JinCiLuodiStudy")))
            UE_LOG(LogTemp,Display,TEXT("JC_LUODI_CONTACT moved=%d prior=%d back=%d"),Moved,Prior,LeafReturn);
        if (FParse::Param(FCommandLine::Get(),TEXT("JinCiXingluStudy")))
            UE_LOG(LogTemp,Display,TEXT("JC_XINGLU_KICK foot=%d x=%.2f y=%.2f gap=%.2f power=%.2f hint=%d"),
                Foot,Ankle.X,Ankle.Y,FMath::Sqrt(Gap),LeafSteps.Wave[Slot].Power,LeafSteps.Hint());
#endif
    }
    if (LeafFlight)
    {
        if (!Airborne) return;
        Airborne=false;
        for (auto& L:Landing)
        {
            L.Tick(Dt);
            Airborne|=L.Flying();
        }
        PublishLeaves();
#if !UE_BUILD_SHIPPING
        if (!Airborne && FParse::Param(FCommandLine::Get(),TEXT("JinCiLuodiStudy")))
        {
            double Far=0.,High=0.;
            int Marked=0;
            for (const auto& L:Landing)
            {
                const double D=std::hypot(L.Now.X,L.Now.Y);
                Far=FMath::Max(Far,D);
                High=FMath::Max(High,L.Now.Z);
                if (D>1.) ++Marked;
            }
            UE_LOG(LogTemp,Display,TEXT("JC_LUODI_SETTLED moved=%d far=%.2f height=%.2f"),Marked,Far,High);
        }
#endif
        return;
    }
    if (!Changed) return;
#if !UE_BUILD_SHIPPING
    static const bool Still=FParse::Param(FCommandLine::Get(),TEXT("JinCiStillXinglu"));
    if (Still) return;
#endif
    static const FName Names[]={TEXT("Step0"),TEXT("Step1"),TEXT("Step2"),TEXT("Step3"),TEXT("Step4"),TEXT("Step5")};
    for (int I=0;I<6;++I)
    {
        if (!(Changed&(1<<I))) continue;
        const auto& W=LeafSteps.Wave[I];
        RoadFans->SetVectorParameterValue(Names[I],FLinearColor(W.X,W.Y,W.Lift(),0));
    }
}

const TCHAR* ATempleWalk::LeafHint() const
{
    if (LeafReturn && LeafSteps.Show>0.)
        return LeafReturn<0 ? TEXT("踏回旧叶迹  ·  正返回第一渠") : TEXT("踏回旧叶迹  ·  正前往第二渠");
    switch (LeafSteps.Hint())
    {
        case 1: return TEXT("脚步扬起了落叶  ·  按住 Ctrl 缓行");
        case 2: return TEXT("轻步穿过落叶  ·  再轻踏一步");
        case 3: return TEXT("步履轻柔  ·  到听瓦碑可练习缓行");
        default: return nullptr;
    }
}

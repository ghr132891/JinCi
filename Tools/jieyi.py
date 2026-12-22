"""Thin water, reflected timber and sedge pockets below the folded stair."""

# Fixed centres from InstallZhejie, all distances in centimetres. Fading
# before the 98 cm bisector avoids a seam between opposite footings.
domain = """
float2 jySeat=float2(P.x<1000. ? 902. : 1098.,P.y<1010. ? 570. : P.y<1890. ? 1450. : 2330.);
float2 jyD=P.xy-jySeat;
float jyDist2=dot(jyD,jyD);
"""

bank = domain + """
[branch] if (jyDist2<9216.)
{
    float2 a=abs(jyD);
    float radial=max(max(a.x,a.y),.70710678*(a.x+a.y));
    float lip=radial-31.4119;
    float influence=1.-smoothstep(3721.,9216.,jyDist2);
    // The raised gravel toe drains before the lower pocket. Vary the leeward
    // side from row to row without animating sediment as the water moves.
    float2 away=float2(jyD.x*sign(jySeat.x-1000.),jyD.y);
    float slope=jySeat.y==1450. ? -.32 : .26;
    float lee=away.x*.41+away.y*slope;
    float rimJ=lip+clamp(lo*52.+grit*13.+pit*9.,-18.,18.)+.31*lee;
    float pocketJ=1.-smoothstep(9.,40.,rimJ);
    float tufts=smoothstep(7.,42.,away.x)*smoothstep(-.12,.28,lo+grit*.44);
    float gravelJ=saturate(.73*pebbles+Contact*.68+.45*tufts);
    float meniscus=smoothstep(-1.,5.,lip);
    float mudJ=1.-smoothstep(1.,53.,rimJ);
    float dampJ=influence*max(mudJ,.54*pocketJ);
    float basinJ=meniscus*pocketJ*(1.-gravelJ)*.92;
    film=lerp(film,max(basinJ,film*(.65+.35*meniscus)*(1.-.58*tufts)),influence);
    base*=1.-.28*dampJ-.21*(1.-smoothstep(0.,12.,lip))-.19*tufts*influence;
    base+=float3(.031,.023,.009)*influence*(1.-smoothstep(1.,7.,abs(rimJ-37.)))*(1.-film);
}
"""

glint = domain + """
[branch] if (jyDist2<9216. && wet>.015)
{
    // Project the reflected ray onto the vertical line through the nearest
    // post. The moving water normal already includes the six shoe impulses.
    float2 rayJ=v.xy;
    float tJ=max(0.,-dot(jyD,rayJ))/max(.015,dot(rayJ,rayJ));
    float2 hitJ=abs(jyD+rayJ*tJ);
    float hJ=tJ*max(0.,v.z);
    float blurJ=aa+1.2+.037*tJ;
    float seatJ=1.-smoothstep(48.,56.,hJ);
    float bandJ=smoothstep(49.,55.,hJ)*(1.-smoothstep(67.,75.,hJ));
    float woodJ=smoothstep(65.,76.,hJ);
    float roundJ=length(hitJ);
    float edgeJ=max(hitJ.x,hitJ.y);
    float coverage=1.-smoothstep(-blurJ,blurJ,
        lerp(roundJ-(21.+5.*seatJ),edgeJ-14.5,woodJ));
    float3 socketJ=lerp(float3(.009,.018,.014),float3(.029,.034,.025),seatJ);
    socketJ=lerp(socketJ,float3(.041,.043,.020),bandJ);
    socketJ=lerp(socketJ,float3(.032,.016,.008),woodJ);
    float fadeJ=(1.-smoothstep(4096.,9216.,jyDist2))*smoothstep(.012,.22,v.z);
    float lineJ=1.-smoothstep(1.,4.+aa,abs(length(jyD)-35.+N.x*14.+N.y*17.));
    float3 waterJ=lerp(baseFilm*.83+float3(.004,.008,.009)*wet,
                       socketJ*(.54+.61*fresnel)*wet,coverage);
    waterJ+=float3(.013,.021,.019)*lineJ*wet*(1.-smoothstep(3.,8.,aa));
    baseFilm=lerp(baseFilm,waterJ,fadeJ*wet);
}
"""

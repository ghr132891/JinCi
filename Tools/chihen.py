"""Shallow pools along the exposed octagonal seats of the flying bridge."""

# Nearest of the five piers per quadrant used by MakeTinggen. Octagonal
# apothem for R=84 cm. The wet reach ends before a neighbouring cell.
seat="""
float2 folded=abs(P.xy);
float cx=folded.x<951.5 ? 743. : folded.x<1480. ? 1160. :
         folded.x<2040. ? 1800. : folded.x<2510. ? 2280. : 2740.;
float2 foot=P.xy-sign(P.xy)*float2(cx,218.);
float2 q8=abs(foot);
float gap8=max(max(q8.x,q8.y),dot(q8,float2(.70710678,.70710678)))-77.606;
"""

bank=seat+"""
[branch] if (gap8<107.)
{
    // A sediment shelf captures the last sheet beside, but not on, the seat.
    float2 side8=foot*sign(P.xy);
    // The lee face can retain water while the upslope edge is already dry.
    // Vary the direction at each footing, keeping the two banks asymmetric.
    float drift8=sin(.012*cx+sign(P.x)*1.73+sign(P.y)*.74);
    float catchment=side8.y*(.62+.30*drift8)+side8.x*drift8*.82;
    float basin=smoothstep(-35.,72.,catchment+clamp(94.*lo,-32.,32.));
    float bowl=gap8+clamp(93.*lo+35.*grit,-28.,28.)+
        .21*side8.x*sign(cx-2000.)-.14*side8.y+13.*pit;
    float seep=1.-smoothstep(16.,107.,gap8);
    float shoal=smoothstep(0.,18.,gap8)*(1.-smoothstep(26.,72.,bowl))*seep*basin;
    float gravel=saturate(pebbles*.87+Contact*.65+smoothstep(.11,.36,grit)*.58);
    float oldEdge=1.-smoothstep(2.,12.,abs(bowl-75.));
    film=max(film,min(.88,shoal*1.14)*(1.-gravel));
    base*=1.-.25*seep-.29*(1.-smoothstep(-1.,13.,gap8));
    base+=float3(.039,.026,.011)*oldEdge*seep*basin*(1.-film);
}
"""

glint=seat+"""
// Reflect three slices of the local stone profile in the wet pixels.
// A moving normal changes the sample point, never the footprint on the bed.
[branch] if (gap8<107. && wet>.005)
{
    float2 slope8=v.xy/max(.12,v.z);
    float2 p0=abs(foot+slope8*12.);
    float2 p1=abs(foot+slope8*42.);
    float2 p2=abs(foot+slope8*91.);
    float3 oct=max(float3(max(p0.x,p0.y),max(p1.x,p1.y),max(p2.x,p2.y)),
                   .70710678*float3(p0.x+p0.y,p1.x+p1.y,p2.x+p2.y));
    float3 cover8=1.-smoothstep(-aa-2.,aa+2.,oct-float3(77.606,65.,35.));
    float weight=1.-smoothstep(50.,107.,gap8);
    float3 tint=float3(.022,.052,.057)+float3(.052,.069,.071)*openSky;
    tint=lerp(tint,float3(.032,.039,.033),cover8.z);
    tint=lerp(tint,float3(.046,.047,.037),cover8.y);
    tint=lerp(tint,float3(.010,.014,.011),cover8.x);
    float edge8=4.*cover8.y*(1.-cover8.y)*(1.-cover8.x);
    tint+=float3(.042,.038,.025)*edge8;
    float3 puddle=lerp(.56*baseFilm+tint*.51,tint,max(cover8.x,max(cover8.y,cover8.z)));
    baseFilm=lerp(baseFilm,puddle*(.64+.51*fresnel),fade*wet*weight);
}
"""

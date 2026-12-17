"""The four Gongji stair feet reflected in Qianhen's draining film."""

# Court placements in Court.cpp, sections in gongji.py and baijie.py.
# Coordinates in centimetres above the exposed -700 cm pond bed.
reflection="""
// As the opaque pond plane crosses the bed, carry over the last
// shallow-water tint. Reveal nearby masonry over the next 42 cm.
float fade=smoothstep(0.,42.,-700.-Level);
float3 baseFilm=lerp(trail,surface,Sheet);
float3 shallowFilm=baseFilm+float3(.004,.008,.007)*Sheet;
float across=abs(P.x)-1450.;
float along=1810.-abs(P.y);
float side=abs(across);
float wet=max(Sheet,Bed.a*Bed.a);
float support=(1.-smoothstep(508.,725.,side))
    *smoothstep(-300.,-75.,along)*(1.-smoothstep(630.,913.,along));
float aa=clamp(.65*(length(ddx(P.xy))+length(ddy(P.xy))),1.4,16.);
[branch] if (support*wet>.001)
{
    float dx=-v.x*sign(P.x)*sign(across);
    float dy=-v.y*sign(P.y);
    float2 dir=float2(dy,max(.001,v.z))/max(.035,dx);

    // The arch springs 16 cm above the bed. Leave the 88 cm vault open.
    float2 q=float2(along,0.)+max(0.,side-217.)*dir;
    float2 delta=float2(q.x-330.,max(0.,q.y-16.));
    float radius=length(delta);
    float blur=aa+.019*q.y;
    float closed=smoothstep(44.-blur,44.+blur,radius);
    float roof=min(130.,max(0.,-39.+.466667*q.x));
    float wall=smoothstep(96.-blur,96.+blur,q.x)*(1.-smoothstep(412.-blur,412.+blur,q.x))
               *(1.-smoothstep(roof-blur,roof+blur,q.y))*closed;
    float arch=closed*(1.-smoothstep(61.-blur,61.+blur,radius))*smoothstep(12.,18.,q.y);
    float angle=atan2(delta.y,delta.x+.0001)*3.501409;
    float joint=1.-smoothstep(.028,.12,abs(frac(angle+.5)-.5));
    float tone=.78+.13*sin(3.7*floor(angle))-.32*joint;
    float3 stone=lerp(float3(.014,.021,.019),float3(.089,.084,.065)*tone,arch);

    // Both courses of lime run in front of the stonework.
    float2 rim=float2(along,0.)+max(0.,side-235.)*dir;
    float h=rim.y-(28.+.466667*rim.x);
    float band=smoothstep(-71.-aa,-71.+aa,h)*(1.-smoothstep(-1.-aa,-1.+aa,h))
              *smoothstep(-2.,4.,rim.x)*(1.-smoothstep(745.,900.,rim.x));
    float stripe=1.-smoothstep(1.3,3.+aa,min(abs(h+63.),abs(h+51.)));
    float block=1.-smoothstep(1.,2.+aa,abs(frac(rim.x/60.+.5)-.5)*60.);
    float3 cheek=float3(.042,.049,.043)*(.82+.78*stripe-.31*block);
    float outside=smoothstep(209.,221.,side)*smoothstep(.035,.14,dx);
    float cover=max(max(wall,arch),band)*outside;
    float3 reflected=lerp(stone,cheek,band);

    // Wet lip and occlusion at the plinth. Preserve the cool light
    // along the runnel through the arch, including the clue sightline.
    float opening=1.-smoothstep(35.,47.,abs(along-330.));
    float shoulder=smoothstep(94.,112.,along)*(1.-smoothstep(410.,421.,along));
    float gap=side-lerp(212.,218.,smoothstep(180.,229.,along));
    float root=shoulder*(1.-opening);
    float contact=root*(1.-smoothstep(0.,22.,gap));
    float lip=root*(1.-smoothstep(1.,4.+aa,abs(gap-3.+N.x*15.+N.y*9.)))
              *(1.-smoothstep(3.,9.,aa));
    float tunnel=shoulder*(1.-smoothstep(198.,258.,side))*(1.-.34*opening);
    float3 pool=baseFilm;
    float3 localTint=reflected*(.38+.47*fresnel)*wet;
    pool=lerp(pool,localTint,.86*support*cover);
    pool*=1.-.67*max(tunnel,contact);
    pool+=float3(.017,.031,.030)*lip*wet*(.66+2.*abs(N.y));
    return lerp(shallowFilm,pool,fade);
}
return lerp(shallowFilm,baseFilm,fade);
"""

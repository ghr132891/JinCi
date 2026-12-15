"""Add reflected porticoes between Yunbo's landscape and the near tree pass."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0,str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import yunbo_import as sky
import surface_materials as g

# Each ray is expressed in the local section of the first visible portico.
# All coordinates are cm above the approach. See ATempleWalk::Build and jinci_art.roof.
portico = """
float3 colour=Beyond.rgb;
bool lane=abs(Box.y)<2000.;
bool early=Box.x<-18000.;
bool west=R.x>0.;
bool theatre=lane && (early==west);
bool offering=lane && west && !early;
float gate=theatre?-18800.:(west?-6530.:-29300.);
float tGate=abs(gate-P.x)/max(.0001,abs(R.x));
float sy=lane?sign(R.y):sign(Box.y);
bool pavilion=!lane && Box.y>0. && R.y>0.;
float crossY=pavilion?6836.3:2500.*sy;
float tCross=(crossY-P.y)/(abs(R.y)>.0001?R.y:.0001);
bool side=!lane || (tCross>0. && tCross<tGate && abs(P.y+tGate*R.y)>2120.);
if(side && (tCross<=0. || abs(R.y)<.0001)) return colour;
float centre=side?(pavilion?-12650.:(P.x+tCross*R.x<-12650.?-16100.:-9200.)):0.;
float t=side?tCross:tGate;
float centreLine=(side?P.x:P.y)-centre;
float2 ray=side?R.xz:R.yz;
float2 hit=float2(centreLine,3.2)+ray*t;
float2 slope=ray/max(.0001,abs(side?R.y:R.x));
float2 base=hit;
float normal=abs(side?R.y:R.x);
if(normal<.015 || t>17200.) return colour;
theatre=theatre && !side;
offering=offering && !side;
bool wing=side && !pavilion;
// Depth, lateral and height scales of SM_XianDian_Roof.
float3 scale=theatre?float3(.68,1.47,.88):(pavilion?float3(.66,1.32,.71):
             (wing?float3(.28,.724,.475):float3(.51,1.24,.85)));
float2 halfRoof=scale.xy*float2(1110.,1170.);
float startZ=(theatre?592.:(pavilion?427.:(wing?205.:165.)))+713.*scale.z;
float rise=541.*scale.z;
float2 lip=hit-slope*halfRoof.x;
float soft=clamp(.00135*t+.46*Wave.w,3.5,18.);
if(abs(hit.x)>halfRoof.y+abs(slope.x)*halfRoof.x+soft*3. || lip.y>startZ+rise+125.) return colour;
float front=theatre?452.:(wing?162.:(pavilion?442.3:284.));
float2 face=hit-slope*front;
float lintel=theatre?595.:(wing?416.:(pavilion?802.:527.));
float beam=theatre?1738.:(wing?740.:(pavilion?1320.:1288.));
float outer=theatre?1510.:(wing?595.:1060.);
float inner=theatre?695.:482.;
float shaft=theatre?48.5:(wing?32.5:(pavilion?37.:39.));
float orient=side?step(0.,R.y):step(0.,R.x);
float3 lacquer=float3(.213,.047,.022)*(.72+.38*orient);
float3 shadow=float3(.035,.021,.016);
float3 glaze=float3(.031,.077,.062);
float3 gold=float3(.394,.218,.062);
float3 result=colour;
// Project the screen and door leaf independently of the near row of posts.
if (!side) {
    float y=abs(base.x);
    float bar=abs(frac((y-.5*(inner+outer))*15./(outer-inner-96.)+.5)-.5);
    float ribs=1.-smoothstep(.085,.23+soft*.005,bar);
    float3 slat=lerp(float3(.016,.048,.044),lacquer*.84,ribs);
    float rail=min(abs(base.y-84.),min(abs(base.y-311.),abs(base.y-441.)));
    slat=lerp(slat,lacquer,1.-smoothstep(8.,12.+soft,rail));
    if (!west) slat=lacquer*.55;
    float screen=max(max(inner-y,y-outer),base.y-491.);
    result=lerp(result,slat,1.-smoothstep(-soft,soft,screen));
    if(offering) {
        float doors=max(y-489.6,base.y-623.);
        float plank=cos(base.x*.1322)*.10+.83;
        float3 paint=lacquer*plank;
        float strap=min(abs(base.y-108.),abs(base.y-509.));
        paint=lerp(paint,shadow,1.-smoothstep(12.,17.+soft,strap));
        float brass=abs(length(float2(y-97.92,base.y-252.))-30.);
        paint=lerp(paint,gold,1.-smoothstep(4.,10.+soft,brass));
        result=lerp(result,paint,1.-smoothstep(-soft,soft,doors));
    }
    if(theatre) {
        float2 upper=hit-slope*442.;
        float panel=max(abs(upper.x)-1450.,abs(upper.y-988.)-196.);
        float baluster=abs(frac(upper.x/272.+.5)-.5);
        float3 balcony=lerp(lacquer*.46,lacquer,1.-smoothstep(.1,.16,baluster));
        balcony=lerp(balcony,glaze,1.-smoothstep(31.,42.,abs(upper.y-1170.)));
        result=lerp(result,balcony,1.-smoothstep(-soft,soft,panel));
    }
}
float2 rear=hit+slope*front;
float backBeam=max(abs(rear.x)-beam,max(lintel-58.-rear.y,rear.y-startZ-20.));
result=lerp(result,glaze*.74,1.-smoothstep(-soft,soft,backBeam));
float seat=pavilion?906.:(wing?520.:696.);
float under=(seat-hit.y)/max(.0001,slope.y);
float ceilingX=hit.x+slope.x*under;
float soffit=max(abs(under)-front-92.,abs(ceilingX)-beam);
float rafters=.72+.16*cos(ceilingX*.05);
result=lerp(result,lerp(shadow,lacquer,.32)*rafters,1.-smoothstep(-soft,soft,soffit));
// Two rows of pillars at their actual depths. Keep the passage open below the beams.
[unroll] for(int j=0;j<2;++j) {
    float2 xy=j==0?hit+slope*front:face;
    float w=abs(xy.x);
    float column=abs(w-outer);
    if(!side) column=min(column,abs(w-inner));
    if(theatre) column=min(column,abs(w-1102.5));
    float distanceToPost=max(column-shaft,xy.y-lintel-20.);
    float3 paint=lerp(lacquer,float3(.089,.092,.082),1.-smoothstep(39.,55.,xy.y));
    paint*=1.-.38*saturate(column/shaft);
    result=lerp(result,paint,1.-smoothstep(-soft,soft,distanceToPost));
}
float mould=face.y-lintel;
float beamEdge=max(abs(face.x)-beam,max(-mould-62.,face.y-startZ-38.));
float3 band=lerp(shadow,lacquer,.65);
float stripe=abs(mould+(side?0.:31.));
band=lerp(band,glaze,1.-smoothstep(18.,30.,stripe));
band=lerp(band,gold*.78,1.-smoothstep(3.,7.+soft,abs(stripe-25.)));
result=lerp(result,band,1.-smoothstep(-soft,soft,beamEdge));
if (!side && west) {
    float2 board=hit-slope*(front+118.);
    float plaque=max(abs(board.x)-274.,abs(board.y-lintel+8.)-81.);
    float3 inscription=lerp(float3(.016,.029,.033),gold*.74,smoothstep(-19.,-3.,plaque));
    result=lerp(result,inscription,1.-smoothstep(-soft,soft,plaque));
}
// Project the curved roof in depth. The hip narrows until the gable at 622 cm.
float topGap=100000.;
float lowerGap=100000.;
[unroll] for(int k=0;k<=5;++k) {
    float f=k*.2;
    float2 st=hit-slope*(halfRoof.x*(1.-f));
    float inset=1170.-abs(st.x)/scale.y;
    float lift=98.79*pow(saturate(1.-inset/466.2),2.35)*(1.-f)*scale.z;
    float z=startZ+rise*(.55*f+.45*f*f)+lift;
    float beyond=(min(f*1110.,622.)-inset)*scale.y;
    topGap=min(topGap,max(beyond,st.y-z));
    lowerGap=min(lowerGap,max(beyond,z-st.y-74.));
}
float edge=abs(lip.x)-halfRoof.y;
float kick=98.79*pow(saturate(1.+edge/(466.2*scale.y)),2.35)*scale.z;
float fascia=lip.y-startZ-kick;
float tile=.84+.11*cos(lip.x*.2856/scale.y);
float3 roof=float3(.053,.064,.063)*tile;
roof=lerp(roof,shadow,1.-smoothstep(-51.,6.,fascia));
roof=lerp(roof,lacquer,1.-smoothstep(7.,12.+soft,abs(fascia+28.)));
roof=lerp(roof,glaze*1.35,1.-smoothstep(8.,15.+soft,abs(fascia+6.)));
float coverage=1.-smoothstep(-soft,soft,max(topGap,lowerGap));
result=lerp(result,roof,coverage);
if(theatre) {
    float2 skirt=hit-slope*963.;
    float lift=106.*pow(saturate((abs(skirt.x)-1420.)/673.),2.35);
    float trim=max(abs(skirt.x)-2093.,abs(skirt.y-816.-lift)-65.);
    result=lerp(result,glaze,1.-smoothstep(-soft,soft,trim));
}
if (side || west) {
    float lampShift=pavilion?-496.3:(wing?(-236.*sy*sign(R.y)):-(front+90.));
    float2 lamp=hit+slope*lampShift;
    float pitch=pavilion?.855:(wing?.45:(theatre?1.:.72));
    float off=abs(lamp.x)/pitch;
    float lateral=min(abs(off-564.),min(abs(off-1042.),abs(off-1520.)));
    float lampZ=pavilion?676.:(wing?344.:(lintel-169.));
    float vertical=(lamp.y-lampZ)/(pavilion?.79:(wing?.66:.94));
    float glow=length(float2(lateral,vertical*1.15));
    result+=float3(.82,.223,.041)*(1.-smoothstep(28.,47.+soft,glow));
}
return lerp(colour,result,.957-.093*smoothstep(2300.,8500.,t));
"""


def reflection(p,ray,wave,time,box):
    behind=sky.reflection(p,ray,wave,time,box)
    return g.code('Roof silhouette and gate depth',portico,-1310,-995,
                  P=p,R=ray,Wave=wave,Box=box,Beyond=behind)


flags=u.SystemLibrary.get_command_line().lower().split()
path='/Game/Yanbo/M_YanboWater'
if not g.al.does_asset_exist(path) or '-jinciyanborebuild' in flags:
    assert '-jinciyanboapply' in flags
    g.M,g.folder='/Game/Yanbo','/Game/Courtyard'
    g.start('YanboWater')
    g.mat.set_editor_property('two_sided',False)
    sky.base.water(sky_override=reflection)
    g.finish()
mat=u.load_asset(path)
assert not mat.get_editor_property('tangent_space_normal')
assert not mat.get_editor_property('two_sided')
nodes=g.mel.get_material_expressions(mat)
codes=[n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom)]
for marker in [portico,'ProfileSampler','root.x=-10080.', 'ReliefSampler','refract(',
               'toSeam','padNormal','nearTuft','pillarDist','46000.-P.z']:
    assert sum(marker in src for src in codes)==1,marker
assert 'RangeProfile' in map(str,g.mel.get_texture_parameter_names(mat))
assert 'PoolBox' in map(str,g.mel.get_vector_parameter_names(mat))
assert 'Reeds' in map(str,g.mel.get_scalar_parameter_names(mat))
u.log(f'JC_YANBO_ASSET mat={mat.get_name()} nodes={len(nodes)}')

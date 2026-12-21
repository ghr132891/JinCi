"""South court exhibit only. Keep the original bronze, water and B2 assets intact."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g

g.M='/Game/Liangquan'
name='LiangquanWater_Guanquan'
path=g.M+'/M_'+name
# The mesh already evaluates the liquid surface and slope. Project the inner
# metal onto it along a refracted ray, clamped to the conical wall in two steps.
inside="""
float3 q=P.xyz-float3(-16100.,-5934.,3697.);
bool smallCup=q.x>0.;
float scale=smallCup ? 1.22 : 1.447;
float3 localPos=(q-float3(smallCup ? 97. : -97.,0.,smallCup ? 0. : 57.))/scale;
float3 ray=refract(-normalize(Eye.xyz),normalize(N.xyz),.751);
float travel=max(0.,localPos.z-29.)/max(.16,-ray.z);
float3 probe=localPos+ray*travel;
float2 axis=ray.xy/max(.16,-ray.z);
[unroll] for(int i=0;i<2;++i)
{
    float radius=16.+min(24.,probe.z-29.)*(20./24.)+max(0.,probe.z-53.)*.25;
    float overlap=max(0.,length(probe.xy)-radius);
    float slope=probe.z<53. ? .83333 : .25;
    float incidence=dot(axis,probe.xy/max(.01,length(probe.xy)));
    travel=max(0.,travel-overlap/max(.18,incidence+slope)/max(.16,-ray.z));
    probe=localPos+ray*travel;
}
return float4(probe,travel);
"""
colour="""
float3 n=normalize(N.xyz);
float3 sight=normalize(Eye.xyz);
float3 ray=reflect(-sight,n);
float grazing=pow(1.-saturate(abs(dot(sight,n))),4.);
float3 room=Sky.rgb*float3(.68,.83,.89);
float glint=pow(saturate(dot(ray,normalize(float3(-.62,.34,.71)))),105.);
if (Jet>.5)
{
    float streak=smoothstep(.09,.48,Tint.r);
    float shine=pow(saturate(dot(ray,normalize(float3(.3,-.24,.8)))),18.);
    return lerp(float3(.016,.068,.071),room,.16+.28*grazing)
        +float3(.16,.23,.22)*streak+float3(.57,.50,.33)*(glint+shine);
}
// Water surface near the bronze lip, in the same units as the cup profile.
float3 v=P.xyz-float3(-16100.,-5934.,3697.);
float3 cup=(v-float3(v.x>0. ? 97. : -97.,0.,v.x>0. ? 0. : 57.))/(v.x>0. ? 1.22 : 1.447);
float reach=16.+min(24.,cup.z-29.)*(20./24.)+max(0.,cup.z-53.)*.25;
float separation=max(0.,reach-length(cup.xy));
float side=dot(normalize(cup.xy+float2(.001,.001)),float2(-.51,-.86));
float rimLight=exp2(-2.25*abs(separation-.43))*(.18+.82*smoothstep(-.56,.84,side));
float radius=length(Hit.xy);
float patina=saturate(.55+(Fine.g-.53)*2.8+(Fine.r-.53)*1.2);
float3 copper=lerp(float3(.175,.085,.031),float3(.014,.103,.083),patina);
float base=1.-smoothstep(29.1,31.,Hit.z);
float ring=1.-smoothstep(.23,.67,abs(radius-12.));
float lathe=sin(radius*3.9+.68*Fine.r)*(1.-smoothstep(.2,.68,fwidth(radius)));
copper*=.62+.31*patina+(.065*lathe+.4*ring)*base;
float3 transmit=exp2(-float3(.089,.049,.041)*Hit.w);
float3 below=copper*transmit+float3(.006,.079,.092)*(1.-transmit);
float crest=smoothstep(.039,.29,length(n.xy));
float contact=saturate((Tint.g-.116)*3.4);
// A broad highlight from the open patch of sky and a narrow broken
// reflection at the meniscus keep the liquid distinct from the cast metal.
float3 skyAxis=normalize(float3(.14,-.58,.81));
float skyPatch=pow(saturate(dot(ray,skyAxis)),34.);
float clearSky=smoothstep(.49,.83,ray.z+.05*ray.x);
float3 reflection=room*.75+float3(.065,.135,.175)*clearSky;
float3 water=lerp(below,reflection,.145+.39*grazing+.19*crest);
water+=float3(.031,.052,.061)*skyPatch+float3(.12,.156,.139)*rimLight;
water*=.76+.24*smoothstep(.7,4.8,separation);
return water+float3(.34,.38,.34)*contact+float3(.018,.032,.032)*crest
    +float3(1.,.84,.61)*glint;
"""


def create():
    g.start(name)
    g.mat.set_editor_property('two_sided',False)
    tint=g.node('VertexColor',-1120,-430)
    n=g.node('PixelNormalWS',-2610,-210)
    eye=g.node('CameraVectorWS',-2610,45)
    p=g.node('WorldPosition',-2610,360)
    hit=g.code('Submerged bronze profile',inside,-2180,222,4,Eye=eye,N=n,P=p)
    uv=g.code('Cast patina','return (Hit.xy+float2(.32,-.59)*Hit.z)/49.;',-1720,275,2,Hit=hit)
    sky=g.code('Courtyard sky',"""
float3 r=reflect(-normalize(Eye.xyz),normalize(N.xyz));
return float2(.5+atan2(r.y,r.x)*.15915494,1.-asin(saturate(r.z))*.63661977);
""",-2080,-376,2,Eye=eye,N=n)
    surface=g.code('Bronze below water and the pouring jet',colour,-820,-130,
                   P=p,Eye=eye,N=n,Tint=tint,Jet=(tint,'A'),Sky=g.sample('Court',-1520,-370,sky),
                   Hit=hit,Fine=g.sample('Limestone_C',-1320,290,uv))
    g.output(surface,'BASE_COLOR')
    g.output(g.code('Sky fill','return Surface.rgb*.36;',-436,205,Surface=surface),'EMISSIVE_COLOR')
    g.scalar(.176,'ROUGHNESS',410)
    g.scalar(.37,'SPECULAR',530)
    g.finish()


if not g.al.does_asset_exist(path):
    assert '-jinciguanquanapply' in u.SystemLibrary.get_command_line().lower().split()
    create()
mat=u.load_asset(path)
assert mat
codes=[n.get_editor_property('code') for n in g.mel.get_material_expressions(mat)
       if isinstance(n,u.MaterialExpressionCustom)]
assert all(codes.count(s)==1 for s in (inside,colour))
for slot in ('BASE_COLOR','ROUGHNESS','SPECULAR','EMISSIVE_COLOR'):
    assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+slot))
u.log('JC_GUANQUAN_ASSET '+mat.get_name())

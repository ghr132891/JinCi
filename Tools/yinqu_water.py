"""B2 only. Author the shallow gallery flood without touching M_Spring."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g

folder='/Game/Pujing'
name='M_YinquWater'
path=folder+'/'+name
apply='-jinciyinquapply' in u.SystemLibrary.get_command_line().lower().split()

# BuildGallery is centred at Palace::Second. Water top moves from +12 to -23.
# Use the existing spring normal in two directions and return small waves from
# the coping and the two feet of the stone overlook.
normal="""
float2 edge=800.-abs(P.xy);
float2 stepFoot=abs(P.xy-float2(0.,505.))-float2(172.,245.);
float2 outside=max(stepFoot,0.);
float distanceToSteps=length(outside);
float2 outward=outside*sign(P.xy-float2(0.,505.))*rsqrt(.01+dot(outside,outside));
float2 backwash=.027*sign(P.xy)*sin(edge*.129-1.91*T)*exp2(-.021*max(edge,0.));
backwash+=outward*.032*sin(distanceToSteps*.18-2.36*T)*exp2(-.018*distanceToSteps);
return normalize(float3(Broad.xy*.44+Fine.yx*.23+backwash,1.));
"""

bed="""
float2 q=abs(P.xy);
float2 d=abs(P.xy-float2(0.,505.))-float2(172.,245.);
float bank=min(800.-max(q.x,q.y),length(max(d,0.)));
float ao=.42+.58*smoothstep(0.,51.,bank);
float2 paving=abs(frac((P.xy+N.xy*46.)/float2(124.,72.))-.5);
float joints=smoothstep(.457,.499,max(paving.x,paving.y));
float glint=saturate(.51+3.2*N.x+2.1*N.y);
float3 stone=lerp(float3(.009,.045,.043),float3(.035,.103,.086),glint);
return stone*ao*(1.-.29*joints)*(.92+.08*saturate(P.z/12.));
"""

# Reflection proxy, not a scene capture. Keep the marker rings and enemies
# brighter than the glints. Lamps are located by the same four signed offsets
# as AWaterPalace::BuildGallery, at height 20 + .82 * 120.
reflection="""
float3 ray=reflect(-Eye,normalize(float3(N.xy*.72,1.)));
float2 sizeXY=float2(1500.,1600.);
float2 lengths=(sizeXY-sign(ray.xy)*P.xy)/max(abs(ray.xy),.0001);
float3 hit=P+ray*min(lengths.x,lengths.y);
float span=lengths.x<lengths.y ? hit.y/672. : hit.x/630.;
float beam=1.-smoothstep(.049,.123,abs(frac(span+.5)-.5));
float screen=smoothstep(76.,132.,hit.z)*(1.-smoothstep(390.,460.,hit.z));
float rail=1.-smoothstep(4.,22.,abs(hit.z-82.));
float3 wall=lerp(float3(.036,.073,.069),float3(.009,.042,.047),screen);
wall=lerp(wall,float3(.044,.022,.012),beam);
wall+=float3(.067,.043,.012)*rail;
float overhead=smoothstep(820.,970.,hit.z);
wall=lerp(wall,float3(.007,.015,.019),overhead);
float shine=0.;
[unroll] for(int i=0;i<4;++i)
{
    float3 lamp=float3((i&1)!=0 ? 720. : -720.,(i&2)!=0 ? 878. : -878.,118.4);
    float3 toLamp=lamp-P;
    float inv=rsqrt(max(dot(toLamp,toLamp),1.));
    float3 delta=(toLamp*inv-ray)*float3(1.,1.,.63);
    float cone=dot(delta,delta);
    float bloom=saturate(1.-cone*18.);
    shine+=saturate(1120.*inv)*(exp2(-524.*cone)+.09*bloom*bloom);
}
float fres=pow(1.-saturate(dot(Eye,N)),3.);
float meniscus=1.-smoothstep(1.,5.,800.-max(abs(P.x),abs(P.y)));
return (.11+.68*fres)*wall+float3(.70,.367,.105)*shine
    +float3(.011,.025,.024)*meniscus*saturate(.51+4.*N.x+3.*N.y);
"""


def create():
    g.mat=g.tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    assert g.mat
    g.mat.set_editor_property('two_sided',False)
    pos=g.code('B2 room coordinates','return P.xyz+float3(0.,5030.,2000.);',-2280,-90,
               P=g.node('WorldPosition',-2520,-120))
    time=g.node('Time',-2260,300)
    broad=g.code('Slow drift','return P.xy/float2(660.,471.)+T*float2(.008,-.012);',
                 -1960,-390,2,P=pos,T=time)
    fine=g.code('Cross current','return float2(P.x+.71*P.y,P.y-.71*P.x)/276.+T*float2(-.019,.017);',
                -1960,285,2,P=pos,T=time)
    wave=g.code('Ripples at steps and coping',normal,-1190,121,P=pos,T=time,
                Broad=g.sample('Spring_N',-1580,-422,broad),Fine=g.sample('Spring_N',-1580,257,fine))
    g.output(wave,'NORMAL')
    g.output(g.code('Shallow stone and contact',bed,-514,-271,P=pos,N=wave),'BASE_COLOR')
    g.output(g.code('Gallery lamps and wall',reflection,-536,165,P=pos,N=wave,
                    Eye=g.node('CameraVectorWS',-1071,612)),'EMISSIVE_COLOR')
    g.scalar(.205,'ROUGHNESS',437)
    g.scalar(.06,'SPECULAR',527)
    g.finish()


if not g.al.does_asset_exist(path):
    assert apply,'Supply -JinCiYinquApply to create the missing material'
    create()
material=u.load_asset(path)
assert material and material.get_name()==name
codes=[n.get_editor_property('code') for n in g.mel.get_material_expressions(material)
       if isinstance(n,u.MaterialExpressionCustom)]
assert all(codes.count(s)==1 for s in (normal,bed,reflection))
for slot in ('BASE_COLOR','NORMAL','ROUGHNESS','SPECULAR','EMISSIVE_COLOR'):
    assert g.mel.get_material_property_input_node(material,getattr(u.MaterialProperty,'MP_'+slot))
u.log('JC_YINQU_ASSET lamps=4 room=B2')

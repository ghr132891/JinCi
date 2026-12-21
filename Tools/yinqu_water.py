"""B2 only. Author the shallow gallery flood without touching M_Spring."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g

folder='/Game/Pujing'
args=u.SystemLibrary.get_command_line().lower().split()
surge='-jincijingyi' in args
footfalls=surge or '-jincixinglan' in args
name='M_JingyiWater' if surge else 'M_XinglanWater' if footfalls else 'M_YinquWater'
path=folder+'/'+name
apply=('-jincijingyiapply' if surge else '-jincixinglanapply' if footfalls else '-jinciyinquapply') in args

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

# Reuse the B2 normal and its projected light. Three staggered 0.4 s steps
# span the full 1.16 s decay. The age is supplied by gameplay, not UE Time.
strikes=('LeftTrace','MiddleTrace','RightTrace','BowWake')
response="""
float2 edge=800.-abs(P.xy);
float2 slope=float2(0.,0.);
float strength=length(BowWake.zw);
float2 rel=P.xy-BowWake.xy;
[branch] if (strength>.001 && dot(rel,rel)<14400.)
{
    float2 forward=BowWake.zw/strength;
    float2 side=float2(-forward.y,forward.x);
    float along=dot(rel,forward);
    float across=dot(rel,side);
    float rear=max(0.,-along);
    float bow=length(float2(across,max(0.,along)*.85));
    float chop=dot(Broad.xy+Fine.yx,float2(.68,.89));
    float dx=bow-16.-rear*.52+chop*(2.5+.06*rear);
    float falloff=(1.-smoothstep(8.,106.,rear))*(1.-smoothstep(0.,14.,abs(dx)));
    float2 waveDir=side*across+forward*(max(0.,along)+bow*.47);
    slope+=waveDir*rsqrt(1.+dot(waveDir,waveDir))*strength*.29*falloff*sin(dx*.4+.72);
}
float4 traces[3]={LeftTrace,MiddleTrace,RightTrace};
[unroll] for(int i=0;i<3;++i)
{
    float4 tr=traces[i];
    float age=tr.z;
    float2 arm=P.xy-tr.xy;
    float rr=dot(arm,arm);
    [branch] if (age>=0. && age<1.16 && rr<25600.)
    {
        float radius=sqrt(max(.001,rr));
        float2 dir=arm/max(1.,radius);
        float advance=(78.+29.*tr.w)*age+10.*sqrt(age);
        float distortion=dot(dir,Broad.xy+.61*Fine.xy);
        float delta=radius-advance+min(.047*radius,4.)*distortion;
        float spread=delta>0. ? 8.+6.*age : 19.+21.*age;
        float envelope=(1.-smoothstep(.03,1.,abs(delta)/spread))
            *smoothstep(0.,.055,age)*(1.-smoothstep(.42,1.16,age));
        float train=sin(delta*(.39-.073*age)-.0042*delta*delta);
        slope+=dir*train*envelope*tr.w*.34/(1.+.012*radius);
    }
}
slope*=smoothstep(0.,10.,min(edge.x,edge.y))*smoothstep(0.,5.,P.z);
// Use a soft shoulder so even a 0.38-strength step can catch a strip of
// reflected light. A quiet wake peaks below 0.12 before normal blending.
float crest=smoothstep(.014,.145,length(slope));
return float3(slope,crest*(.69+.31*saturate(3.*(Broad.x+Fine.y))));
"""


# XY follows the sound target until lock. Z is signed seconds from impact,
# W the gameplay radius in cm. A zero radius also disables the bank echo.
surges=('WestSurge','EastSurge')
compression="""
float4 marks[2]={WestSurge,EastSurge};
[unroll] for(int k=0;k<2;++k)
{
    float4 mark=marks[k];
    float2 arm=P.xy-mark.xy;
    float r2=dot(arm,arm);
    [branch] if (mark.w>0. && r2<108900.)
    {
        float range=sqrt(.01+r2);
        float2 dir=arm/range;
        float age=mark.z;
        float progress=saturate(1.+age/1.1);
        float reach=age<0. ? mark.w*(1.-progress) : age*298.;
        float delta=range-reach+dot(Broad.xy+Fine.yx*.5,dir)*min(7.,.07*range);
        float tail=age<0. ? delta : -delta;
        float width=tail<0. ? 13. : 44.;
        float envelope=1.-smoothstep(.03,1.,abs(tail)/width);
        float strength=smoothstep(.0,.12,progress)*(1.-smoothstep(.16,.88,age));
        float wave=sin(.293*tail+.002*tail*tail)*envelope;
        float focus=exp2(-abs(age)*9.-range*.024);
        float2 force=dir*((.19+.19*progress)*wave+.37*focus);
        // Return a smaller crest from the nearest stone edge.
        float2 axis=edge.x<edge.y ? float2(1.,0.) : float2(0.,1.);
        float2 mirror=arm-2.*axis*(sign(P.xy)*800.-mark.xy);
        float length2=dot(mirror,mirror);
        float echo=sqrt(length2+.01)-reach+Fine.x*3.;
        float falloff=1.-smoothstep(0.,28.,abs(echo));
        force+=mirror*rsqrt(1.+length2)*sin(echo*.25)*falloff*.12*step(0.,age);
        float2 stepDist=max(abs(P.xy-float2(0.,505.))-float2(172.,245.),0.);
        slope+=force*strength*smoothstep(1.,18.,length(stepDist));
    }
}
"""
if surge:
    response=response.replace('slope*=smoothstep',compression+'slope*=smoothstep')


def events():
    inputs={}
    if footfalls:
        for i,tag in enumerate(strikes+surges if surge else strikes):
            node=g.node('VectorParameter',-2180,885+290*i,parameter_name=tag,
                        default_value=u.LinearColor(0.,0.,0. if tag=='BowWake' else -1.,0.))
            inputs[tag]=g.code(tag,'return float4(XYA,Gain);',-1740,885+290*i,
                               4,XYA=node,Gain=(node,'A'))
    return inputs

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


slope_code='backwash+=StepField.xy;\n'
crest_code='float3(.016,.028,.029)*StepField.z+'
# Two submerged seal plinths. The lanterns are scaled to .68 and stand
# on z=80. Their amber panels span z=100..136 in the unscaled housing.
pedestal="""
float plinth=length(float2(abs(P.x)-540.,P.y));
float footing=lerp(37.,30.,smoothstep(4.,14.,P.z));
float ledge=plinth-footing;
ao*=.46+.54*smoothstep(0.,32.,ledge);
"""
water_lamps="""
float3 bronze=float3(0.,0.,0.);
float radial=length(float2(abs(P.x)-540.,P.y));
float rim=radial-lerp(37.,30.,smoothstep(4.,14.,P.z));
float film=1.-smoothstep(.3,4.,abs(rim));
bronze+=float3(.024,.029,.021)*film*saturate(.65+N.y*6.+N.x*4.);
float planar=max(.001,dot(ray.xy,ray.xy));
[unroll] for(int j=0;j<2;++j)
{
    float2 centre=float2(j==0 ? -540. : 540.,0.);
    float2 offset=centre-P.xy;
    float travel=dot(offset,ray.xy)/planar;
    float z=P.z+ray.z*travel;
    float across=length(offset-ray.xy*travel);
    [branch] if (travel>0. && across<64. && z>0. && z<233.)
    {
        float shade=(1.-smoothstep(24.,39.,across))*(1.-smoothstep(76.,98.,z));
        float cap=exp2(-.029*pow(abs(z-82.),2.));
        float trim=cap+exp2(-.051*pow(abs(z-22.),2.));
        wall*=1.-.71*shade;
        bronze+=float3(.087,.045,.012)*shade*(.19+trim);
        float lanternZ=(z-80.)/.68;
        float pane=smoothstep(87.,105.,lanternZ)*(1.-smoothstep(130.,149.,lanternZ));
        float lattice=1.-.35*exp2(-.23*pow(abs(across-5.44),2.));
        float glass=pane*lattice*(1.-smoothstep(10.,23.,across));
        float halo=exp2(-.0015*across*across-.00082*pow(abs(z-160.24),2.));
        bronze+=float3(.53,.278,.082)*(.72*glass+.14*halo)*saturate(670./max(1.,travel));
    }
}
"""
if surge:
    bed=bed.replace('float2 paving=',pedestal+'float2 paving=')
    reflection=reflection.replace('return (.11',water_lamps+'return (.11').replace(
        'fres)*wall+', 'fres)*wall+bronze+')
if footfalls:
    normal=normal.replace('return normalize(',slope_code+'return normalize(')
    reflection=reflection.replace('return (.11','return '+crest_code+'(.11')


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
    layers=dict(Broad=g.sample('Spring_N',-1580,-422,broad),Fine=g.sample('Spring_N',-1580,257,fine))
    field={}
    if footfalls:
        field['StepField']=g.code('Foot contacts and bow wake',response,-1360,1120,P=pos,**layers,**events())
    wave=g.code('Ripples at steps and coping',normal,-1190,121,P=pos,T=time,**layers,**field)
    g.output(wave,'NORMAL')
    g.output(g.code('Shallow stone and contact',bed,-514,-271,P=pos,N=wave),'BASE_COLOR')
    g.output(g.code('Gallery lamps and wall',reflection,-536,165,P=pos,N=wave,
                    Eye=g.node('CameraVectorWS',-1071,612),**field),'EMISSIVE_COLOR')
    g.scalar(.205,'ROUGHNESS',437)
    g.scalar(.06,'SPECULAR',527)
    g.finish()


if not g.al.does_asset_exist(path):
    assert apply,'Supply the matching Apply flag to create '+name
    create()
material=u.load_asset(path)
assert material and material.get_name()==name
codes=[n.get_editor_property('code') for n in g.mel.get_material_expressions(material)
       if isinstance(n,u.MaterialExpressionCustom)]
assert all(codes.count(s)==1 for s in (normal,bed,reflection))
for slot in ('BASE_COLOR','NORMAL','ROUGHNESS','SPECULAR','EMISSIVE_COLOR'):
    assert g.mel.get_material_property_input_node(material,getattr(u.MaterialProperty,'MP_'+slot))
if footfalls:
    assert codes.count(response)==1
    assert set(map(str,g.mel.get_vector_parameter_names(material)))==set(strikes+surges if surge else strikes)
    u.log('JC_JINGYI_ASSET lamps=6 room=B2 traces=3 surges=2' if surge else
          'JC_XINGLAN_ASSET lamps=4 room=B2 traces=3 wake=1')
else:
    u.log('JC_YINQU_ASSET lamps=4 room=B2')

"""Editable face, hair, court dress and metal for the expressive Spring Envoy.
These graphs belong to /Game/Lan. Earlier versions share no mutable assets.
"""
import unreal as u
import surface_materials as graph
from jade_materials import GOLD, SILK


# The face is bound to the same bones as the hands. Use pre-skinned
# centimetres (including the head scale) to keep flush and lip gloss
# attached to their respective surfaces, even in a moving close-up.
SKIN = """
float3 c=Dye.rgb;
float a=abs(P.y)/.944;
float z=60.+(P.z-60.)/.964;
float warmth=smoothstep(.064,.21,c.r-c.b)*smoothstep(.19,.67,c.r);
float face=smoothstep(.6,6.8,P.x)*smoothstep(57.,60.,z);
float2 uv=P.yz*float2(34.71,29.39)+P.x*float2(-4.35,2.63);
float pore=sin(uv.x+1.91*sin(uv.y*1.47))*cos(uv.y-.93*cos(uv.x*.43));
float noise=pore*(1.-smoothstep(.61,3.32,length(fwidth(uv))));
float red=exp(-.35*(z-66.56)*(z-66.56)-.174*(a-4.51)*(a-4.51));
float roots=smoothstep(71.22,76.3,z);
float edge=smoothstep(4.31,7.2,a);
float brow=exp(-.239*(a-3.19)*(a-3.19)-.837*(z-69.64)*(z-69.64));
float cheek=exp(-.54*(z-66.85)*(z-66.85)-.375*(a-3.97)*(a-3.97));
float lip=exp(-3.6*(z-62.43)*(z-62.43)-.28*a*a);
float ridge=exp(-.163*(z-66.71)*(z-66.71)-2.34*a*a);
float hollow=exp(-.29*(z-63.64)*(z-63.64)-.51*(a-5.56)*(a-5.56));
float chin=exp(-.92*(z-60.1)*(z-60.1)-.27*a*a);
float jaw=exp(-.32*(z-60.65-.39*a)*(z-60.65-.39*a)-.37*(a-4.93)*(a-4.93));
float2 grainUV=uv*.154;
float mottle=sin(grainUV.y+1.7*cos(grainUV.x))*sin(.91*grainUV.x+.8*cos(1.3*grainUV.y));
mottle*=1.-smoothstep(.53,3.18,length(fwidth(grainUV)));
float3 skin=c*float3(1.048,1.037,1.084);
skin+=face*(float3(.008,-.004,-.004)*mottle+float3(.003,.001,.001)*noise);
skin*=1.+face*(.042*chin-.067*hollow-.035*jaw);
float temple=exp(-.93*(z-70.)*(z-70.))*smoothstep(4.72,6.82,a);
skin*=1.-.116*temple;
skin*=1.+.028*noise-face*(.121*edge+.154*roots+.187*brow-.083*cheek-.071*ridge);
skin+=face*(float3(.043,-.014,.006)*red+float3(.031,-.014,.004)*lip);
return lerp(c,skin,warmth);
"""
LIGHT = """
float side=pow(1.-saturate(dot(N,V)),3.);
float flesh=smoothstep(.12,.39,C.r-C.b);
float lip=saturate(1.-abs(P.z-62.25)*1.54)*saturate(2.28-abs(P.y))*smoothstep(8.,9.22,P.x);
// Only the corneal catchlights should bloom. Diffuse highlights on the
// lower lip, septum and jaw must remain skin coloured in profile.
float2 eyeMask=smoothstep(float2(1.32,67.),float2(1.91,67.68),float2(abs(P.y),P.z))*
     (1.-smoothstep(float2(4.38,68.94),float2(4.7,69.43),float2(abs(P.y),P.z)));
float wet=eyeMask.x*eyeMask.y*smoothstep(4.,6.3,P.x)*smoothstep(.826,.944,C.g)*smoothstep(.78,.92,C.b);
float ear=smoothstep(6.6,8.1,abs(P.y))*smoothstep(62.,66.,P.z);
float face=smoothstep(56.,59.,P.z)*smoothstep(1.,6.,P.x);
float3 fill=float3(.044,.043,.041)+float3(.046,.04,.038)*face;
float3 bounce=C*(.039+flesh*fill+side*.067)+float3(.039,.009,.004)*ear*flesh;
float3 neck=float3(.046,.028,.023)*smoothstep(51.,56.,P.z)*(1.-smoothstep(58.,61.,P.z));
return bounce+wet*float3(.86,.9,.97)+float3(.016,.009,.006)*lip*saturate(N.z+.034)+neck*flesh;
"""
JET = """
float hair=smoothstep(.0017,.011,Dye.b-Dye.r)*(1.-smoothstep(.039,.097,Dye.g));
float jade=smoothstep(.02,.13,Dye.g-Dye.r);
float angle=atan2(P.y,P.x+1.5);
float t=saturate((P.z-67.)/19.);
float comb=(angle+.14*sin((P.z-73.)*.24+angle))*226.;
float back=(P.y+.47*P.x+.21*sin(.49*P.z))*16.;
float wave=sin(angle*8.+cos(P.z*.31))*1.17+.74*cos(P.y*1.71+P.z*.29);
float sweep=sin(.207*(P.z-70.7)+.58*angle)*12.;
float fringe=smoothstep(2.3,7.,P.x)*smoothstep(70.,75.,P.z);
float bend=3.71*sin(.51*P.z+.22*P.y);
float phase=lerp(back,comb+sweep,smoothstep(-12.,-9.,P.x))+wave+fringe*bend;
float mask=1.-smoothstep(.55,3.4,abs(ddx(phase))+abs(ddy(phase)));
float s=(sin(phase)+.64*sin(1.861*phase+.32*P.z)+.33*sin(.573*phase))*mask;
float ribbon=phase*.23;
s+=.39*sin(ribbon+.72*sin(.47*P.z))*(1.-smoothstep(.65,3.4,fwidth(ribbon)));
return Dye.rgb*(1.+hair*(.357+.321*s+.138*t)+jade*.23);
"""


def weave(label):
    graph.start(label)
    mat=graph.mat
    mat.set_editor_property('two_sided',label=='LanSilk')
    mat.set_editor_property('used_with_skeletal_mesh',True)
    mat.set_editor_property('used_with_morph_targets',True)
    dye=graph.node('VertexColor',-1870,-410)
    pos=graph.node('VertexInterpolator',-1660,-107)
    graph.wire(graph.node('PreSkinnedPosition',-1970,-102),pos,'VS')
    n=graph.node('PixelNormalWS',-1120,511)
    eye=graph.node('CameraVectorWS',-1120,709)
    if label=='LanSkin':
        rgb=graph.code('Skin planes and cheek colour',SKIN,-1050,-459,Dye=dye,P=pos)
        shine=graph.code('Soft skylight and glints',LIGHT,-597,479,C=rgb,N=n,V=eye,P=pos)
        rough='''float t=saturate(1.-abs(P.z-62.31)*1.55)*smoothstep(8.2,9.52,P.x);
float b=exp(-.14*(P.z-65.42)*(P.z-65.42)-.57*P.y*P.y)*smoothstep(8.,9.6,P.x);
float underside=smoothstep(8.15,9.,P.x)*(1.-smoothstep(62.02,62.35,P.z))*smoothstep(61.42,61.81,P.z);
float eyelid=smoothstep(5.,7.,P.x)*saturate(1.-abs(67.51-P.z))*smoothstep(1.2,2.,abs(P.y));
return .586-.081*smoothstep(.5,.89,C.r)-.054*t-.041*b+.183*underside+.086*eyelid;'''
        metal,spec=0.,.219
    elif label=='LanOnyx':
        rgb=graph.code('Combed ink blue',JET,-1050,-459,Dye=dye,P=pos)
        shine=graph.code('Hair sheen and amber',"""
float hair=smoothstep(.002,.012,C.b-C.r)*(1.-smoothstep(.044,.12,C.g));
float iris=saturate((C.r-C.g)*14.)*smoothstep(67.,68.,P.z)*(1.-smoothstep(69.61,70.15,P.z));
float band=saturate(1.-abs(dot(N,V)-.68)*4.89);
float filament=.91+.09*sin(P.y*11.18+P.z*.46+cos(P.x*1.74));
float rim=pow(1.-saturate(dot(N,V)),3.);
return C*(.042+.331*iris)+float3(.019,.026,.038)*hair*(.65*rim+.35*band*band*filament);
""",-597,479,C=rgb,N=n,V=eye,P=pos)
        rough='return .36+.103*smoothstep(.002,.012,C.b-C.r)-.147*smoothstep(.024,.151,C.g-C.r);'
        metal,spec=.017,.352
    else:
        silk=label=='LanSilk'
        args={'UV':graph.node('TextureCoordinate',-1630,150)} if silk else {}
        rgb=graph.code('Damask' if silk else 'Gilding',SILK if silk else GOLD,-1050,-459,Dye=dye,P=pos,**args)
        shine=graph.code('Silk rim' if silk else 'Satin glint',
            'return C*(.046+.139*pow(1.-saturate(dot(N,V)),3.));' if silk else
            'return C*(.061+.116*pow(1.-saturate(dot(N,V)),2.));',-597,479,C=rgb,N=n,V=eye)
        rough='return .583+.052*cos(P.z*.74+P.y*.32);' if silk else 'return .298+.041*sin(P.x+P.z*1.69);'
        metal,spec=(0.,.342) if silk else (.63,.428)
    graph.output(rgb,'BASE_COLOR')
    graph.output(shine,'EMISSIVE_COLOR')
    graph.output(graph.code('Surface finish',rough,-559,-75,1,C=rgb,P=pos),'ROUGHNESS')
    graph.scalar(metal,'METALLIC',154)
    graph.scalar(spec,'SPECULAR',290)
    graph.finish()
    return mat


def costume(folder,apply):
    graph.M=folder
    materials={}
    for slot,label in [('Skin','LanSkin'),('Lacquer','LanOnyx'),('Silk','LanSilk'),('Bronze','LanGilt')]:
        path=folder+'/M_'+label
        if u.EditorAssetLibrary.does_asset_exist(path):
            mat=u.EditorAssetLibrary.load_asset(path)
        else:
            assert apply,path
            mat=weave(label)
        assert mat.get_editor_property('used_with_skeletal_mesh')
        assert mat.get_editor_property('used_with_morph_targets')
        materials[slot]=mat
    return materials

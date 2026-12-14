"""Editable face, hair, court dress and metal for the expressive Spring Envoy.
These graphs belong to /Game/Langyu. Earlier versions share no mutable assets.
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
float lip=exp(-3.6*(z-62.65)*(z-62.65)-.28*a*a);
float ridge=exp(-.163*(z-66.71)*(z-66.71)-2.34*a*a);
float hollow=exp(-.29*(z-63.64)*(z-63.64)-.51*(a-5.56)*(a-5.56));
float chin=exp(-.92*(z-60.03)*(z-60.03)-.27*a*a);
float jaw=exp(-.32*(z-60.65-.39*a)*(z-60.65-.39*a)-.37*(a-4.93)*(a-4.93));
float2 grainUV=uv*.154;
float mottle=sin(grainUV.y+1.7*cos(grainUV.x))*sin(.91*grainUV.x+.8*cos(1.3*grainUV.y));
mottle*=1.-smoothstep(.53,3.18,length(fwidth(grainUV)));
float3 skin=c*float3(1.051,1.032,1.079);
// Cool shadows turn toward the temple. Keep the lower lid warm and
// the moving corneal glints uncoloured by the plane of the cheek.
float fold=z-67.745+.17*(a-2.63);
float vein=exp(-6.81*fold*fold-.41*(a-2.68)*(a-2.68));
float browbone=exp(-1.03*(z-70.88)*(z-70.88)-.167*(a-3.38)*(a-3.38));
float turn=exp(-.229*(z-65.29)*(z-65.29)-.314*(a-5.99)*(a-5.99));
float vermilion=exp(-6.26*(z-62.61)*(z-62.61)-.166*a*a);
float cupid=exp(-19.*(z-63.18)*(z-63.18)-2.6*(a-.57)*(a-.57));
float margin=smoothstep(4.16,6.73,a)*smoothstep(60.,63.,z)*(1.-smoothstep(65.4,70.,z));
skin*=1.+face*(.032*browbone-.039*vein-.046*turn);
skin+=face*(float3(.015,-.002,.006)*vein+float3(.019,-.002,.008)*vermilion
          +float3(.03,.036,.031)*cupid+float3(-.031,-.009,.008)*margin);
float malar=exp(-.594*(z-67.09)*(z-67.09)-.166*(a-4.67)*(a-4.67));
float warmLid=exp(-3.36*(z-68.1)*(z-68.1)-.42*(a-2.92)*(a-2.92));
float upper=exp(-1.5*(z-69.73)*(z-69.73)-.401*(a-3.56)*(a-3.56));
skin+=face*(float3(.018,-.009,-.005)*mottle+float3(.008,.005,.004)*noise);
skin*=1.+face*(-.036*chin-.079*hollow-.069*jaw-.083*upper);
float temple=exp(-.93*(z-70.)*(z-70.))*smoothstep(4.72,6.82,a);
skin*=1.-.116*temple;
float arch=exp(-1.69*pow(abs(z-70.18-.15*a),2.)-.63*pow(abs(a-2.9),2.));
float socket=exp(-1.2*pow(abs(z-69.5),2.)-1.22*pow(abs(a-1.195),2.));
float angle=exp(-1.47*pow(abs(z-63.04),2.)-3.1*pow(abs(a-2.506),2.));
skin+=face*(float3(.039,.037,.035)*arch-float3(.021,.029,.026)*socket-float3(.019,.027,.022)*angle);

skin*=1.+.031*noise-face*(.148*edge+.249*roots+.078*brow-.069*cheek-.012*ridge);
skin+=face*(float3(.031,-.009,.006)*red+float3(.016,-.005,.011)*lip
             +float3(.022,-.011,-.004)*warmLid+float3(.013,-.005,-.005)*malar);
return lerp(c,skin,warmth);
"""
LIGHT = """
float side=pow(1.-saturate(dot(N,V)),3.);
float flesh=smoothstep(.12,.39,C.r-C.b);
float lip=saturate(1.-abs(P.z-62.51)*1.54)*saturate(2.28-abs(P.y))*smoothstep(8.,9.22,P.x);
// Only the corneal catchlights should bloom. Diffuse highlights on the
// lower lip, septum and jaw must remain skin coloured in profile.
float2 eyeMask=smoothstep(float2(1.32,67.),float2(1.91,67.68),float2(abs(P.y),P.z))*
     (1.-smoothstep(float2(4.38,68.94),float2(4.7,69.43),float2(abs(P.y),P.z)));
float wet=eyeMask.x*eyeMask.y*smoothstep(4.,6.3,P.x)*smoothstep(.826,.944,C.g)*smoothstep(.78,.92,C.b);
float ear=smoothstep(6.6,8.1,abs(P.y))*smoothstep(62.,66.,P.z);
float face=smoothstep(56.,59.,P.z)*smoothstep(1.,6.,P.x);
float2 sep=float2(abs(P.y)-2.9,P.z-68.64);
float inner=exp(-1.15*sep.x*sep.x-1.17*sep.y*sep.y);
float sky=exp(-.686*P.y*P.y-.28*sep.y*sep.y);
float3 fill=float3(.047,.044,.043)+float3(.064,.058,.058)*face;
fill+=face*(float3(.03,.021,.022)*inner+float3(.026,.021,.021)*sky);
float white=eyeMask.x*eyeMask.y*smoothstep(4.,6.3,P.x)*(1.-smoothstep(.1,.35,C.r-C.b))*smoothstep(.41,.87,C.b);
float3 bounce=C*(.039+flesh*fill+side*.067)+float3(.039,.009,.004)*ear*flesh;
float3 neck=float3(.106,.072,.062)*smoothstep(49.,54.,P.z)*(1.-smoothstep(59.,62.,P.z));
return bounce+wet*float3(.92,.98,1.09)+white*float3(.041,.044,.058)
        +float3(.045,.026,.023)*lip*pow(saturate(N.z+.136),2.)+neck*flesh;
"""
JET = """
float hair=smoothstep(.0017,.011,Dye.b-Dye.r)*(1.-smoothstep(.039,.097,Dye.g));
float jade=smoothstep(.02,.13,Dye.g-Dye.r);
float angle=atan2(P.y,P.x+1.5);
float t=saturate((P.z-67.)/19.);
float turn=sin(angle)*.047*(P.z-72.);
float comb=(angle+.172*sin((P.z-73.)*.219+angle)+turn)*183.;
float back=(P.y+.47*P.x+.21*sin(.49*P.z))*16.;
float wave=sin(angle*8.+cos(P.z*.31))*1.17+.74*cos(P.y*1.71+P.z*.29);
float sweep=sin(.207*(P.z-70.7)+.58*angle)*12.;
float fringe=smoothstep(2.3,7.,P.x)*smoothstep(70.,75.,P.z);
float bend=3.71*sin(.51*P.z+.22*P.y);
float crown=lerp(comb+sweep,15.4*P.y+7.3*P.x+2.7*P.z,smoothstep(80.,85.,P.z));
float phase=lerp(back,crown,smoothstep(-12.,-9.,P.x))+wave+fringe*bend;
float mask=1.-smoothstep(.55,3.4,abs(ddx(phase))+abs(ddy(phase)));
float s=(sin(phase)+.64*sin(1.861*phase+.32*P.z)+.33*sin(.573*phase))*mask;
float ribbon=phase*.23;
s+=.39*sin(ribbon+.72*sin(.47*P.z))*(1.-smoothstep(.65,3.4,fwidth(ribbon)));
float strand=.63+.37*smoothstep(-7.3,2.8,P.x);
float cheekSide=smoothstep(65.,72.,P.z)*(1.-smoothstep(79.,85.,P.z));
float wisp=.36*cos(angle*22.+.68*P.z+.21*wave)+.64*cos(P.z*.41+angle*7.);
float3 midnight=Dye.rgb*float3(1.048,.952,.853);
float twist=P.z+.15*P.x+.71*P.y+2.76*cos(.24*P.z+.27*P.y);
float backlight=(1.-smoothstep(-11.,-5.,P.x))*(.44+.56*smoothstep(44.,70.,P.z));
float lobe=pow(saturate(.47+.51*cos(twist*.69)),3.);
float3 fibre=midnight*(1.57+.431*s*strand+.258*t+.34*wisp*cheekSide+.56*backlight);
fibre+=float3(.009,.012,.016)*backlight*lobe*(.85+.133*s);
return lerp(Dye.rgb*(1.+jade*.319),fibre,hair);
"""


def weave(label):
    graph.start(label)
    mat=graph.mat
    mat.set_editor_property('two_sided',label=='LangyuSilk')
    mat.set_editor_property('used_with_skeletal_mesh',True)
    mat.set_editor_property('used_with_morph_targets',True)
    dye=graph.node('VertexColor',-1870,-410)
    pos=graph.node('VertexInterpolator',-1660,-107)
    graph.wire(graph.node('PreSkinnedPosition',-1970,-102),pos,'VS')
    n=graph.node('PixelNormalWS',-1120,511)
    eye=graph.node('CameraVectorWS',-1120,709)
    if label=='LangyuSkin':
        rgb=graph.code('Skin planes and cheek colour',SKIN,-1050,-459,Dye=dye,P=pos)
        shine=graph.code('Soft skylight and glints',LIGHT,-597,479,C=rgb,N=n,V=eye,P=pos)
        rough='''float t=saturate(1.-abs(P.z-62.55)*1.55)*smoothstep(8.2,9.52,P.x);
float b=exp(-.14*(P.z-65.42)*(P.z-65.42)-.57*P.y*P.y)*smoothstep(8.,9.6,P.x);
float underside=smoothstep(8.15,9.,P.x)*(1.-smoothstep(62.22,62.56,P.z))*smoothstep(61.59,62.09,P.z);
float eyelid=smoothstep(5.,7.,P.x)*saturate(1.-abs(67.51-P.z))*smoothstep(1.2,2.,abs(P.y));
return .613-.079*smoothstep(.5,.89,C.r)-.123*t-.024*b+.137*underside+.035*eyelid;'''
        metal,spec=0.,.213
    elif label=='LangyuOnyx':
        rgb=graph.code('Combed ink blue',JET,-1050,-459,Dye=dye,P=pos)
        shine=graph.code('Hair sheen and amber',"""
float hair=smoothstep(.002,.012,C.b-C.r)*(1.-smoothstep(.044,.12,C.g));
float iris=smoothstep(4.6,6.4,P.x)*(1.-smoothstep(.51,.81,abs(abs(P.y)-2.91)))*
           smoothstep(67.5,68.,P.z)*(1.-smoothstep(69.02,69.46,P.z));
float amber=saturate((C.r-C.g)*12.)*iris;
float horizon=saturate((C.b-C.r)*16.)*iris;
hair*=1.-iris;
float band=saturate(1.-abs(dot(N,V)-.68)*4.89);
float filament=.91+.09*sin(P.y*11.18+P.z*.46+cos(P.x*1.74));
float rim=pow(1.-saturate(dot(N,V)),3.);
float taper=1.-.29*smoothstep(3.5,7.,-P.x);
float wet=.43+.57*saturate(dot(N,V));
float comb=.48+.52*cos(P.z*.86+cos(P.y*.818)+1.4*sin(P.x*.7));
return C*(.056+.363*amber+.249*wet*horizon)+
    float3(.034,.041,.056)*hair*(.91*rim+.67*band*band*filament*taper+.172*comb);
""",-597,479,C=rgb,N=n,V=eye,P=pos)
        rough='''float eyeZone=smoothstep(4.9,6.8,P.x)*(1.-smoothstep(.63,.98,abs(abs(P.y)-2.91)))*
        (1.-smoothstep(.52,.83,abs(P.z-68.545)));
return lerp(.34+.098*smoothstep(.002,.012,C.b-C.r)-.147*smoothstep(.024,.151,C.g-C.r),.232,eyeZone);'''
        metal,spec=.017,.352
    else:
        silk=label=='LangyuSilk'
        args={'UV':graph.node('TextureCoordinate',-1630,150)} if silk else {}
        rgb=graph.code('Damask' if silk else 'Gilding',SILK if silk else GOLD,-1050,-459,Dye=dye,P=pos,**args)
        shine=graph.code('Silk rim' if silk else 'Satin glint',
            'return C*(.067+.183*pow(1.-saturate(dot(N,V)),3.));' if silk else
            'return C*(.073+.139*pow(1.-saturate(dot(N,V)),2.));',-597,479,C=rgb,N=n,V=eye)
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
    for slot,label in [('Skin','LangyuSkin'),('Lacquer','LangyuOnyx'),('Silk','LangyuSilk'),('Bronze','LangyuGilt')]:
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

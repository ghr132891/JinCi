"""Yanqing portrait, bound hair, water-patterned silk and worn gold thread.
These graphs belong to /Game/Yanqing. Earlier versions share no mutable assets.
"""
import unreal as u
import surface_materials as graph
from lingxiao_materials import JET, SILK, GOLD


# The face is bound to the same bones as the hands. Use pre-skinned
# centimetres (including the head scale) to keep flush and lip gloss
# attached to their respective surfaces, even in a moving close-up.
SKIN = """
float3 c=Dye.rgb;
float a=abs(P.y)/.944;
float z=60.+(P.z-60.)/.964;
float skin=smoothstep(.068,.244,c.r-c.b)*smoothstep(.19,.66,c.r);
float front=smoothstep(-.27,6.56,P.x)*smoothstep(57.35,60.4,z);
float3 hue=c*float3(1.052,1.014,1.003);
// Break up the surface in bind space. Filter at distance so the
// highlights on the cheek do not flicker in a turning shot.
float3 k=P*float3(4.93,3.97,5.06);
float3 stain=sin(k.yzx+.84*cos(k)+.31*sin(1.61*k.zxy))*cos(1.42*k+.37*k.yzx);
float grain=dot(stain,float3(.25,.31,.23))*(1.-smoothstep(.28,1.86,length(fwidth(k))));
float2 p=P.yz*float2(18.59,23.81)+P.x*float2(-4.93,7.68);
float2 phase=p+.918*sin(.37*p.yx+.61*sin(.23*p));
float pore=sin(phase.x)*cos(phase.y)*(1.-smoothstep(.37,2.25,length(fwidth(p))));
hue+=float3(.019,.005,.001)*grain+.009*pore;
// Follow the bone under the eye outward. Two slightly offset ovals
// separate the high plane of the cheek from the recessed buccal plane.
float x=a-3.27;
float y=z-69.456-.126*x;
float socket=exp(-.209*x*x-1.35*y*y);
float ridge=exp(-.221*x*x-1.62*(y-1.15)*(y-1.15));
float trough=exp(-.378*x*x-7.2*(y+1.59)*(y+1.59));
float m=z-66.26-.371*(a-4.06);
float plane=exp(-.312*(a-4.05)*(a-4.05)-.7*m*m);
float lower=exp(-.294*(a-5.028)*(a-5.028)-.378*(m+2.22)*(m+2.22));
float turn=smoothstep(4.427,7.244,a);
float root=smoothstep(71.828,76.41,z);
float jawHeight=z-61.7+.364*(P.x-1.);
float jaw=exp(-.581*(jawHeight+.86)*(jawHeight+.86))*smoothstep(1.2,4.59,a);
float bridge=exp(-.224*(z-66.98)*(z-66.98)-4.14*a*a);
float tip=exp(-4.81*(z-65.22)*(z-65.22)-3.15*a*a);
float nose=exp(-5.23*(z-65.02)*(z-65.02)-3.87*(a-1.064)*(a-1.064));
float mouth=exp(-5.37*(z-62.59)*(z-62.59)-.234*a*a);
float bow=exp(-12.1*(z-63.21)*(z-63.21)-3.64*(a-.59)*(a-.59));
float chin=exp(-.994*(z-60.2)*(z-60.2)-.206*a*a);
float groove=exp(-5.81*(z-61.48)*(z-61.48)-.411*a*a);
hue*=1.+front*(.056*ridge-.098*socket-.091*turn-.176*root-.063*lower);
hue*=1.-.119*jaw*smoothstep(-4.21,.09,P.x);
hue+=front*(float3(.032,-.006,-.009)*plane+float3(.019,-.005,-.008)*trough
    +float3(-.016,-.008,.011)*lower+float3(.023,.019,.016)*bridge
    +float3(.027,-.008,-.012)*tip+float3(.021,-.007,-.005)*nose
    +float3(.041,-.003,.004)*mouth+float3(.026,.026,.021)*bow
    +float3(.012,.012,.021)*chin-float3(.031,.024,.019)*groove);
return lerp(c,hue,skin);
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
float3 fill=float3(.072,.054,.051)+float3(.046,.044,.041)*face;
fill+=face*(float3(.033,.026,.023)*inner+float3(.024,.016,.017)*sky);
float white=eyeMask.x*eyeMask.y*smoothstep(4.,6.3,P.x)*(1.-smoothstep(.1,.35,C.r-C.b))*smoothstep(.41,.87,C.b);
float3 bounce=C*(.036+flesh*fill+side*.053)+float3(.058,.028,.018)*ear*flesh;
// Feather the contact shadow from the ear towards the jaw. Localise
// reflected light to the upper neck so it never lifts the hands.
float nape=(1.-smoothstep(4.3,7.1,P.x))*smoothstep(-8.,-4.4,P.x)*(1.-smoothstep(5.9,7.8,abs(P.y)));
float jawZ=P.z-59.47+.16*P.x;
float jawTurn=nape*exp(-.229*jawZ*jawZ)*smoothstep(2.,4.51,abs(P.y));
float inset=exp(-.199*(P.z-66.63)*(P.z-66.63)-2.19*(abs(P.y)-.86)*(abs(P.y)-.86));
float innerLid=1.-smoothstep(1.41,2.31,abs(P.y));
bounce+=flesh*(float3(.042,.027,.022)*jawTurn+float3(.060,.052,.051)*inset*face);
bounce+=white*innerLid*float3(.029,.007,.005);
float3 neck=float3(.118,.088,.077)*smoothstep(49.,54.,P.z)*(1.-smoothstep(54.,63.,P.z));
neck+=float3(.032,.024,.019)*(1.-smoothstep(54.,61.,P.z))*smoothstep(2.,6.,P.x)*smoothstep(47.,51.,P.z);
float contour=exp(-3.9*(P.z-62.31)*(P.z-62.31)-.774*P.y*P.y);
float wing=exp(-5.65*(P.z-64.52)*(P.z-64.52)-1.68*P.y*P.y);
float porcelain=exp(-.263*(P.z-66.78)*(P.z-66.78)-.28*(abs(P.y)-4.14)*(abs(P.y)-4.14));
bounce+=face*flesh*(float3(.028,.011,.012)*contour+float3(.061,.051,.044)*wing);
bounce+=flesh*face*porcelain*float3(.016,.008,.006);
return bounce+wet*float3(1.12,1.18,1.25)+white*float3(.047,.048,.059)
        +float3(.029,.016,.014)*lip*pow(saturate(N.z+.136),2.)+neck*flesh;
"""
def weave(label):
    graph.start(label)
    mat=graph.mat
    mat.set_editor_property('two_sided',label=='YanqingSilk')
    mat.set_editor_property('used_with_skeletal_mesh',True)
    mat.set_editor_property('used_with_morph_targets',True)
    dye=graph.node('VertexColor',-1870,-410)
    pos=graph.node('VertexInterpolator',-1660,-107)
    graph.wire(graph.node('PreSkinnedPosition',-1970,-102),pos,'VS')
    n=graph.node('PixelNormalWS',-1120,511)
    eye=graph.node('CameraVectorWS',-1120,709)
    if label=='YanqingSkin':
        rgb=graph.code('Skin planes and cheek colour',SKIN,-1050,-459,Dye=dye,P=pos)
        shine=graph.code('Soft skylight and glints',LIGHT,-597,479,C=rgb,N=n,V=eye,P=pos)
        rough='''float t=saturate(1.-abs(P.z-62.55)*1.55)*smoothstep(8.2,9.52,P.x);
float b=exp(-.14*(P.z-65.42)*(P.z-65.42)-.57*P.y*P.y)*smoothstep(8.,9.6,P.x);
float underside=smoothstep(8.15,9.,P.x)*(1.-smoothstep(62.22,62.56,P.z))*smoothstep(61.59,62.09,P.z);
float eyelid=smoothstep(5.,7.,P.x)*saturate(1.-abs(67.51-P.z))*smoothstep(1.2,2.,abs(P.y));
float cheek=exp(-.36*(P.z-66.81)*(P.z-66.81)-.24*(abs(P.y)-4.1)*(abs(P.y)-4.1));
float tip=exp(-1.81*(P.z-65.13)*(P.z-65.13)-1.42*P.y*P.y);
return .603-.077*smoothstep(.5,.89,C.r)-.129*t-.051*b+.116*underside+.027*eyelid
        +.046*cheek+.044*tip;'''
        metal,spec=0.,.211
    elif label=='YanqingOnyx':
        rgb=graph.code('Combed ink blue',JET,-1050,-459,Dye=dye,P=pos)
        shine=graph.code('Hair sheen and amber',"""
float hair=smoothstep(.002,.012,C.b-C.r)*(1.-smoothstep(.044,.12,C.g));
float iris=smoothstep(4.6,6.4,P.x)*(1.-smoothstep(.51,.81,abs(abs(P.y)-2.91)))*
           smoothstep(67.5,68.,P.z)*(1.-smoothstep(69.02,69.46,P.z));
float amber=saturate((C.r-C.g)*12.)*iris;
float horizon=saturate((C.b-C.r)*16.)*iris;
hair*=1.-iris;
// Break up the broad highlight by following the curve of each lock.
float arc=sin(.42*P.z+.29*P.y+.61*cos(.33*P.x));
float primary=dot(N,V)-.647-.088*arc;
float band=exp(-21.*primary*primary);
float second=exp(-57.*(primary+.251)*(primary+.251));
// Sweep the highlight around the knot. The locks at the temples
// drop toward the jaw, so their short glints follow the side part.
float roots=smoothstep(68.,77.,P.z);
float turn=atan2(P.y,P.x+1.6);
float temple=(P.x+.25*P.y+.6*cos(P.z*.37+turn))*11.7;
float filamentPhase=roots*(turn*129.+5.8*sin(.34*P.z+turn))+(1.-roots)*temple;
filamentPhase+=1.46*sin(turn*23.+.39*P.z)+.46*sin(1.51*P.x);
float filament=.913+.217*sin(filamentPhase)*(1.-smoothstep(.6,2.71,fwidth(filamentPhase)));
float rim=pow(1.-saturate(dot(N,V)),3.);
float taper=1.-.29*smoothstep(3.5,7.,-P.x);
float wet=.43+.57*saturate(dot(N,V));
float comb=.48+.52*cos(P.z*.86+cos(P.y*.818)+1.4*sin(P.x*.7));
return C*(.048+.57*amber+.382*wet*horizon)+
    float3(.024,.026,.032)*hair*(.757*rim+(.27+.389*comb)*band*filament*taper+.085*comb)
    +float3(.009,.008,.007)*hair*second*taper*filament;
""",-597,479,C=rgb,N=n,V=eye,P=pos)
        rough='''float eyeZone=smoothstep(4.9,6.8,P.x)*(1.-smoothstep(.63,.98,abs(abs(P.y)-2.91)))*
        (1.-smoothstep(.52,.83,abs(P.z-68.545)));
return lerp(.36+.133*smoothstep(.002,.012,C.b-C.r)-.147*smoothstep(.024,.151,C.g-C.r),.232,eyeZone);'''
        metal,spec=.01,.31
    else:
        silk=label=='YanqingSilk'
        args={'UV':graph.node('TextureCoordinate',-1630,150)} if silk else {}
        rgb=graph.code('Water scroll brocade' if silk else 'Spun gold',SILK if silk else GOLD,-1050,-459,Dye=dye,P=pos,**args)
        shine=graph.code('Raised silk edges' if silk else 'Satin glint',
            'return C*(.091+.143*pow(1.-saturate(abs(dot(N,V))),2.6));' if silk else
            'return C*(.087+.166*pow(1.-saturate(dot(N,V)),2.));',-597,479,C=rgb,N=n,V=eye)
        rough=('return .517+.077*cos(P.z*.74+P.y*.32+.61*sin(.24*P.x))+.04*smoothstep(.1,.47,C.g);'
               if silk else 'return .326+.048*sin(P.x+P.z*1.69+.37*P.y);')
        metal,spec=(0.,.345) if silk else (.61,.452)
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
    for slot,label in [('Skin','YanqingSkin'),('Lacquer','YanqingOnyx'),('Silk','YanqingSilk'),('Bronze','YanqingGilt')]:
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

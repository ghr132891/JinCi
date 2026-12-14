"""Zhaolin portrait, bound hair, water-patterned silk and worn gold thread.
These graphs belong to /Game/Zhaolin. Earlier versions share no mutable assets.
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
float flesh=smoothstep(.068,.23,c.r-c.b)*smoothstep(.18,.64,c.r);
float f=smoothstep(.41,6.8,P.x)*smoothstep(57.,60.5,z);
// Irregular broken surface colour in bind space. Filter both octaves
// independently so a moving head does not pick up a regular screen grid.
float2 uv=P.yz*float2(15.91,21.43)+P.x*float2(-6.21,3.91);
float2 knot=.077*uv;
float cloud=sin(knot.y+1.63*sin(knot.x))*cos(knot.x*1.31+.71*cos(knot.y));
cloud*=1.-smoothstep(.46,2.46,length(fwidth(knot)));
uv+=1.77*sin(.37*uv.yx+.27*uv);
float pore=cos(uv.y+.49*cos(uv.x*1.17))*sin(uv.x+.7*cos(.57*uv.y));
pore*=1.-smoothstep(.36,1.41,length(fwidth(uv)));
// Soft brow root, sloping socket and a warm crescent below each lid.
float2 oblique=float2(a-3.28,z-69.51-.116*(a-3.28));
float socket=exp(-dot(oblique*oblique,float2(.232,1.213)));
float arch=exp(-1.33*(oblique.y-1.18)*(oblique.y-1.18)-.212*oblique.x*oblique.x);
float rim=exp(-4.86*(oblique.y+1.48)*(oblique.y+1.48)-.36*oblique.x*oblique.x);
float root=smoothstep(71.81,76.51,z);
float edge=smoothstep(4.35,7.29,a);
float cheek=exp(-.39*(z-66.79)*(z-66.79)-.19*(a-4.34)*(a-4.34));
float angle=z-59.5-.57*a;
float jaw=exp(-.275*angle*angle-.223*(a-4.915)*(a-4.915));
float cheekSide=exp(-.25*(z-64.32)*(z-64.32)-.39*(a-5.87)*(a-5.87));
float3 dye=c*float3(1.056,1.019,1.018);
dye*=1.+.008*pore+f*(.042*arch-.057*socket-.109*edge-.132*root-.068*jaw-.037*cheekSide);
dye+=f*(float3(.009,-.003,.002)*cloud+float3(.029,-.006,-.005)*cheek+
         float3(.014,-.004,-.003)*rim+float3(-.023,-.008,.009)*cheekSide);
// Break up the old continuous dark shelf below the nose. Model the
// cooler concave side and the warmer convex wing at different heights.
float tip=exp(-5.08*(z-65.165)*(z-65.165)-2.66*a*a);
float ridge=exp(-.177*(z-67.094)*(z-67.094)-3.38*a*a);
float sweep=a-.86-.11*(z-66.27)-.066*(z-66.27)*(z-66.27);
float flank=exp(-2.97*sweep*sweep-.237*(z-67.1)*(z-67.1));
float wing=exp(-5.34*(z-65.09)*(z-65.09)-2.37*(a-1.123)*(a-1.123));
float columella=exp(-7.03*(z-64.61)*(z-64.61)-6.09*a*a);
dye+=f*(float3(.019,.018,.018)*ridge+float3(.024,-.004,-.003)*tip+
        float3(.023,-.018,-.011)*wing+float3(.028,.021,.018)*columella);
dye*=1.-.023*f*flank;
float peak=exp(-19.*(z-63.19)*(z-63.19)-3.4*(a-.56)*(a-.56));
float lip=exp(-5.87*(z-62.53)*(z-62.53)-.242*a*a);
float crease=exp(-6.77*(z-61.51)*(z-61.51)-.567*a*a);
float chin=exp(-.67*(z-60.17)*(z-60.17)-.213*a*a);
dye+=f*(float3(.031,.031,.027)*peak+float3(.047,-.004,.005)*lip
       +float3(.003,.008,.016)*chin-float3(.029,.021,.017)*crease);
float turn=smoothstep(1.41,4.32,a)*(1.-smoothstep(4.8,7.2,a));
float rimZ=61.77-.364*(P.x-1.);
float under=exp(-.497*(z-rimZ+.912)*(z-rimZ+.912));
dye*=1.-.082*turn*under*smoothstep(-3.8,.14,P.x);
return lerp(c,dye,flesh);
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
float3 fill=float3(.072,.054,.051)+float3(.059,.059,.055)*face;
fill+=face*(float3(.047,.034,.034)*inner+float3(.024,.016,.017)*sky);
float white=eyeMask.x*eyeMask.y*smoothstep(4.,6.3,P.x)*(1.-smoothstep(.1,.35,C.r-C.b))*smoothstep(.41,.87,C.b);
float3 bounce=C*(.036+flesh*fill+side*.053)+float3(.058,.028,.018)*ear*flesh;
// Feather the contact shadow from the ear towards the jaw. Localise
// reflected light to the upper neck so it never lifts the hands.
float nape=(1.-smoothstep(4.3,7.1,P.x))*smoothstep(-8.,-4.4,P.x)*(1.-smoothstep(5.9,7.8,abs(P.y)));
float jawZ=P.z-59.47+.16*P.x;
float jawTurn=nape*exp(-.229*jawZ*jawZ)*smoothstep(2.,4.51,abs(P.y));
float inset=exp(-.199*(P.z-66.63)*(P.z-66.63)-2.19*(abs(P.y)-.86)*(abs(P.y)-.86));
float innerLid=1.-smoothstep(1.41,2.31,abs(P.y));
bounce+=flesh*(float3(.057,.038,.031)*jawTurn+float3(.051,.044,.039)*inset*face);
bounce+=white*innerLid*float3(.029,.007,.005);
float3 neck=float3(.112,.091,.087)*smoothstep(49.,54.,P.z)*(1.-smoothstep(54.,63.,P.z));
neck+=float3(.032,.024,.019)*(1.-smoothstep(54.,61.,P.z))*smoothstep(2.,6.,P.x)*smoothstep(47.,51.,P.z);
float contour=exp(-3.9*(P.z-62.31)*(P.z-62.31)-.774*P.y*P.y);
float wing=exp(-5.65*(P.z-64.52)*(P.z-64.52)-1.68*P.y*P.y);
float porcelain=exp(-.263*(P.z-66.78)*(P.z-66.78)-.28*(abs(P.y)-4.14)*(abs(P.y)-4.14));
bounce+=face*flesh*(float3(.046,.022,.021)*contour+float3(.049,.037,.033)*wing);
bounce+=flesh*face*porcelain*float3(.013,.007,.008);
return bounce+wet*float3(1.02,1.13,1.21)+white*float3(.043,.042,.056)
        +float3(.029,.016,.014)*lip*pow(saturate(N.z+.136),2.)+neck*flesh;
"""
def weave(label):
    graph.start(label)
    mat=graph.mat
    mat.set_editor_property('two_sided',label=='ZhaolinSilk')
    mat.set_editor_property('used_with_skeletal_mesh',True)
    mat.set_editor_property('used_with_morph_targets',True)
    dye=graph.node('VertexColor',-1870,-410)
    pos=graph.node('VertexInterpolator',-1660,-107)
    graph.wire(graph.node('PreSkinnedPosition',-1970,-102),pos,'VS')
    n=graph.node('PixelNormalWS',-1120,511)
    eye=graph.node('CameraVectorWS',-1120,709)
    if label=='ZhaolinSkin':
        rgb=graph.code('Skin planes and cheek colour',SKIN,-1050,-459,Dye=dye,P=pos)
        shine=graph.code('Soft skylight and glints',LIGHT,-597,479,C=rgb,N=n,V=eye,P=pos)
        rough='''float t=saturate(1.-abs(P.z-62.55)*1.55)*smoothstep(8.2,9.52,P.x);
float b=exp(-.14*(P.z-65.42)*(P.z-65.42)-.57*P.y*P.y)*smoothstep(8.,9.6,P.x);
float underside=smoothstep(8.15,9.,P.x)*(1.-smoothstep(62.22,62.56,P.z))*smoothstep(61.59,62.09,P.z);
float eyelid=smoothstep(5.,7.,P.x)*saturate(1.-abs(67.51-P.z))*smoothstep(1.2,2.,abs(P.y));
float cheek=exp(-.36*(P.z-66.81)*(P.z-66.81)-.24*(abs(P.y)-4.1)*(abs(P.y)-4.1));
float tip=exp(-1.81*(P.z-65.13)*(P.z-65.13)-1.42*P.y*P.y);
return .57-.063*smoothstep(.5,.89,C.r)-.111*t-.034*b+.116*underside+.027*eyelid
        +.046*cheek+.044*tip;'''
        metal,spec=0.,.24
    elif label=='ZhaolinOnyx':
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
float filament=.93+.139*sin(filamentPhase)*(1.-smoothstep(.6,2.71,fwidth(filamentPhase)));
float rim=pow(1.-saturate(dot(N,V)),3.);
float taper=1.-.29*smoothstep(3.5,7.,-P.x);
float wet=.43+.57*saturate(dot(N,V));
float comb=.48+.52*cos(P.z*.86+cos(P.y*.818)+1.4*sin(P.x*.7));
return C*(.049+.426*amber+.326*wet*horizon)+
    float3(.023,.026,.032)*hair*(.757*rim+(.32+.315*comb)*band*filament*taper+.085*comb)
    +float3(.009,.008,.007)*hair*second*taper*filament;
""",-597,479,C=rgb,N=n,V=eye,P=pos)
        rough='''float eyeZone=smoothstep(4.9,6.8,P.x)*(1.-smoothstep(.63,.98,abs(abs(P.y)-2.91)))*
        (1.-smoothstep(.52,.83,abs(P.z-68.545)));
return lerp(.36+.133*smoothstep(.002,.012,C.b-C.r)-.147*smoothstep(.024,.151,C.g-C.r),.232,eyeZone);'''
        metal,spec=.01,.31
    else:
        silk=label=='ZhaolinSilk'
        args={'UV':graph.node('TextureCoordinate',-1630,150)} if silk else {}
        rgb=graph.code('Water scroll brocade' if silk else 'Spun gold',SILK if silk else GOLD,-1050,-459,Dye=dye,P=pos,**args)
        shine=graph.code('Silk rim' if silk else 'Satin glint',
            'return C*(.089+.18*pow(1.-saturate(abs(dot(N,V))),2.6));' if silk else
            'return C*(.087+.166*pow(1.-saturate(dot(N,V)),2.));',-597,479,C=rgb,N=n,V=eye)
        rough=('return .553+.061*cos(P.z*.74+P.y*.32+.61*sin(.24*P.x))+.04*smoothstep(.1,.47,C.g);'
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
    for slot,label in [('Skin','ZhaolinSkin'),('Lacquer','ZhaolinOnyx'),('Silk','ZhaolinSilk'),('Bronze','ZhaolinGilt')]:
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

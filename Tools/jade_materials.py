"""Editable face, hair, court dress and metal for the expressive Spring Envoy.
These graphs belong to /Game/Jade. Earlier versions share no mutable assets.
"""
import unreal as u
import surface_materials as graph

# The garment and hair respond to the same courtyard light as the skin.
# Soften the skylight on cheeks. Give pale eye glints a separate response.
SKIN = """
// Centimetres in the neutral pose. Catchlights, brows and sclera occupy
// this material too, so restrict warmth and peach fuzz to living skin.
float3 c=Dye.rgb;
float a=abs(P.y);
float z=P.z;
float warmth=smoothstep(.067,.25,c.r-c.b)*smoothstep(.35,.78,c.r);
float face=smoothstep(1.1,6.7,P.x)*smoothstep(57.,61.,z);
float2 uv=P.yz*float2(28.31,24.37)+P.x*float2(-2.35,2.63);
float pore=sin(uv.x+.77*sin(uv.y*1.47))*cos(uv.y-.53*cos(uv.x*.43));
float noise=pore*(1.-smoothstep(.48,3.07,length(fwidth(uv))));
float3 complexion=c*float3(1.052,1.022,1.042);
float red=exp(-.57*(z-66.21)*(z-66.21)-.238*(a-4.08)*(a-4.08));
float outer=smoothstep(4.63,7.18,a);
float roots=smoothstep(71.,76.3,z);
float socket=exp(-.61*(a-3.04)*(a-3.04)-.95*(z-69.02)*(z-69.02));
float hollow=exp(-.68*(z-63.85)*(z-63.85)-.521*(a-4.84)*(a-4.84));
float ridge=exp(-.78*(z-66.6)*(z-66.6)-.42*(a-3.54)*(a-3.54));
float alar=exp(-3.2*(z-64.45)*(z-64.45)-.72*(a-.63)*(a-.63));
float philtrum=exp(-2.62*(z-63.31)*(z-63.31)-7.81*a*a);
complexion*=1.+.019*noise-face*(.112*outer+.194*roots+.159*socket+.085*hollow-.071*ridge+.082*alar+.052*philtrum);
complexion+=face*float3(.029,-.003,.004)*red;
return lerp(c,complexion,warmth);
"""
LIGHT = """
float side=pow(1.-saturate(dot(N,V)),3.);
float flesh=smoothstep(.12,.4,C.r-C.b);
float patch=saturate(1.-abs(P.z-62.45)*1.49)*saturate(2.53-abs(P.y))*smoothstep(7.85,9.08,P.x);
float wet=smoothstep(.825,.94,C.g)*smoothstep(.77,.91,C.b);
float ear=smoothstep(6.4,8.1,abs(P.y))*smoothstep(62.,66.,P.z);
float3 bounce=C*(.04+flesh*.027+side*.112)+float3(.045,.011,.004)*ear*flesh;
float3 neck=float3(.046,.027,.019)*smoothstep(51.,56.,P.z)*(1.-smoothstep(58.,61.,P.z));
return bounce+wet*float3(.65,.68,.73)+float3(.024,.009,.007)*patch*saturate(N.z+.18)+neck*flesh;
"""
JET = """
float hair=smoothstep(.0017,.011,Dye.b-Dye.r)*(1.-smoothstep(.039,.097,Dye.g));
float jade=smoothstep(.02,.13,Dye.g-Dye.r);
float angle=atan2(P.y,P.x+1.5);
float t=saturate((P.z-67.)/19.);
float comb=(angle+.14*sin((P.z-73.)*.24+angle))*226.;
float back=(P.y+.47*P.x+.21*sin(.49*P.z))*16.;
float wave=sin(angle*8.+cos(P.z*.31))*1.17+.74*cos(P.y*1.71+P.z*.29);
float phase=lerp(back,comb,smoothstep(-12.,-9.,P.x))+wave;
float mask=1.-smoothstep(.55,3.4,abs(ddx(phase))+abs(ddy(phase)));
float s=(sin(phase)+.64*sin(1.861*phase+.32*P.z)+.33*sin(.573*phase))*mask;
return Dye.rgb*(1.+hair*(.192+.14*s+.147*t)+jade*.23);
"""
SILK = """
float2 q=UV.xy*38.;
float2 yarn=q*float2(23.8,19.);
float fade=1.-smoothstep(.9,5.,length(fwidth(yarn)));
float twill=(sin(yarn.x)*cos(yarn.y)+.45*sin(yarn.x*.5+yarn.y))*fade;
float2 tile=q*float2(1.05,1.28);
float flow=cos(tile.x+.54*sin(tile.y))*cos(tile.x-tile.y);
float damask=(1.-smoothstep(.018,.174,abs(flow-.49)))*(1.-smoothstep(.28,1.28,length(fwidth(tile))));
float luster=saturate(.52+.48*cos(P.z*.44+.274*P.y+.052*P.x));
return Dye.rgb*float3(1.12,1.177,1.219)*(1.+.15*luster+.091*twill+.296*damask);
"""
GOLD = """
float3 q=P.xyz*1.32;
float cloud=dot(sin(q+q.yzx),cos(q.zxy*1.51))*.334;
float patina=.128*smoothstep(.21,.76,cloud);
float brush=cos(33.*q.z+.27*sin(q.x))*(1.-smoothstep(.6,4.,length(fwidth(q*29.))));
return lerp(Dye.rgb*float3(1.14,1.17,1.13),Dye.g*float3(.46,.94,.81),patina)*(1.+.041*brush);
"""


def weave(label):
    graph.start(label)
    mat=graph.mat
    mat.set_editor_property('two_sided',label=='JadeSilk')
    mat.set_editor_property('used_with_skeletal_mesh',True)
    mat.set_editor_property('used_with_morph_targets',True)
    dye=graph.node('VertexColor',-1870,-410)
    pos=graph.node('VertexInterpolator',-1660,-107)
    graph.wire(graph.node('PreSkinnedPosition',-1970,-102),pos,'VS')
    n=graph.node('PixelNormalWS',-1120,511)
    eye=graph.node('CameraVectorWS',-1120,709)
    if label=='JadeSkin':
        rgb=graph.code('Skin planes and cheek colour',SKIN,-1050,-459,Dye=dye,P=pos)
        shine=graph.code('Soft skylight and glints',LIGHT,-597,479,C=rgb,N=n,V=eye,P=pos)
        rough='return .549-.117*smoothstep(.5,.89,C.r)-.141*saturate(1.-abs(P.z-62.41)*1.68)*smoothstep(8.,9.5,P.x);'
        metal,spec=0.,.311
    elif label=='JadeOnyx':
        rgb=graph.code('Combed ink blue',JET,-1050,-459,Dye=dye,P=pos)
        shine=graph.code('Hair sheen and amber',"""
float hair=smoothstep(.002,.012,C.b-C.r)*(1.-smoothstep(.044,.12,C.g));
float iris=saturate((C.r-C.g)*14.)*smoothstep(67.,68.,P.z)*(1.-smoothstep(69.61,70.15,P.z));
float band=saturate(1.-abs(dot(N,V)-.68)*3.84);
float filament=.91+.09*sin(P.y*11.18+P.z*.46+cos(P.x*1.74));
float rim=pow(1.-saturate(dot(N,V)),3.);
return C*(.045+.22*iris)+float3(.014,.022,.034)*hair*(.69*rim+.31*band*band*filament);
""",-597,479,C=rgb,N=n,V=eye,P=pos)
        rough='return .347+.083*smoothstep(.002,.012,C.b-C.r)-.147*smoothstep(.024,.151,C.g-C.r);'
        metal,spec=.017,.352
    else:
        silk=label=='JadeSilk'
        args={'UV':graph.node('TextureCoordinate',-1630,150)} if silk else {}
        rgb=graph.code('Damask' if silk else 'Gilding',SILK if silk else GOLD,-1050,-459,Dye=dye,P=pos,**args)
        shine=graph.code('Fibre rim' if silk else 'Satin glint',
            'return C*(.046+.139*pow(1.-saturate(dot(N,V)),3.));' if silk else
            'return C*(.061+.116*pow(1.-saturate(dot(N,V)),2.));',-597,479,C=rgb,N=n,V=eye)
        rough='return .583+.052*cos(P.z*.74+P.y*.32);' if silk else 'return .298+.041*sin(P.x+P.z*1.69);'
        metal,spec=(0.,.342) if silk else (.58,.47)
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
    for slot,label in [('Skin','JadeSkin'),('Lacquer','JadeOnyx'),('Silk','JadeSilk'),('Bronze','JadeGilt')]:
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

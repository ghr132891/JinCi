"""Editable face, hair, court dress and metal for the expressive Spring Envoy.
These graphs belong to /Game/Heron. Earlier versions share no mutable assets.
"""
import unreal as u
import surface_materials as graph

# The garment and hair respond to the same courtyard light as the skin.
# Soften the skylight on cheeks. Give pale eye glints a separate response.
SKIN = """
float3 c=Dye.rgb;
float a=abs(P.y);
float2 p=P.yz*float2(21.17,27.63)+P.x*.93;
float micro=(1.-smoothstep(.72,3.66,length(fwidth(p))))*sin(p.x+1.64*sin(p.y*.73))*cos(p.y+.64*cos(1.24*p.x));
float warmth=smoothstep(.085,.36,c.r-c.b)*smoothstep(.29,.73,c.r);
float front=smoothstep(2.,7.,P.x);
float temples=smoothstep(4.9,7.43,a);
float shade=smoothstep(71.7,77.13,P.z);
float rosiness=exp(-(a-4.57)*(a-4.57)*.196-(P.z-66.31)*(P.z-66.31)*.651);
float3 skin=c*float3(1.092,1.037,1.041);
skin*=1.-front*(.127*temples+.206*shade);
skin*=1.+.015*micro;
skin+=front*float3(.028,-.009,.002)*rosiness;
return lerp(c*1.045,skin,warmth);
"""
LIGHT = """
float z=dot(N,V);
float side=pow(1.-saturate(z),3.);
float amber=smoothstep(.12,.4,C.r-C.b);
float lip=saturate(1.-abs(P.z-62.66)*1.45)*saturate(2.55-abs(P.y))*smoothstep(7.9,9.1,P.x);
float wet=smoothstep(.82,.945,C.g)*smoothstep(.78,.902,C.b);
float ear=smoothstep(6.8,8.35,abs(P.y))*smoothstep(62.,66.,P.z);
float3 bounce=C*(.046+amber*.029+side*.082)+float3(.052,.012,.004)*ear*amber;
return bounce+wet*float3(.49,.53,.6)+float3(.03,.011,.009)*lip*saturate(N.z+.18);
"""
JET = """
float hair=smoothstep(.0017,.011,Dye.b-Dye.r)*(1.-smoothstep(.039,.097,Dye.g));
float jade=smoothstep(.02,.13,Dye.g-Dye.r);
float angle=atan2(P.y,P.x+1.5);
float t=saturate((P.z-67.)/19.);
float comb=(angle+.21*sin((P.z-73.)*.24+angle))*144.;
float back=(P.y+.47*P.x+.21*sin(.49*P.z))*16.;
float phase=lerp(back,comb,smoothstep(-12.,-9.,P.x));
float mask=1.-smoothstep(.55,3.4,abs(ddx(phase))+abs(ddy(phase)));
float s=(sin(phase)+.64*sin(1.861*phase+.32*P.z)+.33*sin(.573*phase))*mask;
return Dye.rgb*(1.+hair*(.28+.153*s+.211*t)+jade*.23);
"""
SILK = """
float2 q=UV.xy*38.;
float2 yarn=q*float2(23.8,19.);
float fade=1.-smoothstep(.9,5.,length(fwidth(yarn)));
float twill=(sin(yarn.x)*cos(yarn.y)+.45*sin(yarn.x*.5+yarn.y))*fade;
float2 tile=q*float2(1.11,1.72);
float flow=cos(tile.x+.54*sin(tile.y))*cos(tile.x-tile.y);
float damask=(1.-smoothstep(.018,.174,abs(flow-.49)))*(1.-smoothstep(.28,1.28,length(fwidth(tile))));
float luster=saturate(.52+.48*cos(P.z*.44+.274*P.y+.052*P.x));
return Dye.rgb*float3(1.09,1.162,1.197)*(1.+.12*luster+.083*twill+.24*damask);
"""
GOLD = """
float3 q=P.xyz*1.32;
float cloud=dot(sin(q+q.yzx),cos(q.zxy*1.51))*.334;
float patina=.17*smoothstep(.21,.76,cloud);
float brush=cos(33.*q.z+.27*sin(q.x))*(1.-smoothstep(.6,4.,length(fwidth(q*29.))));
return lerp(Dye.rgb*float3(1.14,1.17,1.13),Dye.g*float3(.46,.94,.81),patina)*(1.+.041*brush);
"""


def weave(label):
    graph.start(label)
    mat=graph.mat
    mat.set_editor_property('two_sided',label=='HeronSilk')
    mat.set_editor_property('used_with_skeletal_mesh',True)
    mat.set_editor_property('used_with_morph_targets',True)
    dye=graph.node('VertexColor',-1870,-410)
    pos=graph.node('VertexInterpolator',-1660,-107)
    graph.wire(graph.node('PreSkinnedPosition',-1970,-102),pos,'VS')
    n=graph.node('PixelNormalWS',-1120,511)
    eye=graph.node('CameraVectorWS',-1120,709)
    if label=='HeronSkin':
        rgb=graph.code('Skin planes and cheek colour',SKIN,-1050,-459,Dye=dye,P=pos)
        shine=graph.code('Soft skylight and glints',LIGHT,-597,479,C=rgb,N=n,V=eye,P=pos)
        rough='return .536-.097*smoothstep(.5,.89,C.r)-.136*saturate(1.-abs(P.z-62.55)*1.47)*smoothstep(8.,9.5,P.x);'
        metal,spec=0.,.279
    elif label=='HeronOnyx':
        rgb=graph.code('Combed ink blue',JET,-1050,-459,Dye=dye,P=pos)
        shine=graph.code('Hair sheen and amber',"""
float hair=smoothstep(.002,.012,C.b-C.r)*(1.-smoothstep(.044,.12,C.g));
float iris=saturate((C.r-C.g)*14.)*smoothstep(67.,68.,P.z)*(1.-smoothstep(69.61,70.15,P.z));
float band=saturate(1.-abs(dot(N,V)-.68)*3.84);
float rim=pow(1.-saturate(dot(N,V)),3.);
return C*(.048+.225*iris)+float3(.013,.019,.032)*hair*(.71*rim+.42*band*band);
""",-597,479,C=rgb,N=n,V=eye,P=pos)
        rough='return .355+.134*smoothstep(.002,.012,C.b-C.r)-.147*smoothstep(.024,.151,C.g-C.r);'
        metal,spec=.017,.352
    else:
        silk=label=='HeronSilk'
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
    for slot,label in [('Skin','HeronSkin'),('Lacquer','HeronOnyx'),('Silk','HeronSilk'),('Bronze','HeronGilt')]:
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

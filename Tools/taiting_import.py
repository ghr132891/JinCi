"""Taiting bank, wet stone, moss and reflected bank. Read-only by default."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g
from mesh_io import sculpture_manifest, check_sculpture
from chengting_import import surface_parameters
import yihe_water

folder='/Game/Taiting'


def stone():
    pos=g.node('WorldPosition',-2110,-430)
    tint=g.node('VertexColor',-1650,-650)
    coord=g.node('TextureCoordinate',-2140,0)
    uv=g.code('Ashlar face','return UV*.27;',-1790,-170,2,UV=coord)
    tide=g.node('ScalarParameter',-1360,-294,parameter_name='Waterline',default_value=125.)
    coarse=g.code('Veins across blocks',"""
float2 axis=abs(P.x)>abs(P.y) ? P.yz : P.xz;
return float2(axis.x+.23*axis.y,axis.y*.47-axis.x*.16)*.0031;
""",-1760,317,2,P=pos)
    grain=g.sample('Limestone_C',-1390,62,uv)
    bed=g.sample('Limestone_C',-1390,368,coarse)
    g.output(g.sample('Limestone_N',-380,603,uv),'NORMAL')
    wet=g.code('Mineral line, rivulets and capillary rise',"""
float a=abs(P.x)>abs(P.y) ? P.y : P.x;
float m=Macro.g-.5;
float grit=Grain.r-.5;
float thread=sin(.17*a+.016*P.z+3.6*m)+.42*sin(.087*a-.005*P.z+8.*grit);
float scar=11.*grit+17.*m+1.9*sin(.137*a);
float old=1.-smoothstep(91.,148.,P.z+scar);
float streak=smoothstep(.49,1.33,thread)*old;
float edge=P.z-Level+scar*.38;
float fresh=1.-smoothstep(.3,10.+6.*streak,edge);
float chalk=1.-smoothstep(.25,2.72,abs(P.z-128.+.36*scar));
float band=smoothstep(74.,136.,P.z)*old;
float film=smoothstep(.03,.208,-m-.76*grit+.073*thread+.1*band)*(.37+.63*old);
return float4(fresh,film,streak,chalk);
""",-911,-124,4,P=pos,Level=tide,Macro=bed,Grain=grain)
    rgb=g.code('Lichen islands and rain-washed limestone',"""
float grain=Grain.g-.5;
float macroTint=Macro.r-.5;
float3 cool=Dye.rgb*float3(1.16,1.12,1.09)*clamp(1.09+1.27*grain+.86*macroTint,.68,1.4);
float3 algae=lerp(float3(.39,.57,.34),float3(.69,.75,.49),saturate(.62+2.5*grain));
float3 face=cool*lerp(float3(1.,1.,1.),algae,Wet.y)+float3(.058,.053,.038)*Wet.w;
return face*(1.-.38*Wet.x-.137*Wet.z);
""",-492,-411,Dye=tint,Wet=wet,Grain=grain,Macro=bed)
    g.output(rgb,'BASE_COLOR')
    g.output(g.code('Cool shade','return C.rgb*float3(.068,.078,.089);',-309,-88,C=rgb),'EMISSIVE_COLOR')
    g.output(g.code('Damp pore roughness',"""
return clamp(.73+.12*(R-.5)+.081*Wet.y-.37*Wet.x-.085*Wet.z,.29,.89);
""",-358,161,1,Wet=wet,R=(grain,'A')),'ROUGHNESS')
    g.scalar(.32,'SPECULAR',390)


def leaf(vines=False):
    uv=g.node('TextureCoordinate',-1670,-69)
    dye=g.node('VertexColor',-1670,-452)
    pos=g.node('WorldPosition',-1670,173)
    time=g.node('Time',-1670,456)
    flutter="""
float toss=.16*sin(dot(P.xy,float2(.17,.12))+.09*P.z+Sec*3.4);
float3 wind=float3(.91,.42,-.067)*gust*swing;
wind+=ivy*float3(toss+.107*gust,-.77*toss+.086*gust,.68*toss);
return wind*t*t;
""" if vines else 'return float3(.88,.39,-.078)*gust*t*t*swing;'
    g.output(g.code('Reed tips, fern flutter and anchored ivy',"""
float t=saturate(1.-UV.y);
float blade=1.-step(.6,abs(UV.x-.5));
float ivy=1.-step(.6,abs(UV.x-2.5));
float fern=1.-step(.6,abs(UV.x-4.5));
float gust=sin(dot(P.xy,float2(.012,.018))+Sec*1.71);
gust+=.34*sin(dot(P.xy,float2(.042,-.055))+P.z*.057+Sec*2.9);
float swing=blade*(.16+1.13*smoothstep(153.,214.,P.z))+.19*ivy+.39*fern;
"""+flutter,-955,602,UV=uv,P=pos,Sec=time),'WORLD_POSITION_OFFSET')
    coords=g.code('Mottling scale', 'return (P.xy+float2(.72,-.41)*P.z)*.058;',-1400,-780,2,P=pos)
    fleck=g.sample('Limestone_C',-1230,-534,coords)
    rgb=g.code('Branching ribs, olive tips and moss cushions',"""
float3 col=Dye.rgb;
float px=max(fwidth(UV.x),fwidth(UV.y));
float detail=1.-smoothstep(.013,.092,px);
float t=saturate(1.-UV.y);
float3 q=P*.31+.57*sin(.22*P.yzx);
float grain=dot(sin(q),cos(q.zxy));
float bits=Speckle.g-.5;
if (abs(UV.x-6.5)<.6)
{
    float speckle=dot(cos(P*5.83),sin(P.zxy*2.77));
    return saturate(col*(1.+.14*grain+.22*detail*speckle+1.92*bits));
}
if (UV.x<-.1 || UV.x>5.1) return col*(1.+.061*grain);
float blade=step(UV.x,1.1);
float fern=step(3.8,UV.x);
float s=UV.x*2.-(5.-4.*blade+4.*fern);
float d=abs(s);
float midrib=1.-smoothstep(.012,.082+px,d);
float fold=lerp(5.4,9.,fern);
float arc=t*fold-d*(1.37-.47*t)+.069*sin(12.*t+3.7*s);
float side=abs(frac(arc+.5)-.5);
float rib=(1.-smoothstep(.003,.091,side))*(1.-smoothstep(.62,1.,d));
float minor=1.-smoothstep(.015,.159,abs(frac(arc*3.+.9*d+.5)-.5));
float cap=1.-smoothstep(.78,1.,t);
float lines=(.151*midrib+lerp(.117,.052,blade)*rib+.034*minor)*detail*cap;
float edge=smoothstep(.63,1.,d);
float sheen=.096*grain+.45*bits+blade*.051*cos(28.*s+2.1*t)*detail;
float3 tint=lerp(float3(1.06,1.06,.96),float3(1.19,1.11,.93),t*edge);
float age=smoothstep(.47,1.,d)*smoothstep(.07,.249,bits+.096*grain);
float3 worn=lerp(float3(1.03,.96,1.),float3(1.93,.78,.51),age*(1.-blade));
return saturate(col*tint*worn*(1.+sheen+lines*float3(1.42,1.,.68)));
""",-1020,-230,Dye=dye,UV=uv,P=pos,Speckle=fleck)
    if vines:
        rgb=g.code('Ivy fan veins and bronze margins',"""
float2 fw=fwidth(UV);
float detail=1.-smoothstep(.027,.135,max(fw.x,fw.y));
if(abs(UV.x-2.5)>.51) return Tint.rgb;
float t=saturate(1.-UV.y);
float d=abs(UV.x*2.-5.);
float rib=1.-smoothstep(.014,.053+fw.x,d);
float run=3.8*t-(.91-.39*t)*d+.091*sin(9.*t+d*4.);
float minor=abs(frac(run+.5)-.5);
float veins=(1.-smoothstep(.012,.077+fw.y,minor))*(1.-smoothstep(.62,1.,d));
float freckle=smoothstep(.54,.93,d)*smoothstep(.58,.71,Speckle.g);
float3 sun=lerp(float3(.83,.96,1.08),float3(1.63,.94,.56),freckle);
return saturate(Tint.rgb*sun*(1.+detail*(.52*rib+.28*veins)*float3(1.46,1.,.54)));
""",-736,-498,Tint=rgb,UV=uv,Speckle=fleck)
    g.output(rgb,'BASE_COLOR')
    g.output(g.code('Thin margins in sunlight',"""
float moss=1.-step(.6,abs(UV.x-6.5));
float edge=smoothstep(.48,.97,abs(frac(UV.x)*2.-1.));
return Tint.rgb*float3(.51,.63,.32)*(.89+.28*edge)*(1.-.78*moss);
""",-440,-60,Tint=rgb,UV=uv),'SUBSURFACE_COLOR')
    g.output(g.code('Light from the pond','return Tint.rgb*float3(.093,.13,.142);',-422,110,Tint=rgb),'EMISSIVE_COLOR')
    g.output(g.code('Moss and foliage roughness',"""
return abs(UV.x-6.5)<.6 ? .84 : abs(UV.x-2.5)<.6 ? .46 : .58;
""",-431,260,1,UV=uv),'ROUGHNESS')
    g.scalar(.2,'SPECULAR',426)


def finish(name,build,apply,*,destination=folder,vines=False):
    path=destination+'/'+name
    foliage=build==leaf
    model=next(getattr(u.MaterialShadingModel,k) for k in dir(u.MaterialShadingModel)
               if k.replace('_','').upper()=='MSMTWOSIDEDFOLIAGE')
    if not g.al.does_asset_exist(path):
        assert apply,path
        g.mat=g.tools.create_asset(name,destination,u.Material,u.MaterialFactoryNew())
        if foliage:
            g.mat.set_editor_property('two_sided',True)
            g.mat.set_editor_property('shading_model',model)
        if vines:
            assert foliage
            build(vines=True)
        else:
            build()
        assert g.al.save_loaded_asset(g.mat,False)
    mat=g.al.load_asset(path)
    assert mat.get_editor_property('two_sided')==foliage
    if foliage:
        assert mat.get_editor_property('shading_model')==model
    else:
        assert any(isinstance(node,u.MaterialExpressionScalarParameter) and
                   str(node.get_editor_property('parameter_name'))=='Waterline'
                   for node in g.mel.get_material_expressions(mat))
    return mat


def bank_parameters():
    tide=surface_parameters()
    # Match the more sparsely colonised wall below the high-water mark.
    tide.shell=tide.shell.replace('soaked*smoothstep(-.45,1.19,weather)',
                                  'soaked*smoothstep(.16,1.36,weather)')
    assert 'soaked*smoothstep(.16' in tide.shell
    return tide


def install(apply):
    src=root/'Saved/Taiting/mesh'
    names=['TaitingBank']
    info=sculpture_manifest(src,folder,names,apply)
    mats={'Leaf':finish('M_TaitingLeaf',leaf,apply),'Stone':finish('M_TaitingStone',stone,apply),
          'Wood':u.load_asset('/Game/Yuzhao/M_YuZhaoWood')}
    check_sculpture(src,folder,names,mats,info,apply,'JC_TAITING')
    bank=u.load_asset(folder+'/SM_TaitingBank')
    assert [str(s.material_slot_name) for s in bank.static_materials]==['Stone','Leaf','Wood']
    assert 214916<=bank.get_num_triangles(0)<=214940
    agg=bank.get_editor_property('body_setup').get_editor_property('agg_geom')
    for key in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
        assert not agg.get_editor_property(key)
    tide=bank_parameters()
    yihe_water.make_water(apply,folder=folder,name='TaitingWater',tide=tide,shore='Taiting')
    u.log(f'JC_TAITING_READY apply={int(apply)} collision=0 wet=1')


if __name__=='__main__':
    install('-jincitaitingapply' in u.SystemLibrary.get_command_line().lower())

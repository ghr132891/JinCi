"""Read back the four pockets. Only install missing meshes on explicit apply."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g
from mesh_io import sculpture_manifest,check_sculpture

apply='-jincizesuiapply' in u.SystemLibrary.get_command_line().lower().split()
folder='/Game/Zesui'
src=root/'Saved/Zesui/mesh'
names=['Zesui'+str(i) for i in range(4)]
info=sculpture_manifest(src,folder,names,apply)
# UV.x selects reeds, cupped leaves, stems and petals. Keep all four in
# the same opaque two-sided foliage section with no alpha-card cutouts.
path=folder+'/M_ZesuiLeaf'
model=next(getattr(u.MaterialShadingModel,k) for k in dir(u.MaterialShadingModel)
           if k.replace('_','').upper()=='MSMTWOSIDEDFOLIAGE')
wind="""
float h=max(P.z+700.,0.);
float t=saturate(1.-UV.y);
float stalk=step(4.,UV.x);
float gust=sin(dot(P.xy,float2(.012,.018))+Sec*1.71);
gust+=.33*sin(dot(P.xy,float2(.033,-.024))+Sec*2.31+P.z*.031);
float rise=smoothstep(0.,5.,h);
float bend=lerp((.24+.012*h)*t*t,.00032*h*h,stalk)*rise;
return float3(.83,.41,-.071)*gust*bend;
"""
paint="""
float3 c=Dye.rgb;
float grain=.5*sin(dot(P,float3(.138,.36,.32)))+.5*cos(.78*P.y+.82*P.z);
float speckle=Stone.g-.5;
float wet=1.-smoothstep(-698.,-678.,P.z);
float t=saturate(1.-UV.y);
float u=2.*(frac(UV.x)-.5);
float d=abs(u);
float px=max(fwidth(UV.x),fwidth(UV.y));
float detail=1.-smoothstep(.012,.105,px);
float ridge=1.-smoothstep(.016,.067+px,d);
float side=t*6.-d*(1.26-.45*t)+.05*sin(14.*t+4.*u);
float veins=1.-smoothstep(.025,.121,abs(frac(side+.5)-.5));
float thread=.056*cos(33.*u+1.8*t);
float wide=step(1.5,UV.x);
float ribs=lerp(thread,.093*veins*(1.-d),wide)+.19*ridge;
float wear=smoothstep(.61,.98,d)*smoothstep(.041,.21,speckle+.12*grain);
if (UV.x>5.) return saturate(c*(.93+.12*t+.054*grain+.12*speckle+.032*veins*detail));
if (UV.x>4.) return saturate(c*(.93+.086*grain+.21*speckle));
float3 tint=lerp(float3(.82,.94,.87),float3(1.12,1.06,.91),t);
tint=lerp(tint,float3(1.21,.82,.49),wear);
return saturate(c*tint*(1.+.087*grain+.4*speckle+detail*ribs)*(1.-.27*wet));
"""
if not g.al.does_asset_exist(path):
    assert apply
    g.mat=g.tools.create_asset('M_ZesuiLeaf',folder,u.Material,u.MaterialFactoryNew())
    g.mat.set_editor_property('two_sided',True)
    g.mat.set_editor_property('shading_model',model)
    uv=g.node('TextureCoordinate',-1680,35)
    pos=g.node('WorldPosition',-1680,-224)
    dye=g.node('VertexColor',-1680,-486)
    sec=g.node('Time',-1680,400)
    coord=g.code('Wet speckles','return (P.xy+P.z*float2(.65,-.51))*.063;',-1490,-754,2,P=pos)
    stone=g.sample('Limestone_C',-1260,-713,coord)
    rgb=g.code('Branching veins and worn edges',paint,-976,-260,Dye=dye,UV=uv,P=pos,Stone=stone)
    g.output(rgb,'BASE_COLOR')
    g.output(g.code('Rooted gust',wind,-943,550,P=pos,UV=uv,Sec=sec),'WORLD_POSITION_OFFSET')
    g.output(g.code('Thin edges',"""
float edge=smoothstep(.46,.95,abs(2.*frac(UV.x)-1.));
return Tint.rgb*lerp(float3(.41,.54,.32),float3(.66,.71,.47),edge);
""",-455,-68,Tint=rgb,UV=uv),'SUBSURFACE_COLOR')
    g.output(g.code('Cool bounce','return Tint.rgb*float3(.088,.118,.134);',-449,78,Tint=rgb),'EMISSIVE_COLOR')
    g.output(g.code('Wet base','return lerp(.34,.57,smoothstep(-699.,-672.,P.z));',-435,269,1,P=pos),'ROUGHNESS')
    g.scalar(.22,'SPECULAR',436)
    assert g.al.save_loaded_asset(g.mat,False)
leaf=u.load_asset(path)
assert leaf.get_editor_property('shading_model')==model
codes=[n.get_editor_property('code') for n in g.mel.get_material_expressions(leaf)
       if isinstance(n,u.MaterialExpressionCustom)]
assert wind in codes and paint in codes
for pin in ('BASE_COLOR','WORLD_POSITION_OFFSET','SUBSURFACE_COLOR','ROUGHNESS'):
    assert g.mel.get_material_property_input_node(leaf,getattr(u.MaterialProperty,'MP_'+pin))
mats={'Stone':u.load_asset('/Game/Yurun/M_YurunStone'),'Leaf':leaf}
assert all(isinstance(m,u.Material) for m in mats.values()) and mats['Leaf'].get_editor_property('two_sided')
check_sculpture(src,folder,names,mats,info,apply,'JC_ZESUI_ASSET')
total=0
for name in names:
    mesh=u.load_asset(folder+'/SM_'+name)
    box=mesh.get_bounding_box()
    assert -718<box.min.z<-700 and -680<box.max.z<-607
    assert mesh.get_num_sections(0)==2
    total+=mesh.get_num_triangles(0)
    agg=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
    for shape in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
        assert not agg.get_editor_property(shape)
assert total==114972,total
u.log(f'JC_ZESUI_ASSET apply={int(apply)} total={total} collision=0')

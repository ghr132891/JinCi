"""Read back, or create once, the B2 cup inlay and fluid material. No mesh edits."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g

name='M_Liuzhan'
folder='/Game/Pujing'
asset=folder+'/'+name

# SM_Cup has three turquoise rings at z=67 and a capped disk at z=66.
# The other inlay vertices are jewels on the outside at z=50. Keep them fixed.
move="""
float3 q=(P.xyz-Origin.xyz)/Size;
if(q.z<61.) return float3(0.,0.,0.);
return Size*float3(q.xy*(Level.y/40.3-1.),Level.x-66.75);
"""

colour="""
float3 q=(P.xyz-Origin.xyz)/Size;
float radius=length(q.xy);
if (q.z<53. && radius>36.6) return Tint.rgb;
float rim=smoothstep(.82,1.,radius/max(1.,Level.y));
float crest=.5+.5*cos(.52*radius-2.25*T+.18*q.y);
float ring=smoothstep(.12,.22,q.z-Level.x);
float3 base=lerp(float3(.014,.105,.099),float3(.045,.245,.224),crest);
float3 glint=float3(.49,.78,.63)*(.46*ring+.23*rim);
float3 dry=float3(.085,.045,.017)*(.85+.47*ring);
return lerp(dry,base+glint,smoothstep(0.,.07,Level.z));
"""

def create():
    g.mat=g.tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    assert g.mat
    param=g.node('VectorParameter',-1590,-450,parameter_name='Bowl',
                 default_value=u.LinearColor(0.,0.,0.,1.))
    level=g.node('VectorParameter',-1590,-130,parameter_name='Level',
                 default_value=u.LinearColor(66.75,39.6,1.,0.))
    fields=dict(Origin=param,Size=(param,'A'),Level=level,P=g.node('WorldPosition',-1590,142))
    wpo=g.code('Bowl surface and concentric inlay',move,-780,-532,**fields)
    tint=g.code('Wet jade or dry bronze',colour,-870,40,
                T=g.node('Time',-1590,399),Tint=g.node('VertexColor',-1590,725),**fields)
    glow=g.code('Soft inlay bounce','return C*.32;',-432,325,C=tint)
    g.output(wpo,'WORLD_POSITION_OFFSET')
    g.output(tint,'BASE_COLOR')
    g.output(glow,'EMISSIVE_COLOR')
    g.scalar(.24,'ROUGHNESS',569)
    g.scalar(.22,'SPECULAR',653)
    g.finish()


if not g.al.does_asset_exist(asset):
    assert '-jinciliuzhanapply' in u.SystemLibrary.get_command_line().lower().split()
    create()
mat=u.load_asset(asset)
nodes=g.mel.get_material_expressions(mat)
codes=[n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom)]
assert move in codes and colour in codes
assert set(map(str,g.mel.get_vector_parameter_names(mat)))=={'Bowl','Level'}
for pin in ('WORLD_POSITION_OFFSET','BASE_COLOR','EMISSIVE_COLOR','ROUGHNESS','SPECULAR'):
    assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+pin))
cup=u.load_asset('/Game/Grotto/SM_Cup')
slots=[str(s.get_editor_property('material_interface').get_name())
       for s in cup.get_editor_property('static_materials')]
assert len(slots)==4 and slots[2:]==['M_Ritual_Inlay','M_Pilgrim_Lacquer'],slots
u.log('JC_LIUZHAN_ASSET matched=1 slots=2,3')

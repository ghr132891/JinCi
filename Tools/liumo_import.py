"""Create missing rubbing assets. Keep the original blank silk untouched."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g
apply='-jinciliumoapply' in u.SystemLibrary.get_command_line().lower().split()
folder='/Game/Liumo'
texture=folder+'/T_Liumo'
target=folder+'/M_LiumoPaper'
original='/Game/Pilgrim/M_Pilgrim_Silk'
if not g.al.does_asset_exist(texture):
    assert apply
    file=root/'Saved/Liumo/T_Liumo.png'
    assert file.is_file()
    task=u.AssetImportTask()
    for k,v in dict(filename=str(file),destination_path=folder,automated=True,save=False,replace_existing=False).items():
        task.set_editor_property(k,v)
    g.tools.import_asset_tasks([task])
    atlas,=task.get_objects()
    assert isinstance(atlas,u.Texture2D)
    atlas.set_editor_property('srgb',True)
    atlas.set_editor_property('never_stream',True)
    atlas.set_editor_property('address_x',u.TextureAddress.TA_CLAMP)
    atlas.set_editor_property('address_y',u.TextureAddress.TA_CLAMP)
    assert g.al.save_loaded_asset(atlas,False)
atlas=u.load_asset(texture)
assert atlas.get_editor_property("never_stream")
assert (atlas.blueprint_get_size_x(),atlas.blueprint_get_size_y())==(2048,1024)
# Look towards -X across the tilted page. Local +Y is left on screen.
coords="""
float2 sheet=float2(-P.y/45.,(P.x+.25)/28.)+.5;
float2 cell=float2(fmod(Plate,4.),floor(Plate*.25));
return (cell+clamp(sheet,.008,.992))*float2(.25,.5);
"""
tint="""
float edge=1.-smoothstep(20.,22.,abs(P.y));
edge*=1.-smoothstep(13.,15.,abs(P.x-1.));
float ink=saturate(Printed*Cover*edge*smoothstep(65.,68.,P.z));
return lerp(Silk.rgb,Silk.rgb*float3(.025,.065,.069),ink);
"""
if not g.al.does_asset_exist(target):
    assert apply
    g.mat=g.al.duplicate_asset(original,target)
    silk=g.mel.get_material_property_input_node(g.mat,u.MaterialProperty.MP_BASE_COLOR)
    assert silk
    pos=g.node('LocalPosition',-1510,-974)
    plate=g.node('ScalarParameter',-1510,-710,parameter_name='Plate',default_value=0.)
    uv=g.code('Rubbing plate on the scroll',coords,-1170,-850,2,P=pos,Plate=plate)
    sample=g.node('TextureSample',-838,-817,texture=atlas,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
    g.wire(uv,sample,'UVs')
    printed=g.node('ScalarParameter',-848,-1040,parameter_name='Printed',default_value=0.)
    pigment=g.code('Ink on linen',tint,-363,-532,P=pos,Cover=(sample,'A'),Silk=silk,Printed=printed)
    g.output(pigment,'BASE_COLOR')
    assert g.al.save_loaded_asset(g.mat,False)
mat=u.load_asset(target)
assert mat!=u.load_asset(original) and mat.get_editor_property('two_sided')
nodes=g.mel.get_material_expressions(mat)
codes=[n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom)]
assert coords in codes and tint in codes and any('float2 yarn' in s for s in codes)
assert [n.get_editor_property('texture') for n in nodes if isinstance(n,u.MaterialExpressionTextureSample)]==[atlas]
assert {str(n.get_editor_property('parameter_name')) for n in nodes
        if isinstance(n,u.MaterialExpressionScalarParameter)}=={'Plate','Printed'}
for pin in ('BASE_COLOR','ROUGHNESS','METALLIC'):
    assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+pin))
mesh=u.load_asset('/Game/Prelude/SM_Rubbing')
assert mesh.get_material(3)==u.load_asset(original)
u.log('JC_LIUMO_OK tiles=6 texture=2048x1024 slot=3')

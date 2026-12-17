"""Import once and audit the exposed-bed layout in a fresh UE process."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g
from zemai_import import build

args=u.SystemLibrary.get_command_line().lower().split()
arch=any(key in args for key in ('-jincigongyingapply','-jincigongyinginspect'))
edition='Gongying' if arch else 'Qianhen'
apply=f'-jinci{edition.lower()}apply' in args
folder='/Game/Qianhen'
texture=folder+'/T_Qianhen'
material=f'/Game/{edition}/M_{edition}Bed'
rgba=next(getattr(u.TextureCompressionSettings,k) for k in dir(u.TextureCompressionSettings)
          if k.replace('_','').upper()=='TCVECTORDISPLACEMENTMAP')
if not g.al.does_asset_exist(texture):
    assert apply and not arch,texture
    src=root/'Saved/Qianhen/T_Qianhen.tga'
    assert src.stat().st_size==18+4*1024**2
    task=u.AssetImportTask()
    for k,v in dict(filename=str(src),destination_path=folder,automated=True,save=False).items():
        task.set_editor_property(k,v)
    g.tools.import_asset_tasks([task])
    tex,=task.get_objects()
    assert isinstance(tex,u.Texture2D)
    for k,v in dict(compression_settings=rgba,srgb=False,address_x=u.TextureAddress.TA_CLAMP,
                    address_y=u.TextureAddress.TA_CLAMP).items():
        tex.set_editor_property(k,v)
    assert g.al.save_loaded_asset(tex,False)
tex=u.load_asset(texture)
assert tex.blueprint_get_size_x()==tex.blueprint_get_size_y()==1024
assert tex.get_editor_property('compression_settings')==rgba and not tex.get_editor_property('srgb')
assert all(tex.get_editor_property(k)==u.TextureAddress.TA_CLAMP for k in ('address_x','address_y'))
if not g.al.does_asset_exist(material):
    assert apply,material
    build(tex,arch=arch)
mat=u.load_asset(material)
nodes=g.mel.get_material_expressions(mat)
samples=[node.get_editor_property('texture').get_name() for node in nodes
         if isinstance(node,u.MaterialExpressionTextureSample)]
assert sorted(samples)==sorted(['T_Silt_C','T_Silt_C','T_Silt_N','T_Court','T_Spring_N','T_Qianhen'])
code='\n'.join(node.get_editor_property('code') for node in nodes if isinstance(node,u.MaterialExpressionCustom))
assert 'Field.r*512.' in code and 'film*=1.-.72*Contact' in code and 'float2 drift=sin' not in code
assert any(isinstance(node,u.MaterialExpressionScalarParameter) and
           str(node.get_editor_property('parameter_name'))=='Waterline' for node in nodes)
for slot in ('NORMAL','BASE_COLOR','ROUGHNESS','EMISSIVE_COLOR'):
    assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+slot))
assert u.load_asset('/Game/Zemai/M_ZemaiBed')
if arch:
    from gongying import reflection
    assert code.count(reflection)==1 and u.load_asset('/Game/Qianhen/M_QianhenBed')
u.log(f'JC_{edition.upper()}_ASSET apply={int(apply)} samples={len(samples)} size=1024')

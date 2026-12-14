"""Stage five ritual pieces into /Game/Pilgrim after pilgrim_import.py. Clean target only."""
import json
import sys
from pathlib import Path
import unreal as u

assert '-jinciimportpilgrim' in u.SystemLibrary.get_command_line().lower()
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import import_mesh
src=root/'Saved/Ritual'
folder='/Game/Pilgrim'
assets=u.EditorAssetLibrary
edit=u.MaterialEditingLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
manifest=json.loads((src/'parts.json').read_text())
assert set(manifest)=={'SM_BellWarden','SM_BeastHead','SM_SealPlinth','SM_Halo','SM_Tide'}
for name in manifest:
    assert (src/(name+'.fbx')).is_file()
    assert not assets.does_asset_exist(folder+'/'+name),name
materials={}
for name in ('Bronze','Silk','Lacquer'):
    materials[name]=u.load_asset(folder+'/M_Pilgrim_'+name)
    assert materials[name],name
for name,metal,rough in [('Inlay',.05,.38),('Carving',.33,.51),('Stone',0,.82)]:
    label='M_Ritual_'+name
    assert not assets.does_asset_exist(folder+'/'+label),label
    mat=tools.create_asset(label,folder,u.Material,u.MaterialFactoryNew())
    tint=edit.create_material_expression(mat,u.MaterialExpressionVertexColor,-560,-76)
    assert edit.connect_material_property(tint,'',u.MaterialProperty.MP_BASE_COLOR)
    for i,(field,val) in enumerate([('METALLIC',metal),('ROUGHNESS',rough)]):
        n=edit.create_material_expression(mat,u.MaterialExpressionConstant,-240,260+125*i)
        n.set_editor_property('r',float(val))
        assert edit.connect_material_property(n,'',getattr(u.MaterialProperty,'MP_'+field))
    if name=='Inlay':
        gain=edit.create_material_expression(mat,u.MaterialExpressionMultiply,-286,71)
        gain.set_editor_property('const_b',.83)
        assert edit.connect_material_expressions(tint,'',gain,'A')
        assert edit.connect_material_property(gain,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    assert assets.save_loaded_asset(mat,False)
    materials[name]=mat
for name,info in manifest.items():
    mesh=import_mesh(src/(name+'.fbx'),folder,False)
    actual=[str(slot.material_slot_name) for slot in mesh.static_materials]
    assert set(actual)==set(info['slots']),(name,actual,info['slots'])
    for i,slot in enumerate(actual):mesh.set_material(i,materials[slot])
    box=mesh.get_bounding_box()
    for k,corner in enumerate((box.min,box.max)):
        for i,coord in enumerate((corner.x,corner.y,corner.z)):
            assert abs(coord-info['bounds'][k][i])<.12,(name,k,i,coord,info['bounds'][k][i])
    assert assets.save_loaded_asset(mesh,False)
    u.log('JC_RITUAL '+name+' '+str(actual))
u.log('JC_RITUAL_READY 5 meshes, 3 new materials, all pivots and bounds checked')

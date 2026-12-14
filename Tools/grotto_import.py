"""Import the eight Grotto models once. The -JinCiCheckGrotto mode only reads saved assets."""
import json
import sys
from pathlib import Path
import unreal as u

flags=u.SystemLibrary.get_command_line().lower()
verify='-jincicheckgrotto' in flags
assert verify or '-jinciimportgrotto' in flags
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import import_mesh
folder='/Game/Grotto'
src=root/'Saved/Grotto'
assets=u.EditorAssetLibrary
manifest=json.loads((src/'parts.json').read_text())
assert set(manifest)=={'SM_Newt','SM_Shade','SM_Chime','SM_Arch','SM_Cup','SM_Lamp','SM_Stele','SM_Pump'}
label='M_Grotto_Radiance'
materials={}
for source,names in [('Pilgrim',['Silk','Lacquer','Bronze']),('Ritual',['Carving','Stone','Inlay'])]:
    for name in names:
        materials[name]=u.load_asset('/Game/Pilgrim/M_'+source+'_'+name)
        assert materials[name],name
if not verify:
    for name in manifest:
        assert (src/(name+'.fbx')).is_file()
        assert not assets.does_asset_exist(folder+'/'+name),name
    assert not assets.does_asset_exist(folder+'/'+label),label
    edit=u.MaterialEditingLibrary
    tools=u.AssetToolsHelpers.get_asset_tools()
    mat=tools.create_asset(label,folder,u.Material,u.MaterialFactoryNew())
    tint=edit.create_material_expression(mat,u.MaterialExpressionVertexColor,-520,-94)
    assert edit.connect_material_property(tint,'',u.MaterialProperty.MP_BASE_COLOR)
    rough=edit.create_material_expression(mat,u.MaterialExpressionConstant,-160,200)
    rough.set_editor_property('r',.35)
    assert edit.connect_material_property(rough,'',u.MaterialProperty.MP_ROUGHNESS)
    gain=edit.create_material_expression(mat,u.MaterialExpressionMultiply,-270,65)
    gain.set_editor_property('const_b',3.4)
    assert edit.connect_material_expressions(tint,'',gain,'A')
    assert edit.connect_material_property(gain,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    assert assets.save_loaded_asset(mat,False)
materials['Radiance']=u.load_asset(folder+'/'+label)
assert materials['Radiance'],label
for name,info in manifest.items():
    mesh=u.load_asset(folder+'/'+name) if verify else import_mesh(src/(name+'.fbx'),folder,False)
    assert isinstance(mesh,u.StaticMesh),name
    slots=[str(slot.material_slot_name) for slot in mesh.static_materials]
    assert set(slots)==set(info['slots']),(name,slots,info['slots'])
    if not verify:
        for i,slot in enumerate(slots):mesh.set_material(i,materials[slot])
        assert assets.save_loaded_asset(mesh,False)
    for index,slot in enumerate(slots):
        assert mesh.get_material(index)==materials[slot],(name,slot)
    box=mesh.get_bounding_box()
    for k,corner in enumerate((box.min,box.max)):
        for i,coord in enumerate((corner.x,corner.y,corner.z)):
            assert abs(coord-info['bounds'][k][i])<.12,(name,k,i,coord,info['bounds'][k][i])
    assert abs(box.min.x+box.max.x)<.12 and abs(box.min.y+box.max.y)<.12 and abs(box.min.z)<.12,name
    if verify:assert mesh.get_num_sections(0)==len(slots),name
    u.log('JC_GROTTO '+name+' '+str(slots)+' '+str(box))
u.log(('JC_GROTTO_READBACK' if verify else 'JC_GROTTO_IMPORTED')+' 8 meshes, 7 materials, bottom centre pivots and all expected bounds')

"""Import the 14 pivoted parts from pilgrim.py. Use a clean target to protect manual edits."""
import json
import sys
from pathlib import Path
import unreal as u

assert '-jinciimportpilgrim' in u.SystemLibrary.get_command_line().lower()
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import import_mesh
src=root/'Saved/Pilgrim'
folder='/Game/Pilgrim'
assets=u.EditorAssetLibrary
edit=u.MaterialEditingLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
manifest=json.loads((src/'parts.json').read_text())
assert len(manifest)==14
for name in manifest:
    assert (src/(name+'.fbx')).is_file()
    assert not assets.does_asset_exist(folder+'/'+name), 'Existing Pilgrim meshes must be preserved. Generate into a clean target.'

def expression(kind,x,y,**kwargs):
    n=edit.create_material_expression(mat,getattr(u,'MaterialExpression'+kind),x,y)
    for k,v in kwargs.items():n.set_editor_property(k,v)
    return n

def connect(n,pin,channel=''):
    assert edit.connect_material_property(n,channel,getattr(u.MaterialProperty,'MP_'+pin))

materials={}
for name,rough,metal in [('Silk',.69,0.),('Bronze',.29,.72),('Skin',.55,0.),('Lacquer',.42,.08)]:
    label='M_Pilgrim_'+name
    path=folder+'/'+label
    assert not assets.does_asset_exist(path),path
    mat=tools.create_asset(label,folder,u.Material,u.MaterialFactoryNew())
    mat.set_editor_property('two_sided',name=='Silk')
    tint=expression('VertexColor',-830,-260)
    if name=='Silk':
        # Use local UVs carried with each moving limb for a faint, filtered twill.
        inputs=[]
        for key in ('Dye','UV'):
            inp=u.CustomInput()
            inp.set_editor_property('input_name',key)
            inputs.append(inp)
        weave=expression('Custom',-510,-70,description='Twilled linen',inputs=inputs,
                         output_type=u.CustomMaterialOutputType.CMOT_FLOAT3,code="""
float2 yarn=UV.xy*float2(690.,530.);
float attenuation=1-saturate(length(fwidth(yarn))*.26);
float light=.038*sin(yarn.x)*cos(yarn.y)+.032*sin(yarn.x*.49+yarn.y);
return Dye.rgb*(1+attenuation*light);
""")
        assert edit.connect_material_expressions(tint,'',weave,'Dye')
        assert edit.connect_material_expressions(expression('TextureCoordinate',-830,25),'',weave,'UV')
        connect(weave,'BASE_COLOR')
    else:connect(tint,'BASE_COLOR')
    connect(expression('Constant',-270,240,r=rough),'ROUGHNESS')
    connect(expression('Constant',-270,358,r=metal),'METALLIC')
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
    u.log('JC_PILGRIM '+name+' '+str(actual))
u.log('JC_PILGRIM_READY 14 meshes, 4 materials, all pivots and bounds checked')

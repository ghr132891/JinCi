"""Stage geometry and texture channels for the surface map."""
import sys
import unreal as u
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import import_mesh
detail='-JinCiDetail' in u.SystemLibrary.get_command_line()
folder='/Game/Detail' if detail else '/Game/Courtyard'
al=u.EditorAssetLibrary
src=root/('Saved/Detail' if detail else 'Saved/Surfaces')
tools=u.AssetToolsHelpers.get_asset_tools()
def stage():
    assert (src/'scene.json').exists()
    if detail:
        assert (src/'T_Court.png').exists() and (src/'T_Bark_N.png').exists()
    for file in sorted(src.glob('SM_*.fbx')):
        if al.does_asset_exist(folder+'/Geometry/'+file.stem):continue
        mesh=import_mesh(file,folder+'/Geometry',False)
        mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        u.log('JC_SLOTS '+file.stem+' '+str([str(x.material_slot_name) for x in mesh.static_materials]))
        assert al.save_loaded_asset(mesh,False)
    for file in sorted(src.glob('T_*.png')):
        dest=folder+'/Textures'
        name=file.stem
        if al.does_asset_exist(dest+'/'+name):continue
        task=u.AssetImportTask()
        for k,v in dict(filename=str(file),destination_path=dest,automated=True,save=False).items():
            task.set_editor_property(k,v)
        tools.import_asset_tasks([task])
        tex=task.get_objects()[0]
        if name.endswith('_N'):
            tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP)
            tex.set_editor_property('srgb',False)
        elif name.endswith('_C'):
            tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_DEFAULT)
            tex.set_editor_property('srgb',False)
        elif name=='T_Court':
            tex.set_editor_property('address_y',u.TextureAddress.TA_CLAMP)
        u.log('JC_TEXTURE '+name+' '+str(tex.get_editor_property('compression_settings')))
        assert al.save_loaded_asset(tex,False)
if __name__=='__main__':stage()

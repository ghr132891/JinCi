"""Import the two non-colliding, shadow-only theatre roof meshes into UE."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import import_mesh

folder='/Game/Yanying'
apply='-jinciyanyingapply' in u.SystemLibrary.get_command_line().lower().split()
library=u.EditorAssetLibrary
for label,source,budget in [('Roof','XianDian_Roof',19884),('Skirt','ShengMu_Eaves',16656)]:
    name='SM_Yanying'+label
    original=u.load_asset('/Game/Detail/Geometry/SM_'+source)
    path=folder+'/'+name
    fresh=not library.does_asset_exist(path)
    if fresh:
        assert apply,path
        mesh=import_mesh(root/'Saved/Yanying'/(name+'.fbx'),folder,False)
    else:
        mesh=u.load_asset(path)
    assert isinstance(mesh,u.StaticMesh) and mesh.get_path_name()==path+'.'+name
    assert len(mesh.static_materials)==1
    for side in ('min','max'):
        a=getattr(original.get_bounding_box(),side)
        b=getattr(mesh.get_bounding_box(),side)
        u.log(f'JC_YANYING_BOUNDS {label} {side} {a} {b}')
        assert max(abs(getattr(a,k)-getattr(b,k)) for k in 'xy')<3.1
        assert abs(a.z-b.z)<6.
    old=original.get_num_triangles(0)
    new=mesh.get_num_triangles(0)
    assert budget*.99 <= new <= budget and new*6<old
    if fresh:
        assert library.save_loaded_asset(mesh,False)
    u.log(f'JC_YANYING_ASSET name={name} original={old} proxy={new} fresh={int(fresh)}')

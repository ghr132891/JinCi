"""Import only missing court shadow meshes and check all five against the map assets."""
from pathlib import Path
import sys
import unreal as u

root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import import_mesh

apply = '-jincixianjingapply' in u.SystemLibrary.get_command_line().lower().split()
library = u.EditorAssetLibrary
assets = [
    ('XianDian_Roof','Yanying','Roof',152748,19884),
    ('ShengMu_Eaves','Yanying','Skirt',206096,16656),
    ('ShengMu_Roof','Xianjing','Hall',200612,20172),
    ('North_Pavilion','Xianjing','North',146132,42868),
    ('South_Pavilion','Xianjing','South',87568,22952)]
for source,folder,label,original_count,budget in assets:
    original = u.load_asset('/Game/Detail/Geometry/SM_'+source)
    name = 'SM_'+folder+label
    path = '/Game/'+folder+'/'+name
    fresh = not library.does_asset_exist(path)
    if fresh:
        assert apply and folder=='Xianjing',path
        mesh = import_mesh(root/('Saved/'+folder)/(name+'.fbx'),'/Game/'+folder,False)
    else:
        mesh = u.load_asset(path)
    assert mesh.get_path_name()==path+'.'+name
    assert len(mesh.static_materials)==1 and mesh.get_num_sections(0)==1
    assert original.get_num_triangles(0)==original_count
    count = mesh.get_num_triangles(0)
    assert budget*.99<=count<=budget and count*3<original_count, (name,count)
    agg = mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
    for key in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
        assert not agg.get_editor_property(key), (name,key)
    for side in ('min','max'):
        a = getattr(original.get_bounding_box(),side)
        b = getattr(mesh.get_bounding_box(),side)
        dx,dy,dz = (abs(getattr(a,k)-getattr(b,k)) for k in 'xyz')
        u.log(f'JC_XIANJING_BOUNDS {label} {side} {dx:.2f} {dy:.2f} {dz:.2f}')
        assert max(dx,dy)<3.1 and dz<6., (name,a,b)
    if fresh:
        assert library.save_loaded_asset(mesh,False)
    u.log(f'JC_XIANJING_ASSET name={name} original={original_count} proxy={count} fresh={int(fresh)}')

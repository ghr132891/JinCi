"""Verify each imported courtyard tile against its source materials and geometry."""
import json
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import import_mesh

apply='-jincifentingapply' in u.SystemLibrary.get_command_line().lower().split()
src=root/'Saved/Fenting'
al=u.EditorAssetLibrary
folder='/Game/Fenting'
materials={}
total=0
for name in ['SM_Undergrowth','SM_Garden_Layers']:
    obj=u.load_asset('/Game/Detail/Geometry/'+name)
    total+=obj.get_num_triangles(0)
    for i,slot in enumerate(obj.static_materials):
        mat=obj.get_material(i)
        assert mat and materials.setdefault(str(slot.material_slot_name),mat)==mat
manifest=json.loads((src/'tiles.json').read_text())
assert set(manifest)=={f'SM_Fenting_{i}' for i in range(9) if i!=4}
pending=[]
for name,spec in manifest.items():
    path=folder+'/'+name
    fresh=not al.does_asset_exist(path)
    if fresh:
        assert apply,path
        mesh=import_mesh(src/(name+'.fbx'),folder,False)
        pending.append(mesh)
    else:
        mesh=u.load_asset(path)
    count=mesh.get_num_triangles(0)
    slots=[str(s.material_slot_name) for s in mesh.static_materials]
    u.log(f'JC_FENTING_ASSET {name} triangles={count}/{spec["triangles"]} fresh={int(fresh)}')
    assert 0<=spec['triangles']-count<20 and mesh.get_num_sections(0)==len(slots)
    assert set(slots)==set(spec['slots'])
    for i,key in enumerate(slots):
        if fresh: mesh.set_material(i,materials[key])
        assert mesh.get_material(i)==materials[key]
    box=mesh.get_bounding_box()
    for v,prior in zip([box.min,box.max],spec['bounds']):
        assert (v-u.Vector(*prior)).length()<.2,(name,v,prior)
    agg=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
    for shape in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
        assert not agg.get_editor_property(shape)
    total-=count
assert total==0,total
for mesh in pending:
    assert al.save_loaded_asset(mesh,False)
u.log(f'JC_FENTING_ASSET ready=8 new={len(pending)}')

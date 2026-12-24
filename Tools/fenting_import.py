"""Verify each imported courtyard tile against its source materials and geometry."""
import json
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import import_mesh

flags=u.SystemLibrary.get_command_line().lower().split()
patch='-jincitairangapply' in flags or '-jincitairangcheck' in flags
north='-jincidonggenapply' in flags or '-jincidonggencheck' in flags
east=north or patch or '-jincigenzuoapply' in flags or '-jincigenzuocheck' in flags
qiangyin='-jinciqiangyinapply' in flags or '-jinciqiangyincheck' in flags
qinggen=qiangyin or '-jinciqinggenapply' in flags or '-jinciqinggencheck' in flags
bailuo=qinggen or '-jincibailuoapply' in flags or '-jincibailuocheck' in flags
zhiya=east or bailuo or '-jincizhiya' in flags or '-jincizhiyaapply' in flags
xiye=zhiya or '-jincixiye' in flags or '-jincixiyeapply' in flags
genpan=xiye or '-jincigenpan' in flags or '-jincigenpanapply' in flags
series='Donggen' if north else 'Tairang' if patch else 'Genzuo' if east else 'Qiangyin' if qiangyin else 'Qinggen' if qinggen else 'Bailuo' if bailuo else 'Zhiya' if zhiya else 'Xiye' if xiye else 'Genpan' if genpan else 'Fenting'
apply=('-jinci'+series.lower()+'apply') in flags
src=root/'Saved'/series
if genpan: src=src/'mesh'
al=u.EditorAssetLibrary
folder='/Game/'+series
tag='JC_'+series.upper()+'_ASSET'
materials={}
total=0
for name in ['SM_Undergrowth','SM_Garden_Layers']:
    obj=u.load_asset('/Game/Detail/Geometry/'+name)
    total+=obj.get_num_triangles(0)
    for i,slot in enumerate(obj.static_materials):
        mat=obj.get_material(i)
        assert mat and materials.setdefault(str(slot.material_slot_name),mat)==mat
manifest=json.loads((src/('parts.json' if genpan else 'tiles.json')).read_text())
if north:
    total=53646
    assert set(manifest)=={'SM_Donggen_6'} and manifest['SM_Donggen_6']['triangles']==total
elif patch:
    total=75690
    assert set(manifest)=={'SM_Tairang_8'} and manifest['SM_Tairang_8']['triangles']==total
elif east:
    total=59558
    assert set(manifest)=={'SM_Genzuo_8'} and manifest['SM_Genzuo_8']['triangles']==total
elif bailuo:
    assert set(manifest)=={f'SM_{series}_5'}
    total=106699 if qiangyin else 77448 if qinggen else 56183
    assert manifest[f'SM_{series}_5']['triangles']==total
elif genpan:
    assert set(manifest)=={f'SM_{series}_{i}' for i in range(3)}
    total=209091 if zhiya else 143403 if xiye else 104819
    assert sum(s['triangles'] for s in manifest.values())==total
else:
    assert set(manifest)=={f'SM_Fenting_{i}' for i in range(9) if i!=4}
if xiye:
    from xiye_material import leaf
    materials['Leaf']=leaf(apply and not (bailuo or east),zhiya)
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
    u.log(f'{tag} {name} triangles={count}/{spec["triangles"]} fresh={int(fresh)}')
    assert 0<=spec['triangles']-count<20 and mesh.get_num_sections(0)==len(slots)
    assert set(slots)==set(spec['slots'])
    if genpan:
        prior='Genzuo' if patch else 'Fenting' if east else 'Qinggen' if qiangyin else 'Bailuo' if qinggen else 'Fenting' if bailuo else 'Xiye' if zhiya else 'Genpan' if xiye else 'Fenting'
        old=u.load_asset('/Game/'+prior+'/'+name.replace(series,prior))
        assert old.get_num_sections(0)==len(slots)==5
        assert set(slots)=={str(s.material_slot_name) for s in old.static_materials}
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
u.log(f'{tag} ready={len(manifest)} new={len(pending)}')

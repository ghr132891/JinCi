"""Import the north-east rushes, western returns or north-west ferns as a pair. Keep earlier banks."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest,check_sculpture

args=u.SystemLibrary.get_command_line().split()
west=any(a in args for a in ('-JinCiXidunApply','-JinCiXidunCheck'))
fern=any(a in args for a in ('-JinCiXijueApply','-JinCiXijueCheck'))
assert not (west and fern)
edition='Xijue' if fern else 'Xidun' if west else 'Beipu'
tag='JC_'+edition.upper()
apply=f'-JinCi{edition}Apply' in args
assert apply != (f'-JinCi{edition}Check' in args)
folder='/Game/Chuiman/'+edition
source=root/'Saved'/edition/'mesh'
names=['Xijue2','Xijue5'] if fern else ['Xidun0','Xidun2'] if west else ['Beipu3','Beipu7']
info=sculpture_manifest(source,folder,names,apply)
refs=('Xidun/SM_Xidun2','SM_Chuiman5') if fern else ('SM_Chuiman0','SM_Chuiman2') if west else ('Beidun/SM_Beidun3','SM_Chuiman7')
old=[u.load_asset('/Game/Chuiman/'+p) for p in refs]
mats={str(s.material_slot_name):old[0].get_material(i) for i,s in enumerate(old[0].static_materials)}
assert list(mats)==['Stone','Leaf','Wood'] and mats['Leaf'].get_name()=='M_ChuimanLeaf'
assert [old[1].get_material(i) for i in range(3)]==list(mats.values())
check_sculpture(source,folder,names,mats,info,apply,tag)
counts=(27578,36730) if fern else (45330,24428) if west else (35832,39340)
for label,previous,count in zip(names,old,counts):
    mesh=u.load_asset(folder+'/SM_'+label)
    assert [str(s.material_slot_name) for s in mesh.static_materials]==list(mats)
    assert mesh.get_num_sections(0)==3 and 0<=count-mesh.get_num_triangles(0)<10
    bounds=mesh.get_bounding_box()
    ref=previous.get_bounding_box()
    if west:
        assert ref.min.x>-2970. and abs(bounds.min.x+3006.)<.2
        assert abs(bounds.min.y-ref.min.y)<.2 and abs(bounds.min.z-ref.min.z)<.2
        assert mesh.get_num_triangles(0)==previous.get_num_triangles(0)+606
    else:
        assert (bounds.min-ref.min).length()<.2
    assert (bounds.max-ref.max).length()<.2
    agg=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
    for key in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
        assert not agg.get_editor_property(key)
    u.log(f'{tag}_OK apply={int(apply)} mesh={label} tris={mesh.get_num_triangles(0)} collision=0')

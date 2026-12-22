"""Import the terrace or ridge crown with the same materials and no collision."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest,check_sculpture

args=u.SystemLibrary.get_command_line().lower().split()
ridge=any(flag in args for flag in ('-jincilingcuiapply','-jincilingcuicheck'))
edition='Lingcui' if ridge else 'Taibai'
tag='JC_'+edition.upper()
apply='-jinci'+edition.lower()+'apply' in args


def verify(name,source,old_path,prior,count,slots):
    src=root/'Saved'/edition/source
    folder='/Game/'+edition
    info=sculpture_manifest(src,folder,[name],apply)
    old=u.load_asset(old_path)
    assert old and old.get_num_triangles(0)==prior
    mats={str(slot.material_slot_name):old.get_material(j) for j,slot in enumerate(old.static_materials)}
    assert list(mats)==slots and all(mats.values())
    check_sculpture(src,folder,[name],mats,info,apply,tag+'_IMPORT')
    mesh=u.load_asset(folder+'/SM_'+name)
    assert mesh.get_num_triangles(0)==count and mesh.get_num_sections(0)==2
    assert all(mesh.get_material(j)==old.get_material(j) for j in range(2))
    agg=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
    for key in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
        assert not agg.get_editor_property(key)


if ridge:
    verify('Lingcui_Ridge_E1','mesh','/Game/Cengbai/SM_Cengbai_Ridge_E1',93930,93930,['Bark','Spray'])
    verify('LingcuiSprays','eave','/Game/Qinian/SM_QinianSprays',54630,74406,['Twig','Spray'])
else:
    verify('Taibai','mesh','/Game/Linglan/SM_Linglan',73460,72180,['Bark','Spray'])
u.log(f'{tag}_OK apply={int(apply)} trees={33 if ridge else 10} collision=0')

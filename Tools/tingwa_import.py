"""Add the ceramic step mesh and audio without overwriting existing assets."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest,check_sculpture

apply='-jincitingwaapply' in u.SystemLibrary.get_command_line().lower().split()
src=root/'Saved/Tingwa/mesh'
folder='/Game/Tingwa'
mats={s:u.load_asset('/Game/Detail/Materials/M_'+s) for s in ('Limestone','Glaze','Gilt')}
assert all(mats.values())
info=sculpture_manifest(src,folder,['Tingwa'],apply)
check_sculpture(src,folder,['Tingwa'],mats,info,apply,'JC_TINGWA_MESH')
mesh=u.load_asset(folder+'/SM_Tingwa')
assert mesh.get_num_triangles(0)==2088 and mesh.get_num_sections(0)==3
b=mesh.get_bounding_box()
assert abs(b.max.z-4.41)<.05 and abs(b.min.z+.7)<.05
assert abs(b.max.x-34.4)<.05 and abs(b.max.y-47.8)<.05
agg=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
for shape in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
    assert not agg.get_editor_property(shape)
path=folder+'/S_Tingwa'
if apply and not u.EditorAssetLibrary.does_asset_exist(path):
    task=u.AssetImportTask()
    for field,value in dict(filename=str(src/'S_Tingwa.wav'),destination_path=folder,
            destination_name='S_Tingwa',automated=True,save=True,replace_existing=False).items():
        task.set_editor_property(field,value)
    if hasattr(u,'SoundFactory'):
        task.set_editor_property('factory',u.SoundFactory())
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
clip=u.load_asset(path)
assert isinstance(clip,u.SoundWave) and clip.get_editor_property('num_channels')==1
assert abs(clip.get_editor_property('duration')-.45)<.001
u.log('JC_TINGWA_ASSET triangles=2088 materials=3 mono=1 seconds=0.45')

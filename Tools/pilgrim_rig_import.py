"""UE 5.9 classic FBX import for the rig, clean targets only."""
import json
from pathlib import Path
import unreal as u

args = u.SystemLibrary.get_command_line().lower()
assert '-jinciimportpilgrim' in args
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
src=root/'Saved/Rig'
folder='/Game/PilgrimRig'
assets=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
def set_props(obj,**props):
    for key,val in props.items():
        obj.set_editor_property(key,val)
    return obj

def ingest(name,opt):
    f=src/(name+'.fbx')
    assert f.is_file() and not assets.does_asset_exist(folder+'/'+name)
    task=set_props(u.AssetImportTask(),filename=str(f),destination_path=folder,automated=True,
                   options=opt,save=False,replace_existing=False)
    tools.import_asset_tasks([task])
    items=task.get_objects()
    u.log('JC_RIG_INGEST '+str(items))
    return items

def build():
    assert not assets.does_asset_exist(folder+'/SK_ShenTing'), 'Use a fresh rig target.'
    opt=set_props(u.FbxImportUI(),import_mesh=True,import_as_skeletal=True,import_materials=False,
                  import_textures=False,import_animations=False,create_physics_asset=False,
                  automated_import_should_detect_type=False,
                  mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH)
    set_props(opt.skeletal_mesh_import_data,
              vertex_color_import_option=u.VertexColorImportOption.REPLACE,
              normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    items=ingest('SK_ShenTing',opt)
    mesh=next(obj for obj in items if isinstance(obj,u.SkeletalMesh))
    skel=mesh.get_editor_property('skeleton')
    assert skel
    # Keep the source materials usable by the earlier static mesh variant.
    slots=list(mesh.get_editor_property('materials'))
    names=[str(s.material_slot_name) for s in slots]
    u.log('JC_RIG_SLOTS '+str(names))
    assert set(names)=={'Silk','Skin','Bronze','Lacquer'}
    mats=[]
    for label,slot in zip(names,slots):
        target=folder+'/M_ShenTing_'+label
        assert not assets.does_asset_exist(target)
        mat=assets.duplicate_asset('/Game/Pilgrim/M_Pilgrim_'+label,target)
        assert mat
        mat.set_editor_property('used_with_skeletal_mesh',True)
        slot.set_editor_property('material_interface',mat)
        mats.append(mat)
    mesh.set_editor_property('materials',slots)
    for obj in mats+[skel,mesh]:
        assert assets.save_loaded_asset(obj,False)
    u.log('JC_RIG_SAVED '+str(mesh.get_path_name()))
    return mesh


mesh=assets.load_asset(folder+'/SK_ShenTing') if '-jinciinspectrig' in args else build()
skel=mesh.get_editor_property('skeleton')
clips=json.loads((src/'clips.json').read_text())
if '-jinciinspectrig' not in args:
    for tag,frames in clips.items():
        name='A_ST_'+tag
        settings=set_props(u.FbxImportUI(),import_mesh=False,import_as_skeletal=True,
                           import_materials=False,import_textures=False,import_animations=True,
                           skeleton=skel,automated_import_should_detect_type=False,
                           mesh_type_to_import=u.FBXImportType.FBXIT_ANIMATION)
        set_props(settings.anim_sequence_import_data,use_default_sample_rate=False,
                  custom_sample_rate=60,import_bone_tracks=True)
        anim=next(a for a in ingest(name,settings) if isinstance(a,u.AnimSequence))
        assert anim.get_name()==name, anim.get_path_name()
        assert abs(anim.get_play_length()-frames/60.)<.001, anim.get_play_length()
        assert assets.save_loaded_asset(anim,False)
        u.log('JC_RIG_ANIM '+name+' '+str(anim.get_play_length()))

baseline = skel.get_reference_pose()
expected=json.loads((src/'bind.json').read_text())
u.log('JC_RIG_JOINTS '+str(baseline.get_bone_names()))
assert set(str(n) for n in baseline.get_bone_names())==set(expected)
for slot in mesh.get_editor_property('materials'):
    mat=slot.material_interface
    u.log('JC_RIG_MATERIAL '+str(mat))
    assert mat and mat.get_path_name().startswith(folder+'/M_ShenTing_')
    assert mat.get_editor_property('used_with_skeletal_mesh')
for n,(p,t) in expected.items():
    position = baseline.get_bone_pose(n,u.AnimPoseSpaces.WORLD).translation
    u.log('JC_RIG_WORLD '+n+' '+str(position))
    assert (position-u.Vector(*t)).length()<.08, (n,position,t)
samples=json.loads((src/'samples.json').read_text())
options=set_props(u.AnimPoseEvaluationOptions(),optional_skeletal_mesh=mesh)
largest=0.
count=0
for tag,frames in clips.items():
    anim=assets.load_asset(folder+'/A_ST_'+tag)
    assert anim.get_editor_property('skeleton')==skel
    assert abs(anim.get_play_length()-frames/60.)<.001
    for frame, coords in samples[tag].items():
        t=min(anim.get_play_length(),int(frame)/60.)
        sample=anim.get_anim_pose_at_time(t,options)
        for name,point in coords.items():
            actual=sample.get_bone_pose(name,u.AnimPoseSpaces.WORLD).translation
            delta=(actual-u.Vector(*point)).length()
            largest=max(largest,delta)
            count+=1
        assert largest<.2, (tag,frame,largest)
u.log('JC_RIG_IMPORTED '+str(mesh.get_path_name())+' '+str(count)+' animated joint samples, max deviation '+str(largest)+' cm')

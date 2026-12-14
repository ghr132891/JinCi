"""UE 5.9. Import only the new detail meshes, or inspect the saved version."""
import sys
import json
from pathlib import Path
import unreal as u

flags=u.SystemLibrary.get_command_line().lower()
assert '-jinciimportpilgrim' in flags and '-jinciimportgrotto' in flags
apply='-jinciatelierapply' in flags
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import atelier_materials as surfaces
from mesh_io import import_mesh

src=root/'Saved/Atelier'
folder=surfaces.FOLDER
lib=u.EditorAssetLibrary
rig='/Game/PilgrimRig/'
heron='-jinciheron' in flags
willow='-jinciwillow' in flags
jade='-jincijade' in flags
yun='-jinciyun' in flags
assert sum((yun,jade,heron,willow))<=1
expressive=heron or jade or yun
hero='SK_ShenTingYun' if yun else 'SK_ShenTingJade' if jade else 'SK_ShenTingHeron' if heron else 'SK_ShenTingWillow' if willow else 'SK_ShenTingHero'
creature=('SM_NewtDetail','SM_NewtJaw','SM_NewtTail')


def props(obj,**kw):
    for k,v in kw.items():
        obj.set_editor_property(k,v)
    return obj


def get(path):
    obj=lib.load_asset(path)
    assert obj,path
    return obj


def bone_list(mesh):
    component=u.SkeletalMeshComponent()
    component.set_skeletal_mesh_asset(mesh)
    assert component.get_num_bones()==21
    def one(i):
        name=component.get_bone_name(i)
        return str(name),str(component.get_parent_bone(name)),component.get_ref_pose_transform(i)
    return [one(i) for i in range(21)]


def read_skeleton(skel):
    ref=skel.get_reference_pose()
    return [(str(n),ref.get_bone_pose(n,u.AnimPoseSpaces.WORLD)) for n in ref.get_bone_names()]


def compare_pose(old,new):
    assert len(old)==len(new)==21
    for a,b in zip(old,new):
        assert a[:-1]==b[:-1],(a,b)
        p,q=a[-1],b[-1]
        assert (p.translation-q.translation).length()<.02,(a,b)
        assert (p.scale3d-q.scale3d).length()<.001,(a,b)
        dot=sum(getattr(p.rotation,k)*getattr(q.rotation,k) for k in 'xyzw')
        assert abs(dot)>.99999,(a,b)


def compare_animations(old,new):
    clips=('Idle','Walk','Run','Jump','Dodge','Seal','Echo','Hurt','Drink')
    bones=[x[0] for x in bone_list(old)]
    largest=0.
    count=0
    args=[props(u.AnimPoseEvaluationOptions(),optional_skeletal_mesh=m) for m in (old,new)]
    for label in clips:
        anim=get(rig+'A_ST_'+label)
        assert anim.get_editor_property('skeleton')==new.get_editor_property('skeleton')
        assert anim.get_play_length()>0
        for i in range(11):
            t=anim.get_play_length()*i/10
            a,b=[anim.get_anim_pose_at_time(t,opt) for opt in args]
            for name in bones:
                pa=a.get_bone_pose(name,u.AnimPoseSpaces.WORLD)
                pb=b.get_bone_pose(name,u.AnimPoseSpaces.WORLD)
                largest=max(largest,(pa.translation-pb.translation).length())
                count+=1
    assert count==2079 and largest<.08,(count,largest)
    u.log('JC_ATELIER_RIG bones=21 actions=9 samples=%d max_cm=%.6f'%(count,largest))


def character():
    old=get(rig+'SK_ShenTing')
    skel=get(rig+'SK_ShenTing_Skeleton')
    assert skel==old.get_editor_property('skeleton')
    before=read_skeleton(skel)
    reference=bone_list(old)
    destination='/Game/Yun' if yun else '/Game/Jade' if jade else '/Game/Heron' if heron else '/Game/Willow' if willow else folder
    materials={k:surfaces.make(v,apply) for k,v in surfaces.HERO.items()
               if not expressive and (not willow or k not in surfaces.WILLOW)}
    if yun:
        import yun_materials
        materials=yun_materials.costume(destination,apply)
    elif jade:
        import jade_materials
        materials=jade_materials.costume(destination,apply)
    elif heron:
        import heron_materials
        materials=heron_materials.costume(destination,apply)
    elif willow:
        materials.update({k:surfaces.make(v,apply,folder=destination) for k,v in surfaces.WILLOW.items()})
    else:
        materials['Lacquer']=get(rig+'M_ShenTing_Lacquer')
    target=destination+'/'+hero
    fresh=not lib.does_asset_exist(target)
    if fresh:
        f=(root/'Saved/Yun/mesh' if yun else root/'Saved/Jade/mesh' if jade else root/'Saved/Heron/mesh' if heron else root/'Saved/Willow/mesh' if willow else src)/(hero+'.fbx')
        assert apply and f.is_file(),target
        ui=props(u.FbxImportUI(),import_mesh=True,import_as_skeletal=True,import_materials=False,
                 import_textures=False,import_animations=False,create_physics_asset=False,skeleton=skel,
                 automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH)
        props(ui.skeletal_mesh_import_data,update_skeleton_reference_pose=False,use_t0_as_ref_pose=False,
              import_morph_targets=expressive,vertex_color_import_option=u.VertexColorImportOption.REPLACE,
              normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
        task=props(u.AssetImportTask(),filename=str(f),destination_path=destination,destination_name=hero,
                   options=ui,automated=True,replace_existing=False,save=False)
        u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        items=task.get_objects()
        assert len(items)==1 and isinstance(items[0],u.SkeletalMesh),items
        mesh=items[0]
    else:
        mesh=get(target)
    assert mesh.get_path_name()==target+'.'+hero
    assert mesh.get_editor_property('skeleton')==skel
    compare_pose(before,read_skeleton(skel))
    compare_pose(reference,bone_list(mesh))
    slots=list(mesh.get_editor_property('materials'))
    assert len(slots)==4 and {str(s.material_slot_name) for s in slots}==set(materials)
    if fresh:
        for slot in slots:
            slot.set_editor_property('material_interface',materials[str(slot.material_slot_name)])
        mesh.set_editor_property('materials',slots)
    for slot in mesh.get_editor_property('materials'):
        assert slot.material_interface==materials[str(slot.material_slot_name)]
        assert slot.material_interface.get_editor_property('used_with_skeletal_mesh')
    if expressive:
        assert not mesh.get_editor_property('physics_asset')
        names=[m.get_name() for m in mesh.get_editor_property('morph_targets')]
        assert len(names)==2 and all(any(n.endswith(t) for n in names) for t in ('Blink','Resolve')), names
        u.log('JC_HERON_IMPORT '+str(names))
    compare_animations(old,mesh)
    # Never save all dirty packages. The legacy importer can mark the shared
    # skeleton dirty even when the reference data is unchanged.
    if fresh:
        assert lib.save_loaded_asset(mesh,False)
    u.log('JC_ATELIER_HERO '+mesh.get_path_name())


def newt():
    mats={k:surfaces.make(v,apply) for k,v in surfaces.NEWT.items()}
    for source,names in [('Grotto',['Radiance']),('Ritual',['Carving','Inlay','Stone']),('Pilgrim',['Silk'])]:
        for n in names:
            mats[n]=get('/Game/'+('Pilgrim' if source=='Ritual' else source)+'/M_'+source+'_'+n)
    manifest=src/'newt/parts.json'
    data=json.loads(manifest.read_text()) if manifest.exists() else {}
    for n in creature:
        target=folder+'/'+n
        fresh=not lib.does_asset_exist(target)
        if fresh:
            f=src/(n+'.fbx')
            assert apply and f.is_file() and n in data,target
            mesh=import_mesh(f,folder,False)
        else:
            mesh=get(target)
        assert isinstance(mesh,u.StaticMesh) and mesh.get_path_name()==target+'.'+n
        slots=[str(s.material_slot_name) for s in mesh.static_materials]
        assert set(slots)<=set(mats) and 'Lacquer' in slots,(n,slots)
        for i,key in enumerate(slots):
            if fresh:
                mesh.set_material(i,mats[key])
            assert mesh.get_material(i)==mats[key],(n,key)
        box=mesh.get_bounding_box()
        count=mesh.get_num_triangles(0)
        if data:
            item=data[n]
            # Classic static FBX import removes degenerate triangles. Require
            # the exact material set and keep the small reduction visible.
            removed=item['triangles']-count
            assert set(slots)==set(item['slots']) and 0<=removed<=item['triangles']*.001,(n,slots,count,item)
            u.log('JC_ATELIER_BUILD %s source=%d render=%d dropped=%d'%(n,item['triangles'],count,removed))
            for corner,expected in zip([box.min,box.max],item['bounds']):
                assert (corner-u.Vector(*expected)).length()<.18,(n,corner,expected)
        assert count>0 and box.min.z>-.1
        if n==creature[0]:
            assert abs(box.min.z)<.10 and box.max.z>115
        if fresh:
            assert lib.save_loaded_asset(mesh,False)
        u.log('JC_ATELIER_NEWT %s triangles=%d minZ=%.3f'%(n,count,box.min.z))


if '-jincinewtonly' not in flags:
    character()
if '-jinciheroonly' not in flags:
    newt()
u.log('JC_ATELIER_OK apply=%d'%int(apply))

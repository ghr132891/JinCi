"""Check the west cypress groves, creating missing sectors only on explicit apply."""
from itertools import product
from math import cos, radians, sin, sqrt
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest,check_sculpture

flags=u.SystemLibrary.get_command_line().lower().split()
apply='-jincixibaiapply' in flags
folder='/Game/Xibai'
src=root/'Saved/Xibai/mesh'
names=[f'Xibai_0_{side}_{i}' for side in range(2) for i in range(3)]
info=sculpture_manifest(src,folder,names,apply)
mats={'Bark':u.load_asset('/Game/Detail/Materials/M_Bark'),
      'Spray':u.load_asset('/Game/Baixi/M_BaixiTips')}
assert all(mats.values())
check_sculpture(src,folder,names,mats,info,apply,'JC_XIBAI')
# Reproject the padded bounds from the actual map into the 90-degree
# horizontal field of view of the default high-water gameplay benchmark.
world=u.EditorLoadingAndSavingUtils.load_map(str(root/'Content/Maps/L_JinCi_Detail.umap'))
assert world and world.get_path_name().startswith('/Game/Maps/L_JinCi_Detail.')
owners={}
for actor in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
    if not isinstance(actor,u.StaticMeshActor):
        continue
    component=actor.static_mesh_component
    mesh=component.static_mesh
    if mesh and mesh.get_name() in ('SM_Grove_Court_0_0','SM_Grove_Court_0_1'):
        key=mesh.get_name()[-1]
        assert key not in owners
        owners[key]=component.get_world_transform()
assert len(owners)==2


def side_plane(mesh,transform,side):
    box=mesh.get_bounding_box()
    corners=product(*[(getattr(box.min,k),getattr(box.max,k)) for k in 'xyz'])
    points=[u.MathLibrary.transform_location(transform,u.Vector(*corner)) for corner in corners]
    def limits(k):
        values=[getattr(p,k) for p in points]
        pad=.002*(max(values)-min(values))  # Tree->SetBoundsScale(1.004f)
        return min(values)-pad,max(values)+pad
    # Positive is inside the side plane. Test the most inward corner.
    x=limits('x')[1]
    y=limits('y')[1-side]
    z=limits('z')[0]
    forward=(x+4593.9233)*cos(radians(10))-(z-673.6093)*sin(radians(10))
    return (forward-(y-84)*(2*side-1))/sqrt(2)


for side,trees in enumerate(((4,8,4),(4,8,5))):
    base=u.load_asset(f'/Game/Baixi/SM_Baixi_0_{side}')
    assert base.get_num_triangles(0)==7346*sum(trees)
    transform=owners[str(side)]
    original=side_plane(base,transform,side)
    distances=[]
    boxes=[]
    for i,n in enumerate(trees):
        mesh=u.load_asset(folder+f'/SM_Xibai_0_{side}_{i}')
        assert mesh.get_num_sections(0)==2 and mesh.get_num_triangles(0)==7346*n
        distances.append(side_plane(mesh,transform,side))
        boxes.append(mesh.get_bounding_box())
        agg=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
        for key in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
            assert not agg.get_editor_property(key)
    u.log(f'JC_XIBAI_FOV side={side} original_cm={original:.2f} sectors_cm={distances}')
    assert original>0 and max(distances)<0
    for attr,reduce in [('min',min),('max',max)]:
        for axis in 'xyz':
            merged=reduce(getattr(getattr(box,attr),axis) for box in boxes)
            assert abs(merged-getattr(getattr(base.get_bounding_box(),attr),axis))<.1
u.log(f'JC_XIBAI_OK apply={int(apply)} sectors=6 trees=33 triangles=242418 collision=0')

if '-jincicezhi' in flags or '-jincicezhiapply' in flags:
    apply='-jincicezhiapply' in flags
    folder='/Game/Cezhi'
    src=root/'Saved/Cezhi/mesh'
    names=['Cezhi_0_0','Cezhi_0_1']
    info=sculpture_manifest(src,folder,names,apply)
    check_sculpture(src,folder,names,mats,info,apply,'JC_CEZHI')
    for side,name in enumerate(names):
        mesh=u.load_asset(folder+'/SM_'+name)
        old=u.load_asset(f'/Game/Xibai/SM_Xibai_0_{side}_0')
        assert mesh.get_num_sections(0)==2 and mesh.get_num_triangles(0)==44744
        assert all(mesh.get_material(i)==old.get_material(i) for i in (0,1))
        clearance=side_plane(mesh,owners[str(side)],side)
        assert clearance<0
        a,b=mesh.get_bounding_box(),old.get_bounding_box()
        assert abs(a.min.z-b.min.z)<.1 and (a.min-b.min).length()<40 and (a.max-b.max).length()<40
        agg=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
        for key in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
            assert not agg.get_editor_property(key)
        u.log(f'JC_CEZHI_FOV side={side} clearance_cm={clearance:.2f}')
    u.log(f'JC_CEZHI_OK apply={int(apply)} sectors=2 trees=8 triangles=89488 collision=0')

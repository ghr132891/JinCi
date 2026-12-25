"""Keep the court stonework, excluding six duplicate timber placeholders."""
import bpy
import sys
import bmesh
from collections import Counter
from pathlib import Path

out=Path(__file__).resolve().parents[1]/'Saved/Chengfang/mesh'
out.mkdir(exist_ok=True,parents=True)
original=bpy.data.objects['SM_Court_Terraces']
assert original.matrix_world.is_identity
mesh=original.data.copy()
# The detail map already supplies a dressed column on each stone plinth.
# Remove only isolated twelve-sided cylinders from the stone terrace copy.
indices=set()
for x in (1390,2070,2690):
    for y in (-3500,3500):
        post={v.index for v in mesh.vertices if v.co.z in (148.,760.) and
              abs((v.co.x-x)**2+(v.co.y-y)**2-40**2)<.05}
        assert len(post)==24 and not indices.intersection(post),(x,y,len(post))
        indices.update(post)
caps={p.index for p in mesh.polygons if set(p.vertices)<=indices}
assert len(caps)==84 and len(indices)==144
assert all((p.index in caps)==(mesh.materials[p.material_index].name=='Timber') for p in mesh.polygons)
assert all(not indices.intersection(p.vertices) for p in mesh.polygons if p.index not in caps)


def face_keys(data,skip):
    col=data.color_attributes['Col'].data
    uv=data.uv_layers['Surface'].data
    normals=data.corner_normals
    def corner(i):
        xyz=data.vertices[data.loops[i].vertex_index].co
        return (tuple(xyz),tuple(col[i].color),tuple(uv[i].uv),
                tuple(round(v,5) for v in normals[i].vector))
    return Counter((p.material_index,tuple(corner(i) for i in p.loop_indices))
                   for p in data.polygons if p.index not in skip)


before=face_keys(mesh,caps)
bm=bmesh.new()
bm.from_mesh(mesh)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index in indices],context='VERTS')
bm.to_mesh(mesh)
bm.free()
mesh.update()
assert before==face_keys(mesh,set()),'retained terrace faces changed'
name='SM_ChengfangStone'
if '--jiaopu' in sys.argv or '--shouyan' in sys.argv:
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from jiaopu import dress
    edition='Shouyan' if '--shouyan' in sys.argv else 'Jiaopu'
    out=out.parents[1]/edition/'mesh'
    out.mkdir(parents=True,exist_ok=True)
    name='SM_'+edition+'Stone'
    assert not (out/(name+'.fbx')).exists()
    dress(mesh,False,face_keys)
    if edition=='Shouyan':
        from shouyan import returns
        returns(mesh,face_keys)
assert not (out/(name+'.fbx')).exists()
obj=bpy.data.objects.new(name,mesh)
bpy.context.scene.collection.objects.link(obj)
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
bpy.context.view_layer.objects.active=obj
assert bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH'},
    axis_forward='-Y',axis_up='Z',colors_type='LINEAR',mesh_smooth_type='FACE',use_triangles=True)=={'FINISHED'}
print('JC_CHENGFANG_STONE removed=6 retained=',len(mesh.loop_triangles),[m.name for m in mesh.materials])

"""Export a copy of the court walkways without the old 100 stair caps."""
import bpy
import sys
import bmesh
from collections import Counter
from itertools import product
from pathlib import Path

out=Path(__file__).resolve().parents[1]/'Saved/Baijie/mesh'
out.mkdir(exist_ok=True,parents=True)
original=bpy.data.objects['SM_Court_Walkways']
assert original.matrix_world.is_identity
mesh=original.data.copy()
# Blender stores -Y. Both signs occur, so the same matching rule covers all four.
corners={(1450*s+236*a,j*(1780-60*i)+30*b,-684+28*i+15.5*c)
         for s,j,a,b,c in product((-1,1),repeat=5) for i in range(25)}
assert len(corners)==800
indices={v.index for v in mesh.vertices if tuple(v.co) in corners}
assert len(indices)==800,len(indices)
caps={p.index for p in mesh.polygons if set(p.vertices)<=indices}
assert len(caps)==600,len(caps)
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
assert before==face_keys(mesh,set()),'non-stair faces changed'
name='SM_BaijieWalkways'
if '--jiaopu' in sys.argv or '--xiguang' in sys.argv:
    landing='--xiguang' in sys.argv
    assert not (landing and '--jiaopu' in sys.argv)
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from jiaopu import dress
    version='Xiguang' if landing else 'Jiaopu'
    out=out.parents[1]/version/'mesh'
    out.mkdir(parents=True,exist_ok=True)
    name=f'SM_{version}Walkways'
    assert not (out/(name+'.fbx')).exists()
    dress(mesh,True,face_keys,landing=landing)
obj=bpy.data.objects.new(name,mesh)
bpy.context.scene.collection.objects.link(obj)
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
bpy.context.view_layer.objects.active=obj
assert bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH'},
    axis_forward='-Y',axis_up='Z',colors_type='LINEAR',mesh_smooth_type='FACE',use_triangles=True)=={'FINISHED'}
print('JC_BAIJIE_WALKWAYS removed=100 retained=',len(mesh.loop_triangles),[m.name for m in mesh.materials])

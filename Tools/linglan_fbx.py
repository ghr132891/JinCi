"""Run with Blender against the two exported versions of the eastern court."""
from pathlib import Path
import bpy
import numpy as np

saved=Path(__file__).resolve().parents[1]/'Saved'


def load(file):
    bpy.ops.object.select_all(action='DESELECT')
    assert bpy.ops.import_scene.fbx(filepath=str(file),colors_type='LINEAR')=={'FINISHED'}
    obj,=[o for o in bpy.context.selected_objects if o.type=='MESH']
    mesh=obj.data
    def read(seq,key,n=1,t=np.float32):
        a=np.empty(len(seq)*n,t)
        seq.foreach_get(key,a)
        return a.reshape(-1,n)
    points=read(mesh.vertices,'co',3)*(1,-1,1)
    idx=read(mesh.loops,'vertex_index',1,np.int32).reshape(-1,3)
    color=read(mesh.color_attributes[0].data,'color',4) if mesh.color_attributes else None
    assert np.isfinite(points).all()
    return points,idx,color


for tag in ('','Shade'):
    old,src,tint=load(saved/'Baixi'/f'SM_Baixi{tag}_2_1.fbx')
    new,faces,color=load(saved/'Linglan/mesh'/f'SM_Linglan{tag}.fbx')
    assert src.shape==faces.shape and np.array_equal(tint,color)
    shift=new-old
    moved=np.linalg.norm(shift,axis=1)>.01
    assert np.allclose(shift[moved],(480.,1540.,0.),atol=.015)
    assert moved.sum()*10==len(old)
    assert (moved[faces].all(axis=1)==moved[faces].any(axis=1)).all()
    # Moving the tree changes some triangulation diagonals in the FBX.
    # Cancel internal edges and compare the oriented patch boundaries.
    changed=np.flatnonzero(np.any(src!=faces,axis=1))
    assert not len(changed) or (not tag and moved[src[changed]].all() and moved[faces[changed]].all())
    def boundary(tris):
        from collections import Counter
        edges=Counter((a,b) for row in tris for a,b in zip(row,np.roll(row,-1)))
        return edges-Counter({(b,a):n for (a,b),n in edges.items()})
    assert set(src[changed].flat)==set(faces[changed].flat)
    assert boundary(src[changed])==boundary(faces[changed])
    def overlaps(points,idx):
        tri=points[idx]
        return np.count_nonzero(((tri.max(axis=1)>=(1500.,1780.,1260.)) &
                                 (tri.min(axis=1)<=(3980.,2880.,1960.))).all(axis=1))
    print(tag or 'Crown','vertices',len(new),'moved',moved.sum(),'overlap',overlaps(old,src),overlaps(new,faces))
    assert overlaps(old,src)>0 and overlaps(new,faces)==0

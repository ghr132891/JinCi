"""Compare the original eastern ridge to a split mesh or new foliage in Blender."""
import sys
from pathlib import Path
import bpy
import numpy as np

root=Path(__file__).resolve().parents[1]/'Saved'


def values(collection,key,n,dtype=np.float32):
    a=np.empty(len(collection)*n,dtype=dtype)
    collection.foreach_get(key,a)
    return a.reshape((-1,n))


def read(series,tile,suffix=''):
    path=root/series/'mesh'/f'SM_{series}_Ridge_E{tile}{suffix}.fbx'
    assert bpy.ops.import_scene.fbx(filepath=str(path))=={'FINISHED'}
    obj,=bpy.context.selected_objects
    m=obj.data
    assert len(m.loops)==len(m.polygons)*3
    corners=values(m.loops,'vertex_index',1,np.int32).ravel()
    pos=values(m.vertices,'co',3)[corners]
    uv=values(m.uv_layers.active.data,'uv',2)
    rgba=values(m.color_attributes['Col'].data,'color',4)
    normal=values(m.corner_normals,'vector',3)
    slot=values(m.polygons,'material_index',1)
    assert len(rgba)==len(corners)
    row=np.c_[np.c_[pos,uv,rgba,normal].reshape(len(m.polygons),-1),slot]
    return np.array(obj.matrix_world),row


def packed(rows):
    # Sort entire oriented faces, retaining duplicate counts and corner order.
    assert np.isfinite(rows).all()
    rows[rows==0]=0
    return np.sort(np.ascontiguousarray(rows).view('S'+str(rows.strides[0])).ravel())


for tile in range(2):
    transform,full=read('Dongbai',tile)
    if '--cengbai' in sys.argv:
        m,new=read('Cengbai',tile)
        assert np.array_equal(transform,m)
        bark=full[full[:,-1]==0]
        assert len(bark)==(32,31)[tile]*942
        assert np.array_equal(packed(bark),packed(new[new[:,-1]==0])),tile
        leaves=new[new[:,-1]==1,:-1].reshape(-1,3,12)
        assert np.isfinite(leaves).all()
        # All coincident twig roots and midribs must move together.
        corners=leaves.reshape(-1,12)
        _,first,indices=np.unique(corners[:,:3],axis=0,return_index=True,return_inverse=True)
        assert np.all(corners[:,8]==corners[first[indices.ravel()],8])
        print('JC_CENGBAI_MATCH',tile,'bark',len(bark),'leaves',len(leaves))
        continue
    a,top=read('Yinlin',tile)
    b,low=read('Yinlin',tile,'_Low')
    assert np.array_equal(transform,a) and np.array_equal(transform,b)
    assert np.array_equal(packed(full),packed(np.vstack((top,low)))),tile
    print('JC_YINLIN_MATCH',tile,len(full),len(top),len(low))

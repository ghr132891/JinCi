"""Open the published Qinian .blend and compare to the existing eaves. No save."""
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree
import numpy as np

root=Path(__file__).resolve().parents[1]
data=bpy.data

def vertices(obj):
    coords=np.empty(len(obj.data.vertices)*3,dtype=np.float32)
    obj.data.vertices.foreach_get('co',coords)
    return coords.reshape(-1,3)*np.array([1.,-1.,1.])

def test():
    packed={i.name.split('.')[0] for i in data.images if i.packed_file}
    assert {'T_Bark_C','T_Bark_N','T_Spray'}<=packed and bpy.context.scene.camera
    print('QC_PACKED',sorted(packed))
    bole,tips,ground=objects=[data.objects['SM_Qinian'+s] for s in ('Bole','Sprays','Earth')]
    for obj in objects:
        mesh=obj.data
        coords=vertices(obj)
        assert np.isfinite(coords).all() and len(coords)>500
        assert len(mesh.color_attributes['Col'].data)==len(mesh.loops)
        tex=np.empty(2*len(mesh.loops),np.float32)
        mesh.uv_layers.active.data.foreach_get('uv',tex)
        assert np.isfinite(tex).all() and np.ptp(tex)>1
        assert all(f.material_index<len(mesh.materials) for f in mesh.polygons)
        print(obj.name, 'tris',len(mesh.loop_triangles),'min',coords.min(0),'max',coords.max(0))
    assert (vertices(bole)[:,0]>4150).all()
    assert (vertices(tips)[:,2]>675).all()
    # ±1.2 cm deflection at the outermost tips. Check against the overall
    # UE extents of the north eave and the raised beams on the route.
    with data.libraries.load(str(root/'Art/JinCi_Detail.blend'),link=False) as (src,dst):
        dst.objects=[n for n in src.objects if n.startswith(('SM_ShengMu_','SM_Court_Walkways','SM_North_Gallery','SM_North_Pavilion'))]
    assert len(dst.objects)==8
    for obj in dst.objects:
        assert not obj.parent and obj.scale[:]==(1.,1.,1.) and obj.rotation_euler[:]==(0.,0.,0.)
        envelope=vertices(obj)+np.array(obj.location)*[1.,-1.,1.]
        print('Envelope',obj.name,envelope.min(0),envelope.max(0))
        if obj.name.startswith('SM_ShengMu_'):
            assert 2000<envelope[:,0].min()<4000
            for piece in objects:
                gap=vertices(piece)[:,1].min()-envelope[:,1].max()
                print('JC_QINIAN_EAVE',obj.name,piece.name,'gap_cm=%.2f'%gap)
                assert gap>1.2
        else:
            # Real triangles for the walkways with three separate arms.
            tree=BVHTree.FromPolygons([obj.location + v.co for v in obj.data.vertices],
                                      [p.vertices[:] for p in obj.data.polygons])
            for piece in objects:
                bvh=BVHTree.FromPolygons([v.co for v in piece.data.vertices],[p.vertices[:] for p in piece.data.polygons],epsilon=1.2)
                pairs=tree.overlap(bvh)
                print('JC_QINIAN_WALK',obj.name,piece.name,'overlap',len(pairs))
                assert not pairs
    print('JC_QINIAN_GEOMETRY_OK',sum(len(o.data.loop_triangles) for o in objects))

test()

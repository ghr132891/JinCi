"""Read-only comparison of the carved pillars with their neighbours.

blender -b --disable-autoexec Art/JinCi_ChiLong.blend --python-exit-code 1 -P Tools/chilong_check.py
The same test runs against Saved/ChiLong/mesh/study.blend before publication.
"""
import json
from pathlib import Path

import bpy
from mathutils.bvhtree import BVHTree
import numpy as np


root = Path(__file__).resolve().parents[1]
pivot = (3220, 0, 150)
centers = (-1770, -1280, -805, -341, 341, 805, 1280, 1770)
axes = np.array([1., -1., 1.])


def read(items, field, width, dtype=np.float32):
    buffer = np.empty(len(items)*width, dtype=dtype)
    items.foreach_get(field, buffer)
    return buffer.reshape(-1, width)


def world(obj):
    """Convert saved Blender positions to the court's UE centimetres."""
    assert obj.type == 'MESH' and not obj.parent and not obj.modifiers, obj.name
    np.testing.assert_allclose(np.array(obj.matrix_basis)[:3,:3], np.eye(3), atol=1e-6)
    v = read(obj.data.vertices, 'co', 3)
    assert len(v) and np.isfinite(v).all(), obj.name
    return (v + np.array(obj.location))*axes


def surfaces(filename, names):
    # No added objects are linked to the scene. Use exactly the triangles
    # in the source files, including the lamp brackets and door furniture.
    with bpy.data.libraries.load(str(root/'Art'/filename), link=True) as (src,dst):
        assert set(names) <= set(src.objects), set(names)-set(src.objects)
        dst.objects = list(names)
    for obj in dst.objects:
        xyz = world(obj)
        tri = read(obj.data.loop_triangles, 'vertices', 3, np.int32)
        yield obj.name, BVHTree.FromPolygons(xyz,tri,all_triangles=True)


def column(obj, ref, y):
    xyz = world(obj)
    m = obj.data
    assert ref['parent'] is None and tuple(ref['origin']) == pivot
    np.testing.assert_allclose(np.array(obj.location)*axes, pivot, atol=.001)
    np.testing.assert_allclose([xyz.min(0)-pivot,xyz.max(0)-pivot],ref['bounds'],atol=.002)
    np.testing.assert_allclose([xyz[:,2].min(),xyz[:,2].max()],[150,873],atol=.002)
    # Verify the center of the foot, in addition to the shared pivot.
    sole = xyz[xyz[:,2] < 150.01, :2]
    np.testing.assert_allclose((sole.min(0)+sole.max(0))*.5, [3220,y], atol=1.)
    names = [s.name for s in m.materials]
    assert names == ref['slots'] and sorted(names) == ['Carving','Cinnabar','Stone'], names
    tris = read(m.loop_triangles, 'vertices', 3, np.int32)
    ids = read(m.loop_triangles, 'material_index', 1, np.int32).ravel()
    assert set(ids) == {0,1,2} and len(tris) == ref['triangles'], obj.name
    dye = read(m.color_attributes['Col'].data, 'color', 4)
    uv = read(m.uv_layers.active.data, 'uv', 2)
    assert len(m.loops) == len(uv) == len(dye)
    assert np.isfinite(dye).all() and np.isfinite(uv).all()
    assert np.ptp(dye[:,:3],axis=0).min() > .01 and np.ptp(uv) > .1
    # The shaft intentionally enters the joint in the beam. Test only
    # protruding carvings, and use all vertices to bound the passage.
    shape = tris[ids == names.index('Carving')]
    carved = xyz[np.unique(shape)]
    print('JC_CHILONG_PART',obj.name,'triangles',len(tris),'carving',len(shape),
          'carved_min',carved.min(0).round(2),'carved_max',carved.max(0).round(2))
    return xyz, BVHTree.FromPolygons(xyz,shape,all_triangles=True)


def check():
    assert abs(bpy.context.scene.unit_settings.scale_length-.01) < 1e-6
    parts = json.loads((root/'Saved/ChiLong/mesh/parts.json').read_text())
    names = ['SM_ChiLong%02d'%i for i in range(1,9)]
    assert set(parts) == {o.name for o in bpy.context.scene.objects if o.type == 'MESH'} == set(names)
    bounds,drakes = [],{}
    for name,y in zip(names, centers):
        xyz,drakes[name] = column(bpy.context.scene.objects[name],parts[name],y)
        bounds.append((xyz[:,1].min(),xyz[:,1].max()))
    gap = min(b[0]-a[1] for a,b in zip(bounds,bounds[1:]))
    # ACourtRunner's vertical capsule has a 35 cm radius. Keep that
    # strip clear even above the character, including the whiskers.
    left,right = bounds[3][1],bounds[4][0]
    assert gap > 0 and left < -35 and right > 35, bounds
    print('JC_CHILONG_AXIS left=%.2f right=%.2f clear_cm=%.2f min_between_cm=%.2f' %
          (left,right,right-left,gap))
    checks = 0
    neighbours = {
        'JinCi_Detail.blend': ('SM_ShengMu_Frame','SM_ShengMu_Doors','SM_Shades',
                                'SM_ShengMu_Gallery','SM_ShengMu_Eaves','SM_Architrave'),
        'JinCi_Portico.blend': ('SM_PorticoPulls','SM_PorticoPanels','SM_PorticoSill','SM_PorticoTreads')
    }
    for filename, objects in neighbours.items():
        for other, tree in surfaces(filename,objects):
            for name,dragon in drakes.items():
                cross = tree.overlap(dragon)
                assert not cross,(name,other,len(cross))
                checks += 1
    print('JC_CHILONG_GEOMETRY_OK triangles=%d checks=%d' %
          (sum(p['triangles'] for p in parts.values()),checks))


if __name__ == '__main__':
    check()

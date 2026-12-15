"""Read a Tingying study or master, then round-trip both FBXs in fresh scenes.

Blender -b --factory-startup --python-exit-code 1 -P Tools/tingying_check.py
Pass -- --study to force the draft, even if a published master exists.
"""
import json
from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'Tools'))
sys.dont_write_bytecode = True
from tingying_lilies import PADS, FLOWERS, BUDS

out = root / 'Saved/Tingying/mesh'
bank, lilies = 'SM_TingyingBank', 'SM_TingyingLilies'
slots = {bank: ['Stone','Leaf','Wood'], lilies: ['Leaf']}
flood, drained, bed = 125., 125.-955., -700.


def courses(xyz, triangles):
    # All nine beds must be present on both sides of each entrance. Shoot
    # slightly offset rays so that open mortar joints do not count as holes.
    tree = BVHTree.FromPolygons(xyz.tolist(), triangles.tolist(), all_triangles=True)
    for a,b in ((1,0),(0,1),(-1,0),(0,-1)):
        for u in (-1920,1920):
            for z in (139,58,-18,-109,-198,-302,-410,-519,-650):
                hits = []
                for t in (u-11,u,u+11):
                    # Start inside the backing, before any outer rock ledges.
                    origin = (a*2972-b*t,b*2972+a*t,z)
                    hit = tree.ray_cast(origin,(-a,-b,0),23)[0]
                    if hit:
                        hits.append(3000-a*hit.x-b*hit.y)
                assert any(29 < d < 49 for d in hits), (a,b,u,z,hits)


def stems(xyz, indices):
    # Intersect the actual triangles with Z=0, then test each plant's base.
    a = xyz[indices]
    b = a[:,(1,2,0)]
    cut = (a[:,:,2] < 0) & (b[:,:,2] >= 0)
    lo, hi = a[cut], b[cut]
    hits = lo + (hi-lo) * (-lo[:,2:3]/(hi[:,2:3]-lo[:,2:3]))
    assert (len(PADS),len(FLOWERS),len(BUDS)) == (122,6,7)
    gaps = []
    for x,y,_ in PADS+FLOWERS+BUDS:
        delta = np.linalg.norm(hits[:,:2]-(x,y), axis=1)
        gaps.append(delta.min())
    assert max(gaps) < 3, max(gaps)
    print('TINGYING_CONTACT roots=%d max_distance_cm=%.3f' % (len(gaps),max(gaps)))

def inspect(obj, info, source, expected, floating):
    name, mesh = obj.name, obj.data
    assert obj.type == 'MESH' and obj.parent is None, name
    assert info['origin'] == [0,0,0] and info['parent'] is None, name
    lift = flood if source != 'FBX' and name == floating else 0.
    transform = np.eye(4)
    transform[2,3] = lift
    np.testing.assert_allclose(obj.matrix_world, transform, atol=1.e-5)
    assert list(mesh.materials.keys()) == info['slots'] == expected[name], name
    assert mesh.uv_layers.active and mesh.color_attributes.get('Col'), name
    mesh.calc_loop_triangles()
    tris = mesh.loop_triangles
    assert len(tris) == info['triangles'], name
    indices = np.empty(len(tris)*3, dtype=np.int32)
    tris.foreach_get('vertices', indices)
    indices = indices.reshape((-1,3))
    labels = np.asarray([t.material_index for t in tris])
    counts = np.bincount(labels).tolist()
    assert len(counts) == len(expected[name]) and all(counts), (name,counts)
    # Local positions are centimetres with Y mirrored relative to the court.
    xyz = np.asarray([v.co for v in mesh.vertices], dtype=np.float64)
    xyz[:,1] *= -1
    assert np.isfinite(xyz).all(), name
    limits = np.array([xyz.min(axis=0),xyz.max(axis=0)])
    np.testing.assert_allclose(limits, info['bounds'], atol=.01, rtol=0)
    a,b,c = xyz[indices].transpose(1,0,2)
    areas = np.linalg.norm(np.cross(b-a,c-a), axis=1)*.5
    assert areas.min() > 1.e-6, (name,'degenerate triangles',sum(areas <= 1.e-6))
    clearance = np.abs(xyz[:,:2]).min()
    assert clearance > 700, (name,clearance)
    # No face may span the corridor even if its vertices clear the axes.
    assert np.all(a[:,:2]*b[:,:2] > 0) and np.all(a[:,:2]*c[:,:2] > 0), name
    if name == floating:
        assert np.abs(xyz[:,:2]).max() < 2870
        assert -6 < limits[0,2] < 0 < limits[1,2] < 50
        assert limits[1,2]+drained < bed
        stems(xyz, indices)
    else:
        assert limits[0,2] < bed < flood < limits[1,2]
        courses(xyz, indices[labels == 0])
    print('TINGYING_MESH', source, name, 'tris',len(tris),'slots',counts,
          'clear_cm=%.3f area_min=%.8f'%(clearance,areas.min()),
          'z_cm',limits[:,2].round(3).tolist(), flush=True)
    return counts


def check(source, *, directory=out, expected=slots, floating=lilies, on_fbx=None):
    parts = json.loads((directory/'parts.json').read_text())
    assert set(parts) == set(expected)
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
    assert abs(bpy.context.scene.unit_settings.scale_length-.01) < 1.e-6
    assert {o.name for o in bpy.data.objects if o.type == 'MESH'} == set(parts)
    refs = {k:inspect(bpy.data.objects[k],v,source.name,expected,floating) for k,v in parts.items()}
    for name, info in parts.items():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.unit_settings.scale_length = .01
        bpy.ops.import_scene.fbx(filepath=str(directory/(name+'.fbx')), colors_type='LINEAR')
        meshes = [o for o in bpy.data.objects if o.type == 'MESH']
        assert len(meshes) == 1 and meshes[0].name == name, name
        assert inspect(meshes[0], info, 'FBX', expected, floating) == refs[name], name
        if on_fbx is not None:
            on_fbx(meshes[0])
    print(f'TINGYING_CHECK meshes={len(parts)} fbx={len(parts)} courses=72 degenerate=0 triangles=%d' %
          sum(v['triangles'] for v in parts.values()))


if __name__ == '__main__':
    master = root/'Art/JinCi_Tingying.blend'
    check(master if master.exists() and '--study' not in sys.argv else out/'study.blend')

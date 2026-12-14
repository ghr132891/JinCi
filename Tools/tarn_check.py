"""Read-only B3 mesh and landing checks, in game-local centimetres.

Blender -b --factory-startup --python-exit-code 1 -P Tools/tarn_check.py [-- --hanguang]
Inspect the single prototypes in the production blend or the draft, then
load each FBX into a fresh in-memory scene. Never import the generator.
"""
import json
import sys
from collections import Counter
from math import cos, pi, sin
from pathlib import Path
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


root = Path(__file__).resolve().parents[1]
edition = 'Hanguang' if '--hanguang' in sys.argv else 'Tarn'
mesh_dir = root / 'Saved' / edition / 'mesh'
source = root / 'Art' / ('JinCi_'+edition+'.blend')
if not source.is_file():
    source = mesh_dir / (edition+'.blend')
parts = json.loads((mesh_dir / 'parts.json').read_text())
names = tuple('SM_'+edition+key for key in ('Steps','Pier','Light'))
tolerance = .01


def footing(tree, x, y, base, height, radius):
    # Shoot upwards from below the floor, then across the bare shaft.
    bottom = tree.ray_cast((x, y, -5.), (0., 0., 1.), 10.)[0]
    assert bottom and abs(bottom.z-base) < tolerance, ('base', x, y, bottom)
    sides = [tree.ray_cast((x+s*90., y, height), (-s, 0., 0.), 90.)[0] for s in (-1, 1)]
    assert all(sides), (x, y, height, sides)
    left, right = sides
    assert abs((left.x+right.x)*.5-x) < 1. and radius[0] < (right.x-left.x)*.5 < radius[1], sides


def landings(tree):
    # WaterPalace::BuildCistern and Balcony measurement points. The two
    # lowest steps are flush with the original pond bed, not extra tiles.
    targets = [(0, 1410, 270), (1240, 680, 270), (-1240, 680, 150)]
    targets.extend((0, 890-(i+.5)*490/6, 270+(i+1)*200/6) for i in range(6))
    targets.extend((s*680, 859-62*i, 240-30*i) for i in range(9) for s in (-1, 1))
    targets.extend((-1240, 865-50*i, 240-30*i) for i in range(4))
    assert len(targets) == 31
    max_error = 0.
    for x,y,top in targets:
        hit = tree.ray_cast((x,y,550.), (0.,0.,-1.), 560.)[0]
        if top == 0:
            assert hit is None or abs(hit.z) < tolerance, ('pond bed', x, y, hit)
            continue
        assert hit is not None, ('missing tread', x, y)
        max_error = max(max_error, abs(hit.z-top))
        assert abs(hit.z-top) < tolerance, (x, y, top, hit.z)
    if edition == 'Hanguang':
        # Probe a wider corridor on each side of the centreline. Carved
        # brass end caps must stay out of the player's actual path.
        for x,y,top in targets:
            if top == 0:
                continue
            for dx in (-78.,78.):
                # A single ray can fall inside a recessed mortar joint.
                # A 10 cm wide sole should bear on at least
                # two rays. No sample may protrude above the tread.
                heights = [tree.ray_cast((x+dx+s,y,550.),(0.,0.,-1.),560.)[0]
                           for s in (-5.,0.,5.)]
                assert all(heights) and max(v.z for v in heights)<top+tolerance, (x+dx,y,top,heights)
                error, second, gap = sorted(abs(v.z-top) for v in heights)
                # At least one exact contact, a second within 1 mm, and
                # mortar backing no deeper than the designed 4 cm recess.
                assert error < tolerance and second < .1 and gap < 4.01, (x+dx,y,top,heights)
                max_error = max(max_error,error)
        print('JC_HANGUANG_CLEAR width_cm=156 samples=58')
    for x in (-135, 135):
        for y in (488, 774):
            footing(tree, x, y, .25, 94., (14., 19.))
    return max_error


def inspect(obj, name, label):
    info = parts[name]
    assert info['origin'] == [0,0,0] and not info['parent']
    assert obj.type == 'MESH' and obj.parent is None, name
    data = obj.data
    assert data.uv_layers.active and data.color_attributes.get('Col'), name
    slots = list(data.materials.keys())
    assert slots == info['slots'] and len(set(slots)) == len(slots), (name, slots, info['slots'])
    data.calc_loop_triangles()
    tris = data.loop_triangles
    counts = Counter(slots[t.material_index] for t in tris)
    assert len(tris) == info['triangles'] and set(counts) == set(slots), (name, counts)
    # Convert Blender's mirrored Y back to the UE landmark coordinates.
    xyz = np.asarray([obj.matrix_world @ v.co for v in data.vertices], dtype=np.float64)
    xyz[:,1] *= -1
    assert np.isfinite(xyz).all()
    limits = np.array([xyz.min(axis=0), xyz.max(axis=0)])
    np.testing.assert_allclose(limits, info['bounds'], atol=tolerance, rtol=0)
    if name.endswith(('Pier','Steps')):
        tree = BVHTree.FromPolygons(xyz.tolist(), [t.vertices[:] for t in tris], all_triangles=True)
        if name.endswith('Steps'):
            error = landings(tree)
            print('JC_TARN_BASE', label, 'landings=31 bed=2 feet=4 max_cm=%.6f' % error)
        else:
            footing(tree, 0, -4.8, 0., 159., (35., 43.))
            print('JC_TARN_PIER', label, 'foot=(0,-4.8,0)')
    print('JC_TARN_MESH', label, name, 'triangles', len(tris), dict(counts),
          'bounds', limits.round(3).tolist(), flush=True)
    return counts, limits


def preview_layout():
    """Check the visible linked copies without counting them as FBX parts."""
    scene = bpy.data.collections['Listening pool']
    for name,n,y in [(names[1],5,1745.), (names[2],4,1800.)]:
        master = bpy.data.objects[name]
        linked = [o for o in scene.objects if o.data == master.data]
        assert master.hide_render and len(linked) == 4*n, (name,len(linked))
        for i in range(4):
            a = i*pi/2
            for j in range(n):
                x = 756.*(j-(n-1)/2)
                expected = (x*cos(a)-y*sin(a),-x*sin(a)-y*cos(a),0.)
                found = [o for o in linked if np.linalg.norm(np.array(o.location)-expected)<tolerance]
                assert len(found)==1, (name, expected)
                axis = found[0].matrix_world.col[0][:3]
                np.testing.assert_allclose(axis, (cos(a),-sin(a),0.), atol=1.e-5, rtol=0)
    print('JC_TARN_LAYOUT piers=20 screens=16')


def check():
    assert set(parts) == set(names), parts.keys()
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
    assert abs(bpy.context.scene.unit_settings.scale_length-.01) < 1.e-6
    refs = {name:inspect(bpy.data.objects[name], name, source.name) for name in names}
    preview_layout()
    for name in names:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.unit_settings.scale_length = .01
        bpy.ops.import_scene.fbx(filepath=str(mesh_dir / (name+'.fbx')), colors_type='LINEAR')
        meshes = [o for o in bpy.data.objects if o.type == 'MESH']
        assert len(meshes) == 1 and meshes[0].name == name, meshes
        counts, bounds = inspect(meshes[0], name, 'FBX')
        assert counts == refs[name][0], (name, counts, refs[name][0])
        np.testing.assert_allclose(bounds, refs[name][1], atol=tolerance, rtol=0)
    print('JC_TARN_VERIFIED prototypes=3 landing_points=31 steps_feet=4 pier_feet=1 triangles=%d' %
          sum(parts[name]['triangles'] for name in names))


if __name__ == '__main__':
    check()

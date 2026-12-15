"""Read-only Blender round trip for Shen Ting.

blender -b --factory-startup --python-exit-code 1 -P Tools/shenting_check.py -- \
    Art/JinCi_ShenTing.blend Saved/Willow/mesh/SK_ShenTingWillow.fbx Saved/Rig/bind.json

The FBX intentionally contains no animation. Reapply the original clips in
memory to test the bind transforms and vertex deformation after export.
"""
import json
import sys
from pathlib import Path

import bpy as b
import numpy as np


REFERENCE = Path(__file__).resolve().parents[1] / 'Art/JinCi_PilgrimRig.blend'
CLIPS = dict(Idle=180, Walk=42, Run=26, Jump=60, Dodge=22, Seal=25, Echo=30, Hurt=15, Drink=48)


def read(collection, attr, n, dtype=np.float32):
    values = np.empty(len(collection) * n, dtype=dtype)
    collection.foreach_get(attr, values)
    assert np.isfinite(values).all(), attr
    return values.reshape(-1, n)


def unique(kind):
    obj, = [o for o in b.context.scene.objects if o.type == kind]
    return obj


def rest(rig, bind):
    bones = rig.data.bones
    assert len(bones) == len(bind) == 21 and set(bones.keys()) == set(bind)
    np.testing.assert_allclose(rig.matrix_world, np.eye(4), atol=1e-5)
    for name, (parent, xyz) in bind.items():
        bone = bones[name]
        assert (bone.parent.name if bone.parent else None) == parent, name
        np.testing.assert_allclose(bone.head_local, np.array(xyz) * [1, -1, 1],
                                   atol=1e-4, err_msg=name)
    return np.array([bones[n].matrix_local for n in bind])


def diagnose(mesh, rig, bind, label):
    assert mesh.find_armature() == rig
    np.testing.assert_allclose(mesh.matrix_world, np.eye(4), atol=1e-5)
    data = mesh.data
    xyz = read(data.vertices, 'co', 3)
    names = list(bind)
    indices = [names.index(g.name) for g in mesh.vertex_groups]
    weights = np.zeros((len(xyz), len(names)), dtype=np.float32)
    for v in data.vertices:
        for g in v.groups:
            weights[v.index, indices[g.group]] = g.weight
    assert weights.min() >= 0 and weights.max() <= 1
    assert set(np.array(names)[weights.max(axis=0) > 0]) == set(names) - {'Root'}
    residue = abs(weights.sum(axis=1) - 1).max()
    assert residue < 1e-5, residue
    influences = np.count_nonzero(weights, axis=1)
    shared = np.count_nonzero(influences > 1)
    assert shared > 2000 and influences.max() <= 2
    masks = {n: weights[:, names.index(n)] > .99 for n in ('Head', 'FootL', 'FootR')}
    soles = [xyz[masks[n], 2].min() for n in ('FootL', 'FootR')]
    np.testing.assert_allclose([*soles, xyz[:, 2].min()], -90, atol=.001)
    crown = xyz[masks['Head'], 2].max()
    assert 82 < crown < 110 and crown == xyz[:, 2].max()

    mats = [m.name for m in data.materials]
    assert len(mats) == 4 and set(mats) == {'Silk', 'Bronze', 'Lacquer', 'Skin'}
    sizes = read(data.polygons, 'loop_total', 1, np.int32).ravel()
    slots = read(data.polygons, 'material_index', 1, np.int32).ravel()
    counts = np.bincount(slots, weights=sizes - 2).astype(int)
    assert len(counts) == 4 and counts.min() > 0 and counts.sum() == len(data.loop_triangles)
    attrs = data.color_attributes['Col']
    assert attrs.domain == 'CORNER' and data.uv_layers.active.name == 'Cloth'
    rgba = read(attrs.data, 'color', 4)
    uv = read(data.uv_layers.active.data, 'uv', 2)
    assert len(uv) == len(rgba) == len(data.loops)
    assert rgba.min() >= 0 and rgba.max() <= 1.00001 and np.ptp(rgba[:, :3], axis=0).min() > .1
    assert np.ptp(uv, axis=0).min() > .5
    # Triangulation duplicates corners and can reorder loops. Compare the
    # extrema at each vertex so both sides of an existing UV seam survive.
    vertex = read(data.loops, 'vertex_index', 1, np.int32).ravel()
    corners = np.hstack([rgba, uv])
    lo = np.full((len(xyz), 6), np.inf, dtype=np.float32)
    hi = -lo
    np.minimum.at(lo, vertex, corners)
    np.maximum.at(hi, vertex, corners)
    assert np.isfinite(lo).all()
    print('JC_ST_MESH', label, mesh.name, 'vertices', len(xyz), 'shared', shared,
          'triangles', counts.sum(), dict(zip(mats, counts.tolist())),
          'weight_error %.9f soles %.3f %.3f crown %.3f' % (residue, *soles, crown), flush=True)
    return xyz, weights, counts, lo, hi


def poses(rig, bind, mesh=None):
    scene = b.context.scene
    assert set(a.name for a in b.data.actions if a.name.startswith('A_ST_')) == {
        'A_ST_' + n for n in CLIPS}
    rig.animation_data_create()
    for name, duration in CLIPS.items():
        action = b.data.actions['A_ST_' + name]
        assert tuple(action.frame_range) == (1, duration + 1)
        rig.animation_data.action = action
        rig.animation_data.action_slot = action.slots[0]
        for i in range(9):
            frame = 1 + round(duration * i / 8)
            scene.frame_set(frame)
            matrices = np.array([rig.pose.bones[n].matrix for n in bind])
            points = None
            if mesh:
                posed = mesh.evaluated_get(b.context.evaluated_depsgraph_get())
                points = read(posed.data.vertices, 'co', 3)
                # World motion comes from UE, e.g. the jump clip tucks the legs in place.
                assert np.abs(points).max() < 130, (name, frame)
                assert 115 < np.ptp(points[:, 2]) < 211, (name, frame)
            yield (name, frame), matrices, points


def sculpts(mesh):
    if not mesh.data.shape_keys:
        return {}
    keys=mesh.data.shape_keys.key_blocks
    basis=read(keys[0].data,'co',3)
    targets={}
    for key in list(keys)[1:]:
        delta=read(key.data,'co',3)-basis
        moved=np.linalg.norm(delta,axis=1)>.002
        assert 500<moved.sum()<16000
        region=basis[moved]
        assert region[:,0].min()>4 and abs(region[:,1]).max()<6.2
        assert region[:,2].min()>67 and region[:,2].max()<72
        for side in (-1,1):
            half=delta[moved & (basis[:,1]*side>0)]
            assert len(half)>200 and half[:,2].min()<(-.65 if key.name=='Blink' else -.24)
        targets[key.name]=delta
        print("JC_ST_MORPH",key.name,int(moved.sum()),float(delta[:,2].min()))
    assert set(targets)=={'Blink','Resolve'}
    return targets


def iris_visibility(mesh, xyz, targets):
    """Cast frontal rays through each iris as both shape keys vary.

    Mingche, Yanqing, Zhaolin, Qingheng, Lingxiao, Huaijin, Langyu, Jiyue, Heng, Lan and Yun use the Lacquer slot for the iris, Skin for both lids and glints.
    Restrict the cast to the central eye so no fringe or ear is in view.
    """
    from mathutils.bvhtree import BVHTree

    data = mesh.data
    triangles = data.loop_triangles
    indices = read(triangles, 'vertices', 3, np.int32)
    slots = read(triangles, 'material_index', 1, np.int32).ravel()
    x, y, z = xyz.T
    local = (x > 5) & (np.abs(y) < 4.5) & (z > 66.8) & (z < 71.4)
    keep = local[indices].any(axis=1)
    vertices, remap = np.unique(indices[keep].ravel(), return_inverse=True)
    faces = remap.reshape(-1, 3).tolist()
    iris = slots[keep] == data.materials.find('Lacquer')
    for resolve in (.08, 1.):
        base = xyz[vertices] + resolve * targets['Resolve'][vertices]
        blink = targets['Blink'][vertices]
        counts = [[], []]
        for step in range(9):
            eye = BVHTree.FromPolygons((base + blink * (step / 8)).tolist(),
                                       faces, all_triangles=True)
            for side, row in zip((-1, 1), counts):
                visible = 0
                for i in range(35):
                    for j in range(53):
                        origin = (10.4, side * (2.534 + .025 * i), 67.8 + .025 * j)
                        _, _, hit, _ = eye.ray_cast(origin, (-1., 0., 0.), 5.)
                        assert hit is not None, (origin, step, resolve)
                        visible += int(iris[hit])
                row.append(visible)
        print('JC_ST_IRIS', resolve, counts, flush=True)
        for row in counts:
            assert row[0] > 600 and row[4] > 0 and row[-1] == 0, row
            # At full concentration the narrower aperture closes earlier.
            # A covered iris must stay covered for the rest of the blink.
            assert all(a > b or a == b == 0 for a, b in zip(row, row[1:])), row


def iris_angles(mesh, xyz, targets, glints=False):
    """Check for slivers visible under closed eyelids, including in profile.

    Trace outward from every moving iris triangle centroid. Hair shares
    the same material, but does not move with the Blink shape key.
    """
    from math import sin, cos, radians
    from mathutils.bvhtree import BVHTree

    data = mesh.data
    tri = read(data.loop_triangles, 'vertices', 3, np.int32)
    slots = read(data.loop_triangles, 'material_index', 1, np.int32).ravel()
    x, y, z = xyz.T
    local = (x > 3.9) & (abs(y) < 5.6) & (z > 66.4) & (z < 71.4)
    moving = np.linalg.norm(targets['Blink'], axis=1) > .002
    iris = tri[(slots == data.materials.find('Lacquer')) & moving[tri].all(axis=1)]
    assert len(iris) == 2 * 2 * 48 * 22 and local[iris].all()
    surface = (slots == data.materials.find('Skin')) & local[tri].any(axis=1)
    if glints:
        # The three catchlights of each eye retreat along X as whole objects.
        # Exclude their surfaces from the lid occluders, including the unseen
        # half of each ellipsoid, before testing for any visible centre.
        dx, dy, dz = targets['Blink'].T
        retreat = (dx < -.24) & (abs(dy) < 1.e-5) & (abs(dz) < 1.e-5)
        bright = surface & retreat[tri].all(axis=1)
        dots = tri[bright]
        assert len(dots) == 680, len(dots)
        surface &= ~bright
    cover = tri[surface]
    vertices, remap = np.unique(cover.ravel(), return_inverse=True)
    polygons = remap.reshape(-1, 3).tolist()
    angles = [(-50, 0), (-35, 0), (0, 0), (35, 0), (50, 0), (0, -22), (0, 22)]
    if glints:
        angles.extend((yaw, pitch) for yaw in (-35, 35) for pitch in (-22, 22))
    for resolve in (0., .08, .5, 1.):
        for blink in (0., 1.):
            posed = xyz + targets['Blink'] * blink + targets['Resolve'] * resolve
            probes = np.concatenate([iris, dots]) if glints and blink else iris
            points = posed[probes].mean(axis=1).tolist()
            skin = BVHTree.FromPolygons(posed[vertices].tolist(), polygons, all_triangles=True)
            counts = []
            for yaw, pitch in angles:
                a, b = radians(yaw), radians(pitch)
                direction = (cos(a) * cos(b), sin(a) * cos(b), sin(b))
                counts.append(sum(skin.ray_cast(p, direction, 5.)[2] is None for p in points))
            print('JC_ST_ANGLES', resolve, blink, counts, flush=True)
            if blink:
                assert max(counts) == 0, counts
            else:
                assert min(counts) > len(iris) / 2, counts


def fringe_clearance(mesh, xyz, targets):
    """Check the imported locks against the active eyelids, lashes and brows."""
    from mathutils.bvhtree import BVHTree
    data = mesh.data
    tri = read(data.loop_triangles, 'vertices', 3, np.int32)
    slots = read(data.loop_triangles, 'material_index', 1, np.int32).ravel()
    moving = np.maximum.reduce([np.linalg.norm(d, axis=1) for d in targets.values()]) > .00001
    patch = moving[tri].any(axis=1)
    x, y, z = xyz.T
    nearby = (x > 2.) & (abs(y) < 9.) & (z > 62.) & (z < 79.)
    # Iris and hair share a material slot. Only the iris moves during a blink.
    fringe = (slots == data.materials.find('Lacquer')) & ~patch & nearby[tri].any(axis=1)
    assert fringe.sum() > 800 and patch.sum() > 2000
    ix, remap = np.unique(tri[fringe], return_inverse=True)
    hair = BVHTree.FromPolygons(xyz[ix].tolist(), remap.reshape(-1, 3).tolist(), all_triangles=True)
    ix, remap = np.unique(tri[patch], return_inverse=True)
    polygons = remap.reshape(-1, 3).tolist()
    closest = float('inf')
    for blink in (0., .5, 1.):
        for resolve in (0., .08, .5, 1.):
            pts = xyz[ix] + blink * targets['Blink'][ix] + resolve * targets['Resolve'][ix]
            face = BVHTree.FromPolygons(pts.tolist(), polygons, all_triangles=True)
            hits = hair.overlap(face)
            assert not hits, (blink, resolve, len(hits))
            # Report sampled vertex clearance separately from surface crossings.
            gap = min(hair.find_nearest(v)[3] for v in pts[moving[ix]].tolist())
            closest = min(closest, gap)
    print('JC_ST_FRINGE poses=12 overlaps=0 vertex_gap_cm=%.5f' % closest, flush=True)


def collar_clearance(mesh, xyz, samples):
    """Find the two isolated 46 x 14 panels, then test the throat against
    the exposed fold. The underside turns into the coat at the back."""
    from mathutils.bvhtree import BVHTree
    tri = read(mesh.data.loop_triangles, 'vertices', 3, np.int32)
    slots = read(mesh.data.loop_triangles, 'material_index', 1, np.int32).ravel()
    x, y, z = xyz.T
    collar = (x > -7.) & (x < 12.) & (abs(y) < 9.) & (z > 43.) & (z < 58.)
    silk = tri[(slots == mesh.data.materials.find('Silk')) & collar[tri].all(axis=1)]
    skin = tri[(slots == mesh.data.materials.find('Skin')) &
               ((z > 46.) & (z < 62.) & (x > -9.) & (abs(y) < 10.))[tri].all(axis=1)]
    assert len(skin) > 2000
    # The seam does not share vertices with the body of the garment.
    edges = {}
    for a, b, c in silk.tolist():
        edges.setdefault(a, set()).update((b,c))
        edges.setdefault(b, set()).update((a,c))
        edges.setdefault(c, set()).update((a,b))
    panels = []
    while edges:
        component, todo = set(), {next(iter(edges))}
        while todo:
            a = todo.pop()
            component.add(a)
            todo.update(edges.pop(a) - component)
        if len(component) == 46 * 14:
            rows = np.array(sorted(component)).reshape(46, 14)
            assert np.all(np.diff(rows.ravel()) == 1)
            assert xyz[rows[0, 2], 0] < -4.
            # Columns 0 and 1 curl underneath, folded into the base garment.
            exposed = np.zeros(len(xyz), bool)
            exposed[rows[:, 2:]] = True
            strip = silk[exposed[silk].all(axis=1)]
            assert len(strip) == 45 * 11 * 2
            panels.append(strip)
    assert len(panels) == 2

    def group(faces):
        ids, remap = np.unique(faces.ravel(), return_inverse=True)
        indices = remap.reshape(-1, 3).tolist()
        return lambda pos: BVHTree.FromPolygons(pos[ids].tolist(), indices, all_triangles=True)

    throat = group(skin)
    pieces = [group(f) for f in panels]
    count = 0
    for key, points in samples.items():
        target = throat(points)
        for side, strip in enumerate(pieces):
            contacts = target.overlap(strip(points))
            assert not contacts, (key, side, len(contacts))
            count += 1
    assert count == 162
    print('JC_ST_COLLAR', count, 'overlaps=0', flush=True)

def sleeve_clearance(mesh, weights, bind, samples):
    """Check the weighted upper sleeves against head, neck and ponytail."""
    from mathutils.bvhtree import BVHTree

    tri = read(mesh.data.loop_triangles, 'vertices', 3, np.int32)

    def region(*names):
        influence = weights[:, [list(bind).index(n) for n in names]].sum(axis=1)
        faces = tri[(influence > .01)[tri].all(axis=1)]
        assert len(faces) > 3000
        vertices, remap = np.unique(faces.ravel(), return_inverse=True)
        return vertices, remap.reshape(-1, 3).tolist()

    def surface(points, group):
        vertices, polygons = group
        return BVHTree.FromPolygons(points[vertices].tolist(), polygons, all_triangles=True)

    head = region('Head', 'Neck')
    sleeves = {side: region(side) for side in ('ArmL', 'ArmR')}
    count = 0
    for key, points in samples.items():
        target = surface(points, head)
        for side, group in sleeves.items():
            contacts = target.overlap(surface(points, group))
            assert not contacts, (key, side, len(contacts))
            count += 1
    assert count == 162
    print('JC_ST_SLEEVES', count, 'overlaps=0', flush=True)


def temple_coverage(mesh, xyz, label):
    """Check the part above each ear where the foundation meets the locks.

    The blink, brow and head movement do not affect this neutral-pose test.
    Sample only the temple band. The scalp can show at the front part.
    """
    from math import cos, sin, radians
    from mathutils.bvhtree import BVHTree

    data = mesh.data
    tri = read(data.loop_triangles, 'vertices', 3, np.int32)
    slot = read(data.loop_triangles, 'material_index', 1, np.int32).ravel()
    hair = data.materials.find('Lacquer')
    mask = (xyz[tri, 2] > 68.).all(axis=1)
    surface = BVHTree.FromPolygons(xyz.tolist(), tri[mask].tolist(), all_triangles=True)
    materials = slot[mask]
    misses = []
    for side in (-1, 1):
        for degree in range(75, 90):
            angle = radians(degree) * side
            x, y = cos(angle), sin(angle)
            for height_mm in range(740, 770):
                point = (18. * x, 18. * y, .1 * height_mm)
                hit = surface.ray_cast(point, (-x, -y, 0.), 17.)[2]
                if hit is None or materials[hit] != hair:
                    misses.append((side, degree, height_mm))
    print('JC_ST_TEMPLES', label, 'rays=900 uncovered=%d' % len(misses), flush=True)
    assert not misses, (label, misses[:5])

def check(source, fbx, manifest):
    bind = json.loads(manifest.read_text())
    b.ops.wm.open_mainfile(filepath=str(REFERENCE), load_ui=False, use_scripts=False)
    original = unique('ARMATURE')
    rest_pose = rest(original, bind)
    moves = {key: bones for key, bones, _ in poses(original, bind)}
    assert len(moves) == 81
    b.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
    scene = b.context.scene
    assert abs(scene.unit_settings.scale_length - .01) < 1e-6
    assert scene.render.fps / scene.render.fps_base == 60
    rig, mesh = unique('ARMATURE'), unique('MESH')
    np.testing.assert_allclose(rest(rig, bind), rest_pose, atol=1e-5)
    assert not rig.data.bones['Waist'].use_connect
    expected = diagnose(mesh, rig, bind, 'SOURCE')
    if 'Mingche' in fbx.name or 'Yanqing' in fbx.name:
        temple_coverage(mesh, expected[0], 'SOURCE')
    faces=sculpts(mesh)
    if any(model in fbx.name for model in ('Heron', 'Jade', 'Yun', 'Lan', 'Heng', 'Jiyue', 'Langyu', 'Huaijin', 'Lingxiao', 'Qingheng', 'Zhaolin', 'Yanqing', 'Mingche')):
        assert faces
    samples = {}
    for key, bones, points in poses(rig, bind, mesh):
        np.testing.assert_allclose(bones, moves[key], atol=1e-4, err_msg=str(key))
        samples[key] = points
    highlight_check=any(model in fbx.name for model in ('Mingche','Yanqing','Zhaolin','Qingheng','Lingxiao','Huaijin','Langyu','Jiyue','Heng'))
    detailed_eyes=highlight_check or 'Lan' in fbx.name
    if detailed_eyes:
        sleeve_clearance(mesh, expected[1], bind, samples)
    if 'Mingche' in fbx.name or 'Yanqing' in fbx.name or 'Zhaolin' in fbx.name or 'Qingheng' in fbx.name or 'Lingxiao' in fbx.name or 'Huaijin' in fbx.name:
        collar_clearance(mesh, expected[0], samples)
    for clip in CLIPS:
        frames = [v for (name, _), v in samples.items() if name == clip]
        motion = max(np.abs(x - frames[0]).max() for x in frames)
        assert motion > .2, clip
        print('JC_ST_CLIP %s z_cm=[%.3f,%.3f] motion=%.3f' % (
            clip, min(x[:, 2].min() for x in frames), max(x[:, 2].max() for x in frames), motion))

    b.ops.wm.read_factory_settings(use_empty=True)
    b.context.scene.unit_settings.scale_length = .01
    b.ops.import_scene.fbx(filepath=str(fbx), colors_type='LINEAR')
    rig, mesh = unique('ARMATURE'), unique('MESH')
    assert not b.data.actions
    np.testing.assert_allclose(rest(rig, bind), rest_pose, atol=1e-4)
    actual = diagnose(mesh, rig, bind, 'FBX')
    if 'Mingche' in fbx.name or 'Yanqing' in fbx.name:
        temple_coverage(mesh, actual[0], 'FBX')
    reopened=sculpts(mesh)
    assert faces.keys()==reopened.keys()
    if detailed_eyes or 'Yun' in fbx.name:
        iris_visibility(mesh, actual[0], reopened)
    if detailed_eyes:
        iris_angles(mesh, actual[0], reopened, glints=highlight_check)
    if any(model in fbx.name for model in ('Mingche','Yanqing','Zhaolin','Qingheng','Lingxiao', 'Huaijin', 'Langyu', 'Jiyue')):
        fringe_clearance(mesh, actual[0], reopened)
    for name,coords in faces.items():
        np.testing.assert_allclose(coords,reopened[name],atol=.0001)
    for old, new in zip(expected, actual):
        np.testing.assert_allclose(old, new, atol=1e-5)
    # FBX stores joint transforms, not Blender bone lengths. The importer
    # extends Root to its sole child and infers a connected Waist, suppressing
    # the original translation channel. Restore only this Blender editing flag
    # in memory before posing and verify that no bind transform changed.
    if rig.data.bones['Waist'].use_connect:
        b.context.view_layer.objects.active = rig
        b.ops.object.mode_set(mode='EDIT')
        rig.data.edit_bones['Waist'].use_connect = False
        b.ops.object.mode_set(mode='OBJECT')
        np.testing.assert_allclose(rest(rig, bind), rest_pose, atol=1e-4)
        print('JC_ST_FBX restored Blender Waist translation channel in memory')
    with b.data.libraries.load(str(REFERENCE), link=False) as (src, dest):
        dest.actions = [n for n in src.actions if n.startswith('A_ST_')]
    peak = 0.
    for key, bones, points in poses(rig, bind, mesh):
        np.testing.assert_allclose(bones, moves[key], atol=.001, err_msg=str(key))
        delta = np.linalg.norm(points - samples.pop(key), axis=1).max()
        assert delta < .002, (key, delta)
        peak = max(peak, delta)
    assert not samples
    print('JC_ST_VERIFIED bones=21 clips=9 poses=81 max_vertex_delta_cm=%.7f' % peak)


if __name__ == '__main__':
    check(*(Path(p).resolve(strict=True) for p in sys.argv[sys.argv.index('--') + 1:]))

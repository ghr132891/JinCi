"""Read-only Zhaolin neck and jaw audit, in Blender centimetres.

blender -b --factory-startup --python-exit-code 1 -P Tools/zhaolin_neck.py -- \
    Saved/Zhaolin/mesh/ShenTing.blend Saved/Zhaolin/mesh/SK_ShenTingZhaolin.fbx

Check the connected skin surface from collar to crown. Restrict shape
measurements to the band around the jaw, excluding both caps. Compare
evaluated positions and shading normals at nine poses of each clip.
"""
import sys
from pathlib import Path

import bpy as b
import numpy as np
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from shenting_check import CLIPS, REFERENCE, poses, read, unique


def dot(a, b):
    return np.einsum('ij,ij->i', a, b)


def normalized(v):
    length = np.linalg.norm(v, axis=1)
    assert np.isfinite(length).all() and length.min() > 1e-7
    return v / length[:, None]


def angles(a, b):
    return np.degrees(np.arccos(np.clip(dot(a, b), -1., 1.)))


def shell(data, xyz):
    # Start on the lower collar rim and flood only through actual edges.
    # A second intersecting skull cannot satisfy the crown test.
    t = read(data.loop_triangles, 'vertices', 3, np.int32)
    slot = read(data.loop_triangles, 'material_index', 1, np.int32).ravel()
    skin = slot == data.materials.find('Skin')
    adj = {}
    for i, j, k in t[skin].tolist():
        adj.setdefault(i, set()).update((j, k))
        adj.setdefault(j, set()).update((k, i))
        adj.setdefault(k, set()).update((i, j))
    border = [i for i in adj if abs(xyz[i, 2] - 49.) < 1e-4 and
              abs(xyz[i, 0]) < 11 and abs(xyz[i, 1]) < 11]
    assert border, 'Missing collar'
    reached = {border[0]}
    todo = list(reached)
    while todo:
        unseen = adj[todo.pop()] - reached
        todo.extend(unseen)
        reached.update(unseen)
    ids = np.array(sorted(reached))
    z = xyz[ids, 2]
    assert len(ids) % 164 == 0 and len(ids) > 164 * 100
    assert (abs(z - 49.) < 1e-4).sum() == 164 and z.max() > 81.
    selected = np.zeros(len(xyz), dtype=bool)
    selected[ids] = True
    mask = selected[t].any(axis=1)
    assert selected[t[mask]].all() and skin[mask].all()
    faces = t[mask]
    # A closed, consistently wound surface has each directed edge once
    # and its opposite once, including cap diagonals after triangulation.
    edges = np.vstack((faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]))
    u, v = edges.astype(np.int64).T
    keys = np.sort(u * len(xyz) + v)
    assert (np.diff(keys) > 0).all(), 'Duplicate oriented edge'
    assert np.array_equal(keys, np.sort(v * len(xyz) + u)), 'Open edge'
    assert len(ids) - len(edges) // 2 + len(faces) == 2
    a, c, e = xyz[faces].transpose(1, 0, 2)
    assert dot(a, np.cross(c, e)).sum() > 0., 'Inside-out shell'
    return ids, faces


def chin_profile(label, points):
    # The shell is built in ascending ring order, even where the chin
    # turns forward and falls slightly below the throat. Keep that order.
    line = points[(abs(points[:, 1]) < .0001) & (points[:, 0] > 0.)]
    assert len(line) == len(points) // 164
    x, _, z = line.T
    shelf = np.flatnonzero((x > 5.) & (x < 8.2) & (z > 57.) & (z < 59.))
    assert len(shelf) > 3 and (np.diff(x[shelf]) > 0.).all()
    pitch = np.unwrap(np.arctan2(np.diff(z), np.diff(x)))
    turns = np.abs(np.degrees(np.diff(pitch)))
    chin = (x[1:-1] >= 5.) & (z[1:-1] >= 57.) & (z[1:-1] <= 61.75)
    drop = np.maximum.accumulate(z[shelf]) - z[shelf]
    print('JC_NECK_CHIN', label, 'drop_mm=%.3f max_turn_deg=%.3f' %
          (drop.max() * 10., turns[chin].max()), flush=True)


def audit(label):
    rig, obj = unique('ARMATURE'), unique('MESH')
    data = obj.data
    xyz = read(data.vertices, 'co', 3).astype(float)
    shell_ids, surface = shell(data, xyz)
    chin_profile(label, xyz[shell_ids])
    # Select by bind height, so motion never changes the sampled region.
    height = xyz[surface, 2].mean(axis=1)
    band = surface[(height >= 56.) & (height <= 63.)]
    ids, inverse = np.unique(band, return_inverse=True)
    tri = inverse.reshape(-1, 3)
    base = xyz[ids]
    print('JC_NECK_SHELL', label, 'rows', len(shell_ids) // 164,
          'vertices', len(shell_ids), 'triangles', len(surface),
          'band', len(tri), flush=True)

    # Store a pair of incident faces per shared edge and reject folded
    # pairs even when vertex smoothing would conceal the reversal.
    edges = np.vstack((tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]))
    edges.sort(axis=1)
    keys = edges[:, 0] * len(ids) + edges[:, 1]
    order = np.argsort(keys)
    pair = np.flatnonzero(np.diff(keys[order]) == 0)
    left = order[pair] % len(tri)
    right = order[pair+1] % len(tri)
    u, v = edges[order[pair]].T
    x, y, z = (.5 * (base[u] + base[v])).T
    # Keep chin curvature independent of the transition under each ear.
    side = (x > -3.5) & (x < 3.5) & (z >= 59.) & (abs(y) >= 3.)
    zones = {'ear_neg': side & (y < 0), 'ear_pos': side & (y > 0),
             'rear': x <= -3.5, 'lateral': abs(x) < 3.5, 'front': x >= 3.5,
             'chin': (x >= 5.) & (abs(y) < 1.5) & (z <= 61.75)}
    assert all(zone.any() for zone in zones.values())
    vertex = read(data.loops, 'vertex_index', 1, np.int32).ravel()
    pick = np.flatnonzero(np.isin(vertex, ids))
    local = np.searchsorted(ids, vertex[pick])
    polygons = tri.tolist()
    peaks = {}

    # Carry the bind face normal with the three bone transforms. This
    # reference rotates with the jaw, so nodding cannot by itself flag
    # an inversion. The triangle itself comes from the evaluated mesh.
    bones = ('Spine', 'Neck', 'Head')
    inverse_bind = np.linalg.inv(np.array([rig.data.bones[n].matrix_local for n in bones]))
    weights = np.zeros((len(ids), len(bones)))
    for row, index in enumerate(ids):
        for group in data.vertices[int(index)].groups:
            name = obj.vertex_groups[group.group].name
            weights[row, bones.index(name)] = group.weight
    np.testing.assert_allclose(weights.sum(1), 1., atol=1e-5)
    face_weights = weights[tri].mean(axis=1)
    a0, b0, c0 = base[tri].transpose(1, 0, 2)
    rest = normalized(np.cross(b0-a0, c0-a0))

    def keep(metric, values, key):
        at = int(values.argmax())
        value = float(values[at])
        if metric not in peaks or value > peaks[metric][0]:
            peaks[metric] = value, key

    def sample(key, points, evaluated, pose=None):
        assert len(evaluated.loops) == len(vertex)
        # Read true split normals, including FBX custom loop normals.
        loop_n = normalized(read(evaluated.corner_normals, 'vector', 3)[pick].astype(float))
        normal = np.empty_like(base)
        normal[local] = loop_n
        keep('split', angles(loop_n, normal[local]), key)
        jump = angles(normal[u], normal[v])
        for zone, mask in zones.items():
            keep(zone, jump[mask], key)
        a, c, e = points[tri].transpose(1, 0, 2)
        face_n = normalized(np.cross(c-a, e-a))
        if pose is not None:
            matrices = np.linalg.inv((pose @ inverse_bind)[:, :3, :3])
            reference = sum(w[:, None] * (rest @ m)
                            for w, m in zip(face_weights.T, matrices))
            keep('turn', angles(face_n, normalized(reference)), key)
        keep('dihedral', angles(face_n[left], face_n[right]), key)
        keep('shading', angles(face_n, normalized(normal[tri].sum(axis=1))), key)
        # Reject genuine self-intersections away from shared vertices.
        tree = BVHTree.FromPolygons(points.tolist(), polygons, all_triangles=True)
        for i, j in tree.overlap(tree):
            assert not set(polygons[i]).isdisjoint(polygons[j]), (label, key, i, j)

    sample('bind', base, data)
    print('JC_NECK_BIND', label, {k: round(v[0], 3) for k, v in peaks.items()}, flush=True)
    count = 0
    for (clip, frame), pose, xyz_pose in poses(rig, bones, obj):
        evaluated = obj.evaluated_get(b.context.evaluated_depsgraph_get()).data
        sample(clip + '-' + str(frame), xyz_pose[ids].astype(float), evaluated, pose)
        count += 1
    assert count == 9 * len(CLIPS) == 81
    print('JC_NECK_PEAK', label, 'poses', count,
          ' '.join('%s=%.3f@%s' % (k, *v) for k, v in peaks.items()), flush=True)
    # Neighbouring faces and shading must stay in the same hemisphere.
    # A sharp normal split in the transition is never intentional.
    assert max(peaks[k][0] for k in ('dihedral', 'shading', 'turn')) < 90., peaks
    assert peaks['split'][0] < 1., peaks
    assert max(peaks[q][0] for q in zones) < 35., peaks
    return xyz[shell_ids]


def check(source, fbx):
    b.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
    expected = audit('SOURCE')
    b.ops.wm.read_factory_settings(use_empty=True)
    b.context.scene.unit_settings.scale_length = .01
    b.ops.import_scene.fbx(filepath=str(fbx), colors_type='LINEAR')
    rig = unique('ARMATURE')
    # The FBX importer may infer a connected Waist, losing its translation.
    if rig.data.bones['Waist'].use_connect:
        b.context.view_layer.objects.active = rig
        b.ops.object.mode_set(mode='EDIT')
        rig.data.edit_bones['Waist'].use_connect = False
        b.ops.object.mode_set(mode='OBJECT')
    with b.data.libraries.load(str(REFERENCE), link=False) as (src, dst):
        dst.actions = [name for name in src.actions if name.startswith('A_ST_')]
    actual = audit('FBX')
    np.testing.assert_allclose(expected, actual, atol=.0001)
    print('JC_NECK_OK clips=9 poses=81 source=1 fbx=1')


if __name__ == '__main__':
    check(*(Path(p).resolve(strict=True) for p in sys.argv[sys.argv.index('--') + 1:]))

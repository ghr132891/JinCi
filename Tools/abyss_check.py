"""Read-only source/FBX comparison. Run after newt_detail.py -- --abyss.

blender -b --factory-startup --python-exit-code 1 -P Tools/abyss_check.py
Append -- --futan, -- --chenyuan or -- --deep to compare the new seal with the 1.21 master as well.
"""
import json
from math import radians, sin, cos
from pathlib import Path
import sys

import bpy as b
from mathutils import Euler, Vector
import numpy as np

root = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(root / 'Tools'))
from shenting_check import read, unique

edition = 'Futan' if '--futan' in sys.argv else 'Chenyuan' if '--chenyuan' in sys.argv else 'Deep' if '--deep' in sys.argv else 'Abyss'
out = root / 'Saved' / edition
info = json.loads((out / 'rig.json').read_text())
bind = info['bones']
limbs = ('FrontL', 'FrontR', 'RearL', 'RearR')


def pose(mesh, rig, phase, closing=None):
    """Stress the bind in memory. The FBX contains no baked clips."""
    # Convert the anatomical axes used by MireVisual into Blender's
    # mirrored Y space and conjugate by the actual imported bind rotation.
    def rotate(name, pitch=0, yaw=0, roll=0):
        joint = rig.pose.bones[name]
        axis = joint.bone.matrix_local.to_quaternion()
        turn = Euler(tuple(map(radians, (roll, -pitch, -yaw)))).to_quaternion()
        joint.rotation_quaternion = axis.inverted() @ turn @ axis

    swimming = phase != 0
    rig.pose.bones['Chest'].location = rig.data.bones['Chest'].matrix_local.to_3x3().inverted() @ Vector((0, 0, 2.78))
    rotate('Jaw', -5)
    rotate('Head', 4.67, -1.8*phase)
    for i, side in enumerate(('L', 'R')):
        rotate('Feel'+side, -5.9, (1-2*i)*2.95*phase)
    if closing is not None:
        # Grounded return through MireVisual's lift curve. Stress the low
        # feeler limit with no upward offset from inhaling or swimming.
        jaw = 5. - 4.76*closing
        t = max(0., (jaw-1.35)/3.65)
        lift = t*t*(3.-2.*t)
        rotate('Jaw', -jaw)
        rotate('Head', 4.05*lift)
        for side in ('L','R'):
            rotate('Feel'+side, -1.7-4.2*lift)
    for name, gain in zip(('TailA', 'TailB', 'TailC'), (1, 1.38, 1.57)):
        rotate(name, 1.32*phase, 8.9*gain*phase)
    for i, limb in enumerate(limbs):
        side = 1 if i % 2 else -1
        reach = (1 if i < 2 else -1)*phase
        rotate(limb, 0, -17*reach, -7.25*side*swimming)
        rotate(limb+'B', 0, -4*reach, side*swimming)
        rotate(limb+'C', 7*swimming, -7*reach)
        rotate(limb+'D', 3*swimming, -7*reach)
    b.context.view_layer.update()
    posed = mesh.evaluated_get(b.context.evaluated_depsgraph_get())
    return read(posed.data.vertices, 'co', 3)


def seal(data, reference=None, *, cameras=False):
    """Use common seal triangles for overhead and oblique visibility tests."""
    from mathutils.bvhtree import BVHTree
    xyz = read(data.vertices, 'co', 3)
    tri = read(data.loop_triangles, 'vertices', 3, np.int32)
    ink = read(data.loop_triangles, 'material_index', 1, np.int32).ravel() == data.materials.keys().index('Radiance')
    marks = xyz[np.unique(tri[ink])]
    if edition in ('Chenyuan','Futan') and cameras:
        # The casting and all high occluders follow the root throughout a stroke.
        assert len(marks) == 275
    # Keep the original tube diagonals for the ray targets. FBX splits
    # some quads the other way, moving a silhouette ray even with identical
    # vertex positions. Only the surrounding occluders should change here.
    target = xyz[tri[ink]] if reference is None else reference
    samples = target.mean(axis=1)[:,:2]
    high = (~ink) & (xyz[tri,2].max(axis=1) > marks[:,2].min()-1.)
    obstacles = xyz[tri[high]]
    tris = np.concatenate((target, obstacles))
    tree = BVHTree.FromPolygons(tris.reshape(-1,3).tolist(),
                               np.arange(tris.size//3).reshape(-1,3).tolist(), all_triangles=True)
    hits = [tree.ray_cast((float(x),float(y),235.), (0.,0.,-1.))[2] for x,y in samples]
    visible = np.array([i is not None and i < len(target) for i in hits])
    assert visible.any()
    if cameras:
        # Court.cpp, views 2 and 3. At t=0 there is no windup and the
        # creature faces -35 degrees. Undo the yaw and Blender Y mirror.
        # Compare only occlusion by the creature, excluding the water shader.
        a = radians(35.)
        views = []
        for x, y, z, depth in ((507,332,632,240), (352,318,543,110)):
            lift = depth - 58 + 8 + 7*sin(5.) - (38 if depth == 240 else 0)
            eye = Vector((cos(a)*x-sin(a)*y, -sin(a)*x-cos(a)*y, z-lift))
            hits = [tree.ray_cast(eye, (Vector(p)-eye).normalized())[2]
                    for p in target.mean(axis=1)]
            views.append(np.array([i is not None and i < len(target) for i in hits]))
        return np.array(views)
    return marks, target, visible


def silhouette(data):
    """Compare cm in bind space, without relying on vertex order or mesh density."""
    from mathutils.bvhtree import BVHTree
    xyz = read(data.vertices, 'co', 3)
    tri = read(data.loop_triangles, 'vertices', 3, np.int32)
    slots = read(data.loop_triangles, 'material_index', 1, np.int32).ravel()
    skin = tri[slots == data.materials.keys().index('Lacquer')]
    # These stations lie ahead of the casting. Sample from both sides
    # for muzzle span and from above for the nape and the crown.
    region = skin[xyz[skin,0].max(axis=1) > 90.]
    tree = BVHTree.FromPolygons(xyz.tolist(), region.tolist(), all_triangles=True)
    def hit(start, direction, axis):
        p = tree.ray_cast(start, direction)[0]
        assert p is not None, (start, direction)
        return p[axis]
    def top(x):
        return np.median([hit((x,y,205.),(0,0,-1),2) for y in range(-12,13)])
    spans = [hit((204.,160.,z),(0,-1,0),1)-hit((204.,-160.,z),(0,1,0),1)
             for z in range(28,46)]
    return np.array([top(103.),top(164.),np.median(spans),xyz[:,2].max()])


def grounded_pads(label, data, xyz, call, reach, pull, weights, index):
    """Count separate contact patches on each real foot, not proxy points.

    Restrict adjacency to edges on the floor. A toe that just touches at a
    single vertex, a lifted pad or a web lying flat between toes must fail.
    """
    edges = read(data.edges, 'vertices', 2, np.int32)
    contact = np.abs(xyz[:,2]) < .001
    edges = edges[contact[edges].all(axis=1)]
    counts = []
    for name in limbs:
        foot = np.any(weights[:,[index[name+k] for k in ('B','C','D')]] > 0., axis=1)
        floor = foot & contact & (np.abs(xyz[:,1]) > 98.)
        np.testing.assert_allclose(call[floor], xyz[floor], rtol=0., atol=.001)
        adjacency = {v:set() for v in np.flatnonzero(floor)}
        for a,b in edges[floor[edges].all(axis=1)]:
            adjacency[a].add(b)
            adjacency[b].add(a)
        toes = []
        palms = []
        while adjacency:
            pending = {next(iter(adjacency))}
            ids = set()
            while pending:
                vid = pending.pop()
                ids.add(vid)
                pending.update(adjacency.pop(vid) - ids)
            group = list(ids)
            distal = weights[group,index[name+'D']].max() > .5
            (toes if distal else palms).append(len(group))
            assert np.linalg.norm(reach[group]-pull[group],axis=1).mean() > 5., name
        print('JC_FUTAN_PADS',label,name,'palm',palms,'toes',sorted(toes),flush=True)
        assert len(palms)==1 and len(toes)==(4 if name.startswith('Front') else 5)
        assert min(toes) >= 3
        counts.append(len(toes))
    assert sum(counts)==18


def inspect(label):
    mesh, rig = unique('MESH'), unique('ARMATURE')
    data = mesh.data
    if edition == 'Futan':
        current = silhouette(data)
        print('JC_FUTAN_FORM', label, 'nape head muzzle_width top_cm',
              'old', prior_form.round(3).tolist(), 'new', current.round(3).tolist(), flush=True)
        assert np.all(current[[0,1,3]] < prior_form[[0,1,3]]) and current[2] > prior_form[2]
    assert mesh.name == 'SK_'+edition and mesh.find_armature() == rig and not b.data.actions
    for ob in (mesh, rig):
        np.testing.assert_allclose(ob.matrix_world, np.eye(4), atol=1e-5)
    bones = rig.data.bones
    assert len(bones) == 25 and set(bones.keys()) == set(bind) == set(mesh.vertex_groups.keys())
    for name, (parent, point) in bind.items():
        bone = bones[name]
        assert (bone.parent.name if bone.parent else None) == parent, name
        np.testing.assert_allclose(bone.head_local, np.array(point)*[1,-1,1], atol=.0001)
    rest = np.array([bones[n].matrix_local for n in bind])
    xyz = read(data.vertices, 'co', 3)
    assert len(xyz) == info['vertices']
    index = {n:i for i,n in enumerate(bind)}
    order = [index[g.name] for g in mesh.vertex_groups]
    weights = np.zeros((len(xyz), len(bind)), dtype=np.float32)
    for v in data.vertices:
        for g in v.groups:
            weights[v.index, order[g.group]] = g.weight
    assert weights.min() >= 0 and weights.max(axis=0).min() > 0
    error = abs(weights.sum(axis=1)-1).max()
    links = np.count_nonzero(weights, axis=1)
    assert error < 1e-5 and links.max() == 2 and (links == 2).sum() == info['deform']
    assert data.materials.keys() == info['slots'] == ['Lacquer','Carving','Radiance']
    slots = read(data.loop_triangles, 'material_index', 1, np.int32).ravel()
    counts = np.bincount(slots)
    assert counts.min() > 0 and len(counts) == 3 and counts.sum() == info['triangles']
    fixed = read(data.loop_triangles, 'vertices', 3, np.int32)[slots != 0].ravel()
    assert (weights[fixed, index['Root']] == 1).all()
    corners = read(data.loops, 'vertex_index', 1, np.int32).ravel()
    dye = read(data.color_attributes['Col'].data, 'color', 4)
    uv = read(data.uv_layers['River'].data, 'uv', 2)
    assert np.ptp(dye[:,:3], axis=0).min() > .1 and np.ptp(uv, axis=0).min() > 1
    # Triangulation duplicates corners. Compare their per-vertex extremes.
    paint = np.hstack([dye,uv])
    lo = np.full((len(xyz), 6), np.inf, dtype=np.float32)
    hi = -lo
    np.minimum.at(lo, corners, paint)
    np.maximum.at(hi, corners, paint)
    assert np.isfinite(lo).all()
    call, reach, pull = (pose(mesh, rig, p) for p in (0, 1, -1))
    if edition == 'Futan':
        grounded_pads(label, data, xyz, call, reach, pull, weights, index)
    for limb in limbs:
        tip = weights[:, index[limb+'D']] > .99
        assert abs(call[tip,2].min()) < .001 and abs(xyz[tip,2].min()) < .001
        assert np.max(abs(reach[tip]-pull[tip])) > 10
    assert abs(call[:,2].min()) < .001 and abs(call[:,2].max()-xyz[fixed,2].max()) < .001
    jaw = call[weights[:, index['Jaw']] > .99,2].min()
    if edition in ('Futan', 'Chenyuan', 'Deep'):
        old, samples, seen = original
        marks, _, visible = seal(data, samples)
        np.testing.assert_allclose(marks, old, atol=.0001, rtol=0)
        if edition in ('Chenyuan','Futan'):
            assert (len(old), len(samples), seen.sum()) == (275, 526, 523)
            views = seal(data, samples, cameras=True)
            for name, previous, view in zip(('flood','hunt'), previous_views, views):
                print('JC_SEAL_VIEW', label, name, 'old', previous.sum(), 'new', view.sum(),
                      'retained', view[previous].sum(), 'rays', len(view), flush=True)
                assert previous.any() and view[previous].all(), name+' view lost a seal sample'
        assert visible[seen].all(), 'Previously exposed seal now occluded'
        feel = (weights[:,index['FeelL']] + weights[:,index['FeelR']]) > 0
        grounded = [xyz[feel,2].min(), call[feel,2].min()]
        closing = [pose(mesh, rig, 0, i/16.)[feel,2].min() for i in range(17)]
        assert min(*grounded, *closing) > 0, 'Barbel below floor'
        print('JC_DEEP_CLEAR', label, 'rest %.3f open %.3f closing_min %.3f cm steps=17' %
              (*grounded, min(closing)), 'seal_vertices', len(old), 'visible', seen.sum(),
              'retained', visible[seen].sum(), 'rays', len(samples), flush=True)
    # During Open() the body and feet are grounded and the tail only yaws.
    # Bound all moving vertices by their highest rest Z plus chest travel
    # and the pitch arc lengths, including the two-joint feeler chains.
    moving = weights[:,index['Root']] < 1
    cap = xyz[moving,2].max() + 2.78
    for name, angle in [('Head',4.67), ('Jaw',5), ('FeelL',5.9), ('FeelR',5.9)]:
        affected = weights[:,index[name]] > 0
        if name == 'Head':
            affected |= (weights[:,index['FeelL']] + weights[:,index['FeelR']]) > 0
        radius = np.linalg.norm(xyz[affected]-np.array(bones[name].head_local), axis=1).max()
        cap += radius*radians(angle)
    assert cap < xyz[fixed,2].max() == xyz[:,2].max()
    # Include the Tide tube radius and the scale of LightColumn.
    gap = 225 - 1.02*1.08 - xyz[:,2].max()
    assert jaw > 0 and gap > 0
    print('JC_ABYSS_MESH', label, 'vertices', len(xyz), 'shared', info['deform'],
          'triangles', counts.tolist(), 'weight_error %.9f jaw %.3f top %.3f gap %.3f cm' %
          (error, jaw, call[:,2].max(), gap), flush=True)
    return rest, xyz, weights, counts, lo, hi, call, reach, pull


if edition in ('Futan', 'Chenyuan', 'Deep'):
    b.ops.wm.open_mainfile(filepath=str(root/'Art/JinCi_Abyss.blend'), load_ui=False, use_scripts=False)
    original = seal(unique('MESH').data)
    if edition in ('Chenyuan','Futan'):
        prior = 'Chenyuan' if edition == 'Futan' else 'Deep'
        b.ops.wm.open_mainfile(filepath=str(root/'Art'/('JinCi_'+prior+'.blend')), load_ui=False, use_scripts=False)
        previous_views = seal(unique('MESH').data, original[1], cameras=True)
        if edition == 'Futan':
            prior_form = silhouette(unique('MESH').data)
source = root / 'Art' / ('JinCi_'+edition+'.blend')
if not source.is_file():
    source = out / 'draft.blend'
b.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
assert abs(b.context.scene.unit_settings.scale_length - .01) < 1e-6
expected = inspect(source.name)
b.ops.wm.read_factory_settings(use_empty=True)
b.context.scene.unit_settings.scale_length = .01
b.ops.import_scene.fbx(filepath=str(out/('SK_'+edition+'.fbx')), colors_type='LINEAR')
actual = inspect('FBX')
for old, new in zip(expected, actual):
    np.testing.assert_allclose(old, new, atol=.0001, rtol=0)
peak = max(np.linalg.norm(a-b, axis=1).max() for a,b in zip(expected[-3:], actual[-3:]))
print('JC_ABYSS_VERIFIED bones=25 slots=3 poses=3 max_vertex_delta_cm=%.7f' % peak)

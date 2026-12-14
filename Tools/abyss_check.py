"""Read-only source/FBX comparison. Run after newt_detail.py -- --abyss.

blender -b --factory-startup --python-exit-code 1 -P Tools/abyss_check.py
"""
import json
from math import radians
from pathlib import Path
import sys

import bpy as b
from mathutils import Euler, Vector
import numpy as np

root = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(root / 'Tools'))
from shenting_check import read, unique

out = root / 'Saved/Abyss'
info = json.loads((out / 'rig.json').read_text())
bind = info['bones']
limbs = ('FrontL', 'FrontR', 'RearL', 'RearR')


def pose(mesh, rig, phase):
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


def inspect(label):
    mesh, rig = unique('MESH'), unique('ARMATURE')
    data = mesh.data
    assert mesh.name == 'SK_Abyss' and mesh.find_armature() == rig and not b.data.actions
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
    for limb in limbs:
        tip = weights[:, index[limb+'D']] > .99
        assert abs(call[tip,2].min()) < .001 and abs(xyz[tip,2].min()) < .001
        assert np.max(abs(reach[tip]-pull[tip])) > 10
    assert abs(call[:,2].min()) < .001 and abs(call[:,2].max()-xyz[fixed,2].max()) < .001
    jaw = call[weights[:, index['Jaw']] > .99,2].min()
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


source = root / 'Art/JinCi_Abyss.blend'
if not source.is_file():
    source = out / 'draft.blend'
b.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
assert abs(b.context.scene.unit_settings.scale_length - .01) < 1e-6
expected = inspect(source.name)
b.ops.wm.read_factory_settings(use_empty=True)
b.context.scene.unit_settings.scale_length = .01
b.ops.import_scene.fbx(filepath=str(out/'SK_Abyss.fbx'), colors_type='LINEAR')
actual = inspect('FBX')
for old, new in zip(expected, actual):
    np.testing.assert_allclose(old, new, atol=.0001, rtol=0)
peak = max(np.linalg.norm(a-b, axis=1).max() for a,b in zip(expected[-3:], actual[-3:]))
print('JC_ABYSS_VERIFIED bones=25 slots=3 poses=3 max_vertex_delta_cm=%.7f' % peak)

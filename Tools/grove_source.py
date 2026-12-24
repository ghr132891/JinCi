"""Read the original grove and retain whole tree ranges in Blender space."""
from collections import defaultdict
import bpy
import numpy as np

tree = bpy.data.objects['SM_Cypress_Grove']
src = tree.data
assert tree.matrix_world.is_identity, tree.matrix_world
assert [m.name for m in src.materials] == ['Bark','Spray'], list(src.materials)


def read(seq, key, stride=1, dtype=np.int32):
    data = np.empty(len(seq) * stride, dtype=dtype)
    seq.foreach_get(key, data)
    return data.reshape((-1, stride)) if stride > 1 else data


# The source generator emits complete trunks and sprays consecutively.
# Keep the original local coordinates and the vertex/corner order within every tree.
points = read(src.vertices,'co',3,np.float32)
loops = read(src.loops,'vertex_index')
starts = np.append(read(src.polygons,'loop_start'),len(loops))
size = np.diff(starts)
materials = read(src.polygons,'material_index')
colors = read(src.color_attributes['Col'].data,'color',4,np.float32)
uv = read(src.uv_layers['Surface'].data,'uv',2,np.float32)
groups = defaultdict(list)
v = f = 0
while v < len(points):
    x, y, _ = points[v:v+9].mean(axis=0) * (1,-1,1)
    dense = abs(x) < 6000 and abs(y) < 6000
    nv, nf = (3531,1724) if dense else (1272,602)
    start, end = starts[f], starts[f+nf]
    ids = loops[start:end]
    assert ids.min() == v and ids.max() == v+nv-1
    if dense:
        key = 'Court_%d_%d' % (int(x>-1700)+int(x>1700), y>0)
    elif x >= 6000:
        key = 'Ridge_E%d' % (y>0)
    elif x < -6000:
        key = 'West_%d' % (y>0)
    else:
        key = 'Ridge_N' if y>=6000 else 'South'
    groups[key].append((slice(v,v+nv),slice(f,f+nf),slice(start,end)))
    v += nv
    f += nf
assert (v,f) == (len(points),len(materials))


def terrace_offset(base):
    # The east terrace needs room for the wind-flight lane. Blender Y is reversed.
    if np.linalg.norm(base-(3738.,-2177.,148.))<3.:
        return np.array((480.,-1540.,0.))
    return None

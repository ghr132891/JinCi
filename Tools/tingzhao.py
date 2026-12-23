"""Project the runtime west-bank bed onto Taiting's static shore elevation."""
import argparse
import hashlib
from pathlib import Path

import numpy as np
from PIL import Image

import qingbo_bank as q

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / 'Saved/Taiting/mesh/T_TaitingShore.png'
DEST = ROOT / 'Saved/Tingzhao/mesh/T_TingzhaoShore.png'
SOUTH_DEST = ROOT / 'Saved/Puzhao/mesh/T_PuzhaoShore.png'
SOUTH_SOURCE_SHA = '9b2b33da15bd56f598d059a0abea18ef0aafbb81b995b4c14207a8a64e8b2710'
SOURCE_SHA = '8504a6000d2d3c6a53d3a267cee3b1e4752bfb2c04d3bfa8ebabc273e3f3a2c3'


def triangles(data, south=False):
    if len(data) != (11700 if south else 11388)*3*6*4:
        raise ValueError('expected both layers of the selected bank')
    faces = np.frombuffer(data, dtype='<f4').reshape(-1, 3, 6)
    low, high = ([-3100, -2350, 96], [-2860, -1120, 280]) if south else (
        [-3070, 850, 50], [-2870, 3000, 280])
    if not np.isfinite(faces).all() or (faces < low+[0]*3).any() or (faces > high+[255]*3).any():
        raise ValueError('invalid west-bank positions or pigments')
    return faces


def project(faces, original, south=False):
    # West is strip 2. Its station decreases when Y increases. A double
    # resolution scratch strip resolves narrow curved blades at the lip.
    scale = 2
    w = q.W // scale
    h = q.ROWS // scale
    # Resolve one half at a time in the original scratch buffer.
    offset = w if south else 0
    scratch = q.Bank()
    points = np.empty_like(faces[:, :, :3], dtype=np.float64)
    points[:, :, 0] = ((.5-faces[:, :, 1]/6000.)*q.W-offset)*scale-.5
    points[:, :, 1] = (q.TOP-faces[:, :, 2])*q.ROWS*scale/q.SPAN-.5
    points[:, :, 2] = 3000.+faces[:, :, 0]
    pigment = np.rint((faces[:, :, 3:].mean(axis=1)/255.)**(1./2.2)*255.).astype('uint8')
    for tri, rgb in zip(points, pigment):
        scratch.tri(0, *tri, rgb.tobytes()+b'\xff')
    depth = np.frombuffer(scratch.depth, dtype=np.float32).reshape(-1, q.W)[:q.ROWS]
    rgba = np.frombuffer(scratch.rgb, dtype=np.uint8).reshape(-1, q.W, 4)[:q.ROWS]
    z = q.TOP-(np.arange(q.ROWS)+.5)*q.SPAN/(q.ROWS*scale)
    # Keep the old facing in front of embedded roots and submerged toes.
    visible = (rgba[:, :, 3] > 0) & ((z[:, None] > 150.) | (depth > 44.))
    result = original.copy()
    strip = result[2*q.ROWS:2*q.ROWS+h, offset:offset+w]
    # Average premultiplied samples, leaving untouched pixels bit-identical.
    hits = visible.reshape(h, scale, w, scale).sum(axis=(1, 3))
    rgb = (rgba[:, :, :3]*visible[:, :, None]).reshape(h, scale, w, scale, 3).sum(axis=(1, 3))
    mask = hits > 0
    prior = strip[mask].astype(float)
    covered = hits[mask]
    bg = (scale**2-covered)*prior[:, 3]/255.
    total = covered+bg
    strip[mask, :3] = np.rint((rgb[mask]+bg[:, None]*prior[:, :3])/total[:, None])
    strip[mask, 3] = np.rint(total*255./scale**2)
    return result


def bake(mesh, dest=None, south=False):
    if dest is None:
        dest = SOUTH_DEST if south else DEST
    with Image.open(DEST if south else ORIGINAL) as img:
        if img.mode != 'RGBA' or img.size != (q.W, 4*q.ROWS):
            raise ValueError('wrong shore dimensions')
        orig = np.asarray(img)
    # Compare decoded source pixels, independent of PNG compression.
    if hashlib.sha256(orig.tobytes()).hexdigest() != (SOUTH_SOURCE_SHA if south else SOURCE_SHA):
        raise ValueError('recheck source projection before baking')
    out = project(triangles(mesh.read_bytes(), south), orig, south)
    changed = (out != orig).any(axis=2)
    y, x = np.where(changed)
    if south:
        if not (len(x) > 300 and x.min() >= 1400 and x.max() < 1830 and
                y.min() >= 2*q.ROWS+25 and y.max() < 2*q.ROWS+68):
            raise ValueError('unexpected southern rush coverage')
    elif not (len(x) > 900 and x.min() >= 0 and x.max() < 740 and
            y.min() >= 2*q.ROWS+26 and y.max() < 2*q.ROWS+76):
        raise ValueError('unexpected coverage of west elevation')
    if dest.exists():
        raise FileExistsError(dest)
    dest.parent.mkdir(exist_ok=True, parents=True)
    bank = q.Bank()
    bank.rgb[:] = out.tobytes()
    q.write(bank, dest)
    with Image.open(dest) as decoded:
        if not np.array_equal(out, np.asarray(decoded)):
            raise ValueError('shore readback')
    print('changed', len(x), 'columns', x.min(), x.max(), 'rows', y.min(), y.max(),
          'png', hashlib.sha256(dest.read_bytes()).hexdigest())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mesh', type=Path)
    parser.add_argument('--south', action='store_true')
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    bake(args.mesh, args.out, args.south)

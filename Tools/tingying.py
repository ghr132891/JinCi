"""Build the two replacement pond meshes in Saved/Tingying/mesh.

Blender -b --factory-startup --python-exit-code 1 -P Tools/tingying.py
Run again with -- --publish to verify and copy that exact study into Art once.
"""
from pathlib import Path
import subprocess
import sys
import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
root = Path(__file__).resolve().parents[1]
out = root / 'Saved/Tingying/mesh'
study = out / 'study.blend'


def generate():
    from yuzhao import Stonework, geo
    import tingying_shore
    import tingying_lilies

    out.mkdir(exist_ok=True, parents=True)
    for name in ('Stone', 'Leaf', 'Wood'):
        mat = geo.slots['Silk'].copy()
        mat.name = name
        geo.slots[name] = mat

    class PondStonework(Stonework):
        def leaf(self, verts, faces, colors):
            # Export a continuous pigment field, including the narrow midribs.
            dye = dict(zip(verts, colors))
            def sample(x,y,z):
                return dye[(x,y,z)]
            geo.add(verts, faces, lambda _: sample, 'Leaf')

    g = PondStonework()
    for part, module in (('Bank', tingying_shore), ('Lilies', tingying_lilies)):
        geo.joint('Tingying'+part, (0,0,0))
        module.build(g)
    manifest, objects = geo.export_meshes('SM_', out, sharp_angle=.70)
    # The FBX pivot follows the water component in game. Only lift the study.
    objects['TingyingLilies'].location.z = 125
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            view = area.spaces.active
            view.overlay.show_floor = False
            view.shading.color_type = 'VERTEX'
            view.region_3d.view_distance = 7900
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(study), compress=True)
    print('TINGYING', sum(m['triangles'] for m in manifest.values()), study)


def publish():
    from tingying_check import check
    master = root / 'Art/JinCi_Tingying.blend'
    if master.exists() or master.is_symlink():
        raise FileExistsError(master)
    check(study)
    subprocess.run(['cp', '-pn', str(study), str(master)], check=True)
    if master.read_bytes() != study.read_bytes():
        raise RuntimeError('Published source differs from checked study')
    print('TINGYING_PUBLISHED', master)


if __name__ == '__main__':
    if '--' in sys.argv and '--publish' in sys.argv[sys.argv.index('--')+1:]:
        publish()
    else:
        generate()

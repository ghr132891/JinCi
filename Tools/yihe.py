"""Build the two replacement pond meshes in Saved/Yihe/mesh.

Blender -b --factory-startup --python-exit-code 1 -P Tools/yihe.py
Run again with -- --publish to verify and copy that exact study into Art once.
"""
from pathlib import Path
import shutil
import sys
import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
root = Path(__file__).resolve().parents[1]
out = root / 'Saved/Yihe/mesh'
study = out / 'study.blend'


def generate(edition='Yihe', directory=out, adapt=None, bank_only=False):
    from yuzhao import Stonework, geo
    import yihe_shore
    import yihe_lilies

    directory.mkdir(exist_ok=True, parents=True)
    for name in ('Stone', 'Leaf', 'Wood'):
        mat = geo.slots['Silk'].copy()
        mat.name = name
        geo.slots[name] = mat

    corners = {}

    class PondStonework(Stonework):
        def leaf(self, verts, faces, colors):
            # Export a continuous pigment field, including the narrow midribs.
            dye = {tuple(p): c for p,c in zip(verts,colors)}
            def sample(x,y,z):
                return dye[(x,y,z)]
            geo.add(verts, faces, lambda _: sample, 'Leaf')

        def leaf_uv(self, verts, faces, colors, uv):
            assert len(verts) == len(uv) == len(colors)
            for i,face in enumerate(faces,len(geo.faces)):
                corners[key][i] = [uv[v] for v in face]
            self.leaf(verts,faces,colors)

    g = PondStonework()
    for part, module in (('Bank', yihe_shore), ('Lilies', yihe_lilies)):
        if bank_only and part=='Lilies':
            continue
        key = edition+part
        corners[key] = {}
        geo.joint(key, (0,0,0))
        block = adapt(g,part) if adapt else g
        module.build(block)
        if hasattr(block,"finish_bank"):
            block.finish_bank()
    manifest, objects = geo.export_meshes('SM_', directory, sharp_angle=.70,
                                          corner_uv=lambda part,i: corners[part].get(i))
    # The FBX pivot follows the water component in game. Only lift the study.
    if not bank_only:
        objects[edition+'Lilies'].location.z = 125
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            view = area.spaces.active
            view.overlay.show_floor = False
            view.shading.color_type = 'VERTEX'
            view.region_3d.view_distance = 7900
    bpy.context.preferences.filepaths.save_version = 0
    target = directory/'study.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True)
    print(edition.upper(), sum(m['triangles'] for m in manifest.values()), target)


def atlas(obj, path=out/'T_YiheShore.png', *, bank_lanes=(0,)):
    """Project the FBX triangles including stems, shade, and folded leaves."""
    import numpy as np
    import qingbo_bank as q
    mesh = obj.data
    uv = np.empty((len(mesh.loops),2),dtype=np.float32)
    mesh.uv_layers.active.data.foreach_get('uv',uv.ravel())
    assert np.isfinite(uv).all()
    for start in ([2,4,6,8] if obj.name.endswith('Lilies') else bank_lanes):
        sample = uv[(uv[:,0]>=start) & (uv[:,0]<=start+1)]
        assert len(sample)>5000 and sample[:,1].min()>=0 and sample[:,1].max()<=1
        print('YIHE_UV',obj.name,start,len(sample))
    if obj.name.endswith('Lilies'):
        return
    bank = q.Bank()
    col = mesh.color_attributes['Col']
    rgb = np.empty((len(col.data),4),dtype=np.float32)
    col.data.foreach_get('color',rgb.ravel())
    idx = np.array([t.loops if col.domain=='CORNER' else t.vertices for t in mesh.loop_triangles])
    pigment = np.rint(np.clip(rgb[idx,:3].mean(axis=1),0,1)**(1/2.2)*255).astype('uint8')
    xyz = [(v.co.x,-v.co.y,v.co.z) for v in mesh.vertices]
    for tri,tint in zip(mesh.loop_triangles,pigment):
        points = [xyz[i] for i in tri.vertices]
        x,y = (sum(v[k] for v in points) for k in (0,1))
        side = (0 if x>0 else 2) if abs(x)>abs(y) else (1 if y>0 else 3)
        a,b = ((1,0),(0,1),(-1,0),(0,-1))[side]
        pts = [((.5+(a*y-b*x)/6000.)*q.W-.5,(q.TOP-z)*q.ROWS/q.SPAN-.5,3000.-(a*x+b*y))
               for x,y,z in points]
        bank.tri(side,*pts,tint.tobytes()+bytes([255]))
    q.write(bank,path)


def verify(publish):
    from tingying_check import check
    master = root/'Art/JinCi_Yihe.blend'
    slots = {'SM_YiheBank':['Stone','Leaf','Wood'], 'SM_YiheLilies':['Leaf']}
    check(study, directory=out, expected=slots, floating='SM_YiheLilies', on_fbx=atlas)
    if publish:
        with study.open('rb') as src, master.open('xb') as dst:
            shutil.copyfileobj(src,dst)
        assert master.read_bytes() == study.read_bytes()
        print('YIHE_PUBLISHED', master)


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if not args:
        generate()
    else:
        assert args in (['--check'],['--publish'])
        verify('--publish' in args)

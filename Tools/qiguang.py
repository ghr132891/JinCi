"""Terrace steps and plain overturned-bowl bases, relative to Lotus::Center (cm).
Run in Blender with -- --draft, --publish or --check <file.blend>.
"""
from math import radians
from pathlib import Path
import json
import sys
import bpy as b
import numpy as np
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'Tools'))
src = root/'Saved/Qiguang/mesh'
artist = root/'Art/JinCi_Qiguang.blend'


def layout():
    # +Y at the nose points up the flight. Rotate the opposite run, never
    # mirror it. Z is the nominal height supplied by ASanctumHall::Height.
    for side in (-1,1):
        yaw=0 if side>0 else 180
        for i,z in enumerate((14,28,42,56,80)):
            for j in range(10):
                yield ('Landing' if i==4 else 'Step'),(j-4.5)*310,side*(230+55*i),z,yaw,(1,1,1)
        for i in range(-4,5):
            yield 'Dado',340*i,1178*side,80,yaw,(1,1,1)
            yield 'Base',340*i,1165*side,145,yaw,(1,1,1)
            yield 'Post',340*i,1165*side,217,yaw,(1,1,1)


def make(out):
    # Importing pilgrim_shapes starts a clean workspace. Never import on readback.
    from pilgrim_shapes import slots,scene,export_meshes
    import qiguang_base, qiguang_steps, qiguang_post
    src.mkdir(parents=True,exist_ok=True)
    bs=slots['Skin'].node_tree.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=.62
    qiguang_steps.build()
    qiguang_base.build()
    qiguang_post.build()
    meta, objects = export_meshes('SM_', src, sharp_angle=.72)
    seen = set()
    for index, (label,x,y,z,yaw,scale) in enumerate(layout()):
        part = objects['Qiguang'+label]
        if label in seen:
            part = part.copy()
            scene.collection.objects.link(part)
        part.name = '%s_%02d'%(label,index)
        seen.add(label)
        part.location = x,-y,z
        part.rotation_euler.z = -radians(yaw)
        part.scale = scale
    assert len(meta) == 5
    b.ops.object.camera_add(location=(-1301,-18,317))
    cam = scene.camera = b.context.object
    cam.rotation_euler = (Vector((119,-813,117))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.clip_end = 7000
    cam.data.angle = radians(79)
    scene.world = b.data.worlds.new('Dusk')
    scene.world.color = (.2,.24,.31)
    b.ops.object.light_add(type='AREA', location=(190,0,343))
    key = b.context.object
    key.rotation_euler = (Vector((45,-654,123))-key.location).to_track_quat('-Z','Y').to_euler()
    key.data.energy = 960000
    key.data.size = 840
    b.ops.object.select_all(action='DESELECT')
    for scr in b.data.screens:
        for area in scr.areas:
            if area.type=='VIEW_3D':
                view=area.spaces.active
                view.shading.color_type='VERTEX'
                view.shading.show_cavity=True
                view.overlay.show_overlays=False
                view.clip_end=7200
                view.region_3d.view_distance=1760
                view.region_3d.view_location=(119,-813,117)
                view.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
    b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)


def check(path):
    import altar_check
    b.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    assert abs(b.context.scene.unit_settings.scale_length-.01)<1e-6
    limits = dict(Post=((-47,-47,-1),(47,47,403)),Base=((-60,-60,-1),(60,60,72)), Dado=((-170,-73,-2),(170,73,65)),
                  Step=((-155,-.79,-14.3),(155,55,0)), Landing=((-155,-.79,-24.3),(155,30,0)))
    altar_check.slots.update({name:('Skin',) for name in limits})
    altar_check.slots['Post']=('Lacquer',)
    altar_check.limits.update(limits)
    meta=json.loads((src/'parts.json').read_text())
    models={}
    total=0
    actual={o.name:o for o in b.context.scene.objects if o.type=='MESH'}
    assert len(actual)==154
    totals={name:0 for name in limits}
    for i,(label,x,y,z,yaw,scale) in enumerate(layout()):
        ob=actual['%s_%02d'%(label,i)]
        mesh=ob.data
        assert ob.parent is None
        np.testing.assert_allclose(ob.location,(x,-y,z),atol=.001)
        np.testing.assert_allclose(ob.scale,scale,atol=1e-6)
        np.testing.assert_allclose(ob.rotation_euler,(0,0,-radians(yaw)),atol=1e-5)
        if label not in models:
            mesh.calc_loop_triangles()
            xyz,tri,risk=altar_check.part(label,mesh)
            spec=meta['SM_Qiguang'+label]
            assert not risk and len(tri)==spec['triangles']
            assert spec['slots']==list(altar_check.slots[label])
            np.testing.assert_allclose([xyz.min(0),xyz.max(0)],spec['bounds'],atol=.001)
            models[label]=(mesh,xyz,len(tri))
        source,xyz,n=models[label]
        assert source==mesh
        total+=n
        totals[label]+=1
        low,high=xyz.min(0),xyz.max(0)
        if label=='Post':
            assert abs(z+high[2]-620)<.01 and abs(z+low[2]-216)<.01
            assert np.hypot(xyz[:,0],xyz[:,1]).max()<=47.
        elif label in ('Base','Dado'):
            # Supports begin at |Y|=1104. No stone projects onto the usable floor.
            assert abs(y)+low[1]>=1104 and abs(y)+high[1]<=1251
            if label=='Base':
                assert np.hypot(xyz[:,0],xyz[:,1]).max()<=60.01
                assert abs(z+high[2]-217)<.01
            else:
                assert abs(z+high[2]-145)<.01
        else:
            assert abs(x)+max(abs(low[0]),abs(high[0]))<=1550.01
            assert abs(high[2])<.01 and -.9<low[1]<=0.
            assert abs(high[1]-(55 if label=='Step' else 30))<.01
            assert (z<60)==(label=='Step') and z<=110
            previous=56 if label=='Landing' else z-14
            assert -.5<z+low[2]-previous<0
    assert totals==dict(Step=80,Landing=20,Base=18,Dado=18,Post=18)
    print('JC_QIGUANG_GEOMETRY_OK',totals,'triangles',sum(m[2] for m in models.values()),'placed',total)


args=sys.argv[sys.argv.index('--')+1:]
if args[0]=='--check':
    check(Path(args[1]).resolve(strict=True))
else:
    assert args in (['--draft'], ['--publish'])
    if args[0]=='--publish':
        assert not artist.exists()
        make(artist)
    else:
        make(src/'Qiguang.blend')

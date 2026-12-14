"""New beam fascia and hanging silk lights, relative to Lotus::Center (cm).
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
src = root/'Saved/Zhaoying/mesh'
artist = root/'Art/JinCi_Zhaoying.blend'


def layout():
    for sign in (-1, 1):
        # Type, X, Y, Z, yaw, scale. Only the end ties need rescaling.
        for i in range(8):
            yield 'Beam', (i-3.5)*340, sign*1088.38, 641, 180 if sign > 0 else 0, (1, 1, 1)
        for i in range(6):
            yield 'Beam', sign*1357.38, (i-2.5)*334, 641, sign*90, (334/340, 1, 1)
        for x in (-1190, -510, 510, 1190):
            scale = .84 if abs(x)>800 else 1.02
            yield 'Lamp', x, sign*1032, 624-105*scale, sign*x*.13, (scale,)*3
        for y in (-501, 501):
            scale = .91 if sign>0 else 1.03
            yield 'Lamp', sign*1281, y, 624-105*scale, y*.27, (scale,)*3
        if sign < 0:
            for y in (-835, 835):
                yield 'Lamp', -1281, y, 624-105*.81, y*.14, (.81,)*3


def make(out):
    # Importing pilgrim_shapes starts a clean workspace. Never import on readback.
    from pilgrim_shapes import slots, scene, export_meshes
    import zhaoying_beam, zhaoying_lamp
    src.mkdir(parents=True, exist_ok=True)
    silk = slots['Paper'] = slots['Silk'].copy()
    silk.name = 'Paper'
    nodes = silk.node_tree.nodes
    bs = nodes.get('Principled BSDF')
    silk.node_tree.links.new(bs.inputs['Base Color'].links[0].from_socket, bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value = .73
    zhaoying_beam.build()
    zhaoying_lamp.build()
    meta, objects = export_meshes('SM_', src, sharp_angle=.72)
    seen = set()
    for index, (label,x,y,z,yaw,scale) in enumerate(layout()):
        part = objects['Zhaoying'+label]
        if label in seen:
            part = part.copy()
            scene.collection.objects.link(part)
        part.name = '%s_%02d'%(label,index)
        seen.add(label)
        part.location = x,-y,z
        part.rotation_euler.z = -radians(yaw)
        part.scale = scale
    assert len(meta) == 2
    b.ops.object.camera_add(location=(-730,0,344))
    cam = scene.camera = b.context.object
    cam.rotation_euler = (Vector((1350,0,566))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.clip_end = 7000
    cam.data.angle = radians(79)
    scene.world = b.data.worlds.new('Dusk')
    scene.world.color = (.2,.24,.31)
    b.ops.object.light_add(type='AREA', location=(190,0,343))
    key = b.context.object
    key.rotation_euler = (Vector((1350,0,583))-key.location).to_track_quat('-Z','Y').to_euler()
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
                view.region_3d.view_distance=2060
                view.region_3d.view_location=(280,0,530)
                view.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
    b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)


def check(path):
    import altar_check
    b.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    assert abs(b.context.scene.unit_settings.scale_length-.01)<1e-6
    altar_check.slots.update(Beam=('Lacquer','Skin','Bronze'), Lamp=('Paper','Lacquer','Bronze','Silk'))
    altar_check.limits.update(Beam=((-170,-12,-24),(170,12,24)), Lamp=((-25,-25,-83),(25,25,105)))
    meta=json.loads((src/'parts.json').read_text())
    models={}
    total=0
    actual={o.name:o for o in b.context.scene.objects if o.type=='MESH'}
    assert len(actual)==42
    lamps=[]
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
            spec=meta['SM_Zhaoying'+label]
            assert not risk and len(tri)==spec['triangles']
            assert spec['slots']==list(altar_check.slots[label])
            np.testing.assert_allclose([xyz.min(0),xyz.max(0)],spec['bounds'],atol=.001)
            models[label]=(mesh,xyz,len(tri))
        source,xyz,n=models[label]
        assert source==mesh
        total+=n
        if label=='Lamp':
            k=scale[2]
            assert abs(xyz[:,2].max()*k+z-624)<.01
            assert z+xyz[:,2].min()*k>425
            assert np.hypot(x,y)-np.linalg.norm(xyz[:,:2],axis=1).max()*k>990
            lamps.append((x,y,z))
    assert len(set(lamps))==14
    print('JC_ZHAOYING_GEOMETRY_OK beams=28 lamps=14 placed=%d'%(total,))


args=sys.argv[sys.argv.index('--')+1:]
if args[0]=='--check':
    check(Path(args[1]).resolve(strict=True))
else:
    assert args in (['--draft'], ['--publish'])
    if args[0]=='--publish':
        assert not artist.exists()
        make(artist)
    else:
        make(src/'Zhaoying.blend')

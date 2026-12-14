"""Bake the two pairs of virtual reflection planes from the authored gallery.

Run from the project root after authoring the FBX set, before import.
B=/Applications/Blender.app/Contents/MacOS/Blender
"$B" -b --factory-startup --python-exit-code 1 -P Tools/well.py -- --draft
"$B" -b Saved/Well/mesh/Well.blend -t 5 --python-exit-code 1 -P Tools/well_bake.py

Writes T_Well{Hall,Post}{Y,X}.png beside Well.blend (1024 x 512, sRGB).
Hall is RGB. Post is RGBA with coverage in A. In both, V runs from Z=0
to Z=-880 cm. For Y, U runs from game X=-1320 to X=1320; for X, U runs
from game Y=1070 to Y=-1070.

The separate transparent post rows retain the parallax against the outer
wall when sampled by the water. Everything is rendered from the source
meshes. No changes are written to the Blender scene on disk.
"""
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector


def configure(scene):
    scene.render.engine='CYCLES'
    scene.cycles.samples=8
    scene.cycles.max_bounces=2
    scene.cycles.use_denoising=True
    scene.render.resolution_percentage=100
    scene.render.resolution_x=1024
    scene.render.resolution_y=512
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_depth='8'
    scene.render.use_file_extension=True
    scene.view_settings.view_transform='AgX'
    scene.view_settings.exposure=0.
    scene.world=bpy.data.worlds.new('Reflected skylight')
    scene.world.color=(.018,.041,.061)
    bpy.ops.object.camera_add(location=(0,0,-440))
    scene.camera=cam=bpy.context.object
    cam.data.type='ORTHO'
    cam.data.sensor_fit='HORIZONTAL'
    cam.data.clip_start=.01
    cam.data.clip_end=1800
    return cam


def emission(name, strength):
    mat=bpy.data.materials[name]
    nodes=mat.node_tree.nodes
    bs=next(node for node in nodes if node.type=='BSDF_PRINCIPLED')
    source=bs.inputs['Base Color'].links[0].from_socket
    mat.node_tree.links.new(source,bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value=strength


def light(scene, point, color, power, size, target=None):
    data=bpy.data.lights.new('Window' if target else 'Lantern', 'AREA' if target else 'POINT')
    data.energy=power
    data.color=color
    if target:
        data.shape='DISK'
        data.size=size
    else:
        data.shadow_soft_size=size
    obj=bpy.data.objects.new(data.name,data)
    scene.collection.objects.link(obj)
    obj.location=point
    if target:
        obj.rotation_euler=(Vector(target)-Vector(point)).to_track_quat('-Z','Y').to_euler()


def alignment(scene,cam,axis,width):
    # Looking out from the centre, the camera's horizontal basis has the
    # opposite sign to the water shader coordinates. Reflect the entire set
    # along that axis, lights included. Z stays up in both projections.
    along_y=axis=='Y'
    flip=Matrix.Diagonal((-1,1,1,1) if along_y else (1,-1,1,1))
    d=Vector((0,-1,0) if along_y else (1,0,0))
    across=Vector((1,0,0) if along_y else (0,1,0))
    cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=width
    # The UV surfaces have different physical widths but share the same
    # texel count. Compensate with non-square pixels during projection.
    scene.render.pixel_aspect_x=width/(2*880.)
    scene.render.pixel_aspect_y=1.
    bpy.context.view_layer.update()
    for x,y in ((0,0),(1,1),(.5,.5)):
        corner=d*800.+across*(width*(x-.5))+Vector((0,0,880*(y-1)))
        q=world_to_camera_view(scene,cam,flip@corner)
        assert abs(q.x-x)<1e-5 and abs(q.y-y)<1e-5,(axis,x,y,q)
    return flip


def bake():
    path=Path(bpy.data.filepath)
    assert path.is_file() and path.stem=='Well', 'Open Well.blend first'
    scene=bpy.context.scene
    for obj in list(scene.objects):
        if obj.type=='LIGHT':
            bpy.data.objects.remove(obj,do_unlink=True)
        else:
            obj.hide_render=True
    hall=[o for o in scene.objects if o.name.startswith('SM_WellEnclosure')]
    lamps=[o for o in scene.objects if o.name.startswith('SM_WellLamp')]
    posts=[o for o in scene.objects if o.name.startswith('SM_WellBent')]
    assert (len(hall),len(lamps),len(posts))==(1,14,14)
    cam=configure(scene)
    emission('Sky',1.25)
    emission('Glow',7.)
    # The authored coordinates use one Blender unit per centimetre.
    for lamp in lamps:
        p=lamp.matrix_world.translation
        normal=Vector((0,1 if p.y<0 else -1,0)) if abs(p.y)/1070>abs(p.x)/1320 else Vector((-1 if p.x>0 else 1,0,0))
        light(scene,p+Vector((0,0,65))+normal*39,(1.,.34,.082),157000,28)
    light(scene,(-170,190,135),(.47,.71,1.),8.2e6,1280,(0,0,-740))
    light(scene,(150,60,-675),(.17,.66,.77),2.4e6,970,(0,0,80))
    bpy.context.view_layer.update()
    originals={o:o.matrix_world.copy() for o in scene.objects if o.type in ('MESH','LIGHT')}
    for axis,width,count in [('Y',2640.,4),('X',2140.,3)]:
        flip=alignment(scene,cam,axis,width)
        for obj,mat in originals.items():
            obj.matrix_world=flip@mat
        row=[o for o in posts if abs(originals[o].translation.y+685 if axis=='Y'
                                     else originals[o].translation.x-935)<.01]
        assert len(row)==count,(axis,len(row))
        for layer in ('Hall','Post'):
            transparent=layer=='Post'
            for o in hall+lamps:
                o.hide_render=False
                o.visible_camera=not transparent
            for o in posts:
                o.hide_render=not transparent or o not in row
                o.visible_camera=True
            scene.render.film_transparent=transparent
            scene.render.image_settings.color_mode='RGBA' if transparent else 'RGB'
            scene.render.filepath=str(path.with_name('T_Well'+layer+axis+'.png'))
            bpy.ops.render.render(write_still=True)
            print('JC_WELL_BAKE',layer,axis,width,count,scene.render.filepath,flush=True)


if __name__=='__main__':
    bake()

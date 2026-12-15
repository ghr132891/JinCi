"""Bake two orthographic views from the original, layered SM_Paper mesh in Blender."""
from pathlib import Path
import bpy
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
assert Path(bpy.data.filepath).resolve() == root/'Art/JinCi_Prelude.blend'
out = root/'Saved/Yingling'
out.mkdir(exist_ok=True, parents=True)
scene = bpy.context.scene
mesh = bpy.data.objects['SM_Paper']
assert abs(mesh.dimensions.z - 195.) < .2
for obj in scene.objects:
    if obj.type == 'MESH':
        obj.hide_render = obj != mesh
scene.render.engine = 'CYCLES'
scene.cycles.samples = 12
scene.render.film_transparent = True
scene.render.resolution_x = scene.render.resolution_y = 512
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.render.image_settings.color_depth = '8'
cam = scene.camera
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 208.
focus = mesh.location + Vector((0, 0, 97.5))
for side, sign in [('Face', 1), ('Back', -1)]:
    cam.location = focus + Vector((500*sign, 0, 0))
    cam.rotation_euler = (focus-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath = str(out/f'T_Yingling{side}.png')
    bpy.ops.render.render(write_still=True)
    print('JC_YINGLING_BAKE', side, mesh.dimensions[:], flush=True)

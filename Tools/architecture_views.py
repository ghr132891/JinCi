"""Optional Cycles detail studies in Saved/Models, independent from UE screenshots."""
import bpy as b
from pathlib import Path
from mathutils import Vector as V
scene=b.context.scene
out=Path(b.data.filepath).parent.parent/'Saved/Models'
out.mkdir(exist_ok=True)
scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.65,.79,.93,1)
scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.83
scene.cycles.samples=10
scene.render.resolution_x=1600
scene.render.resolution_y=980
scene.render.image_settings.file_format='PNG'
for name,loc,at,mm in [
    ('ShengMu',(-2870,428,720),(4010,0,1110),41),
    ('XianDian',(-580,-1530,1030),(-4770,0,921),40),
    ('FeiLiang',(-1960,2210,562),(800,-160,11),26),
    ('Dragon',(2470,230,588),(3260,811,546),42),
    ('Piers',(-2110,1610,-302),(-335,-180,-356),29)]:
    if "--facade" in __import__("sys").argv and name not in ("ShengMu","Dragon","FeiLiang"):continue
    cam=scene.camera
    cam.location=loc
    cam.rotation_euler=(V(at)-V(loc)).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=mm
    scene.render.filepath=str(out/(name+'.png'))
    b.ops.render.render(write_still=True)

"""Pedestal and pond bed for standalone Blender inspection. UE uses the actual collision map."""
import bpy as b
from pathlib import Path
def make_setting():
    if b.data.collections.get('Study | Ground'):return
    setting=b.data.collections.new('Study | Ground')
    b.context.scene.collection.children.link(setting)
    def slab(label,p,d,c):
        b.ops.mesh.primitive_cube_add(size=1,location=p)
        obj=b.context.object
        for coll in list(obj.users_collection):coll.objects.unlink(obj)
        setting.objects.link(obj)
        obj.name=label
        obj.scale=d
        m=b.data.materials.get(label) or b.data.materials.new(label)
        m.diffuse_color=(*c,1)
        obj.data.materials.append(m)
        attr=obj.data.color_attributes.new(name='Col',type='BYTE_COLOR',domain='CORNER')
        for item in attr.data:item.color=m.diffuse_color
    slab('Basin',(0,0,-800),(6100,6100,201),(.044,.125,.116))
    for s in [-1,1]:
        slab('Side bank',(0,s*4510,-342),(6060,3010,891),(.22,.205,.17))
        slab('Landscape',(0,s*9350,-85),(25000,6800,171),(.084,.127,.063))
        slab('Landscape',(s*9390,0,-85),(6800,12400,171),(.084,.127,.063))
        slab('Boundary wall',(0,s*5930,433),(12000,115,747),(.57,.50,.38))
        slab('Boundary wall',(s*5930,0,433),(115,12000,747),(.57,.50,.38))
        slab('Coping',(0,s*5930,833),(12000,165,65),(.076,.107,.099))
        slab('Coping',(s*5930,0,833),(165,12000,65),(.076,.107,.099))
    b.context.scene.world.use_nodes=True
    bg=b.context.scene.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.65,.79,.93,1)
    bg.inputs[1].default_value=.83
if __name__=='__main__':
    make_setting()
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=b.data.filepath,compress=True)

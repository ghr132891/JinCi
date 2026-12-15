"""Compare the cypress FBX, the editable master and the previous root placement."""
from math import asin, degrees
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree

root = Path(__file__).resolve().parents[1]
name = 'SM_BaiyinCypress'
bpy.ops.wm.open_mainfile(filepath=str(root/'Art/JinCi_BaiyinCypress.blend'))
src = bpy.data.objects[name].data
assert bpy.context.scene.camera and len(src.uv_layers)==1 and src.has_custom_normals
packed = {img.name.split('.')[0] for img in bpy.data.images if img.packed_file}
assert {'T_Bark_C','T_Bark_N','T_BaiyinScales'} <= packed
mask = bpy.data.images['T_BaiyinScales.png']
assert mask.colorspace_settings.name=='Non-Color' and mask.alpha_mode=='CHANNEL_PACKED'
coords = [v.co.copy() for v in src.vertices]
wood = [tuple(p.vertices) for p in src.polygons if p.material_index==0]
tree = BVHTree.FromPolygons(coords,wood)
fronds = [p for p in src.polygons if p.material_index==1]
assert len(fronds)==4704*4 and all(len(f.vertices)==4 for f in fronds)
# Each independent 3 × 3 spray starts with the bottom left corner, then the anchor.
anchors = [coords[min(fronds[i].vertices)+1] for i in range(0,len(fronds),4)]
gap = max(tree.find_nearest(point)[-1] for point in anchors)
print('JC_BAIYIN_ANCHORS',len(anchors),'max distance to wood',gap,'cm')
assert gap<3.
normals = {src.loops[i].vertex_index:src.corner_normals[i].vector.copy()
           for p in fronds for i in p.loop_indices}
assert len(normals)==4704*9

bpy.ops.wm.open_mainfile(filepath=str(root/'Art/JinCi_QingboCypress.blend'))
old = bpy.data.objects['SM_QingboCypress'].data
dev = max((coords[v.index]-v.co).length for v in old.vertices[:1426] if v.co.z<295.)
print('JC_BAIYIN_ROOT max deviation cm',dev)
assert dev<.001

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system='METRIC'
bpy.context.scene.unit_settings.scale_length=.01
fbx = root/'Saved/Baiyin/mesh'/(name+'.fbx')
bpy.ops.import_scene.fbx(filepath=str(fbx),colors_type='LINEAR')
new = bpy.data.objects[name]
mesh = new.data
assert len(mesh.polygons)==69038 and len(mesh.vertices)==len(coords)
assert len(mesh.color_attributes)==1 and len(mesh.uv_layers)==1
assert tuple(x.name for x in mesh.materials)==('Rind','Spray')
minimum = min(p.area for p in mesh.polygons)
assert minimum>1e-7
diff = max((p-new.matrix_world@v.co).length for p,v in zip(coords,mesh.vertices))
mesh.calc_tangents()
assert all(loop.tangent.length>=.1 and loop.bitangent.length>=.1 for loop in mesh.loops)
print('JC_BAIYIN_FBX',len(mesh.vertices),len(mesh.polygons),minimum,diff)
assert diff<.01 and mesh.has_custom_normals

loops = [i for p in mesh.polygons if p.material_index==1 for i in p.loop_indices]
errors = sorted((mesh.corner_normals[i].vector-normals[mesh.loops[i].vertex_index]).length for i in loops)
maximum = degrees(2.*asin(errors[-1]*.5))
p99 = degrees(2.*asin(errors[int(.99*len(errors))]*.5))
print('JC_BAIYIN_NORMALS maximum angle',maximum,'p99',p99)
assert errors[int(.99*len(errors))]<.002 and maximum<1.
uvs = {tuple(mesh.uv_layers[0].data[i].uv) for i in loops}
assert all(0<=u<=1 and 0<=v<=1 for u,v in uvs)
assert len(uvs)==9 and (.5,0.) in uvs and (.5,1.) in uvs
print('JC_BAIYIN_GEOMETRY_OK')

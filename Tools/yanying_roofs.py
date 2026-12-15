"""Generate one-material roof shadow casters in the original FBX local space."""
from pathlib import Path
import json
import sys
import bpy

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'Tools'))
import jinci_art as j

court = '--xianjing' in sys.argv
edition = 'Xianjing' if court else 'Yanying'
out = root/'Saved'/edition
out.mkdir(exist_ok=True, parents=True)
manifest = {}
jobs = [
    ('Roof', (-4825,0,410), (-4770,0,1123,1110,1170,541,622,True)),
    ('Skirt', (4510,0,150), (4470,0,1030,1660,2180,322,674,False))]
if court:
    jobs = [
        ('Hall', (4510,0,150), (4470,0,1675,1280,1860,611,704,True)),
        ('North', (300,3500,900), None),
        ('South', (300,-3500,900), None)]
for label, pivot, params in jobs:
    name = 'SM_'+edition+label
    j.group(name,pivot)
    if params:
        j.roof(*params, pitch=None, rafter_floor=48.5 if label=="Hall" else None)
    else:
        j.pavilion(1 if label=='North' else -1, caster=True)
    verts, faces, _ = j.groups[name]
    data = bpy.data.meshes.new(name)
    data.from_pydata([(x-pivot[0],pivot[1]-y,z-pivot[2]) for x,y,z in verts], [],
                     [f[::-1] for f in faces])
    data.update()
    assert not data.validate()
    # Valid planar coordinates on the dominant face for the FBX tangent basis.
    uv = data.uv_layers.new(name='Surface')
    for poly in data.polygons:
        drop = max(range(3), key=lambda i:abs(poly.normal[i]))
        for idx in poly.loop_indices:
            v = data.vertices[data.loops[idx].vertex_index].co
            uv.data[idx].uv = (v[(drop+1)%3]/512.,v[(drop+2)%3]/512.)
    obj = bpy.data.objects.new(name,data)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH'},
                             axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE',use_triangles=True)
    obj.select_set(False)
    count=sum(len(f)-2 for f in faces)
    assert count < (64000 if court else 24000)
    manifest[name] = dict(triangles=count,origin=pivot)
    print('JC_'+edition.upper()+'_BAKE',name,count,flush=True)
(out/'parts.json').write_text(json.dumps(manifest,indent=2))

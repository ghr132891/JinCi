"""Assemble the carved stage floor and its 22 piers in centimetres.
Blender -b --factory-startup --python-exit-code 1 -P Tools/langying.py -- --draft
"""
import sys
from math import pi,radians
from pathlib import Path
import bpy
from mathutils import Vector as V
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
from pilgrim_shapes import slots,parts,scene,export_meshes
import langying_boards as boards
import langying_fascia as fascia
import langying_plinth as plinth

out=root/'Saved/Langying/mesh'
out.mkdir(exist_ok=True,parents=True)
dest=root/'Art/JinCi_Langying.blend'
if '--publish' in sys.argv:assert not dest.exists(),'Keep the edited model.'
for name,rough in [('Stone',.74),('Carving',.54),('Plank',.56)]:
    mat=slots[name]=slots['Silk'].copy()
    mat.name=name
    mat.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=rough

boards.build(True)
boards.build(False)
fascia.build()
plinth.build()
manifest,objects=export_meshes('SM_',out,sharp_angle=.805,corner_uv=boards.uv)
for key,spec in manifest.items():
    print('JC_LANGYING_SOURCE',key,spec['triangles'],spec['slots'],spec['bounds'],flush=True)
    assert spec['origin']==(0,0,0) and len(spec['slots'])<=4

# Individually fitted boards, the fascia and corner extensions must cover
# the same rectangle as each of the four movement boxes, exactly once.
for long in (True,False):
    key='LangyingLong' if long else 'LangyingShort'
    half=1400 if long else 550
    opening=800 if long else 550
    rectangles=boards.bays[key]+[(-opening,opening,-600,-552)]
    assert all(-half<=a<b<=half and -600<=c<d<=0 for a,b,c,d in rectangles)
    area=sum((b-a)*(d-c) for a,b,c,d in rectangles)
    assert abs(area-2*half*600)<.0001
    for i,(a,b,c,d) in enumerate(rectangles):
        assert all(f<=a or e>=b or h<=c or g>=d for e,f,g,h in rectangles[:i])
    assert max(z for x,y,z in parts[key][2])<2.2
    print('JC_LANGYING_PLAN',key,'boards',len(rectangles)-1,'area_cm2',area)
assert all(-100<=x<=100 and y<=48.01 and z<=2.2 and (y>=0 or z<-12)
           for x,y,z in parts['LangyingFascia'][2])
assert all(abs(x)<=50.01 and abs(y)<=50.01 and z>=0
           for x,y,z in parts['LangyingBent'][2] if z<49.)

count={k:0 for k in objects}
def place(label,x,y,q,scale=1.):
    key='Langying'+label
    obj=objects[key]
    if count[key]:
        obj=obj.copy()
        scene.collection.objects.link(obj)
    obj.location=((x,-y,0),(-y,-x,0),(-x,y,0),(y,x,0))[q]
    obj.rotation_euler.z=-q*pi/2
    obj.scale=(scale,1,1)
    count[key]+=1

for q in range(4):
    half,depth,bays,n=(1400,1150,6,8) if q%2==0 else (1150,1400,5,6)
    place('Long' if q%2==0 else 'Short',0,depth,q)
    for i in range(bays):
        place('Bent',(half-58)*(2*i/bays-1),depth-58,q)
    width=(half-600)*2/n
    for i in range(n):
        place('Fascia',width*(i+.5-n/2),depth-600,q,width/200)
assert list(count.values())==[2,2,28,22]
print('JC_LANGYING_ASSEMBLY',count,sum(m['triangles']*count[key[3:]] for key,m in manifest.items()))
bpy.ops.object.camera_add(location=(-1123,-585,120))
cam=scene.camera=bpy.context.object
cam.rotation_euler=(V((318,-853,72))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.angle=radians(77)
cam.data.clip_end=7500
scene.world=bpy.data.worlds.new('Sun under a painted eave')
scene.world.color=(.175,.182,.188)
bpy.ops.object.select_all(action='DESELECT')
for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active
            v.shading.color_type='VERTEX'
            v.shading.show_cavity=True
            v.overlay.show_overlays=False
            v.region_3d.view_distance=1990
            v.region_3d.view_location=(0,0,95)
            v.region_3d.view_rotation=(V((0,0,0))-V((-1450,-1800,1550))).to_track_quat('-Z','Y').to_euler().to_quaternion()
if '--publish' in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
elif '--draft' in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Langying.blend'),compress=True)

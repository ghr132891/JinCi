"""B3 listening pool. All lengths in cm. Run in Blender with -- --draft [--hanguang]."""
from math import sin,cos,pi
from pathlib import Path
from random import Random
import sys
import bpy as b
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
from pilgrim_shapes import colour,value,joint,solid,scene,slots,export_meshes
import tarn_pier,tarn_steps

hanguang='--hanguang' in sys.argv
prefix='Hanguang' if hanguang else 'Tarn'
out=root/'Saved'/prefix/'mesh'
out.mkdir(exist_ok=True,parents=True)
dest=root/'Art'/('JinCi_'+prefix+'.blend')
if '--publish' in sys.argv and dest.exists():
    raise FileExistsError(dest)

for name,rough in [('Stone',.58),('Carving',.45),('Sky',.74),('Moss',.77)]:
    mat=slots[name]=slots['Silk'].copy()
    mat.name=name
    bs=mat.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=rough
    if name=='Carving':
        bs.inputs['Metallic'].default_value=.5
    if name=='Sky':
        vc=next(n for n in mat.node_tree.nodes if n.type=='VERTEX_COLOR')
        mat.node_tree.links.new(vc.outputs['Color'],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=1.65

def clerestory():
    """One 756 cm bay. The old steles and centreline of the lintel stay exposed."""
    joint('TarnLight',(0,0,0))
    rng=Random(10945)
    elm,rose,bronze,black,teal,amber,cold,ash=map(colour,
        '50332B 83402E B58750 271C1A 3E6963 FBBB71 ABCBCC 77776E'.split())
    def piece(x,y,z,w,d,h,c,slot='Lacquer',angle=0.):
        a,f=cos(angle),sin(angle)
        points=[(u*w*.5,v*d*.5) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
        rows=[[(x+a*u-f*t,y+v,z+f*u+a*t) for u,v in points] for t in (-h*.5,h*.5)]
        solid(rows,c,slot)
    # Narrow, shadowed infill and stone courses below the beam. The panels
    # behind the inscriptions sit just proud of the original wall plane.
    piece(0,-2,275,662,5,390,black)
    for j in range(6):
        n=6+(j%2)
        w=659./n
        for k in range(n):
            piece((k+.5-.5*n)*w,-8,117+j*63,w-1.51,9+rng.random()*3,61.4,
                  value(ash,rng.uniform(.72,1.08)),'Stone')
    # Four bays with inset outer frames and glazing. Cut the fretwork as
    # actual raised timber so the top silhouettes respond to camera motion.
    piece(0,-19,776,656,36,397,black)
    for i in range(4):
        x=(i-1.5)*150
        piece(x,-39,754,144,6,246,value(cold if i in (1,2) else amber,.52+.15*i),'Sky')
        for s in (-1,1):
            piece(x+s*70,-52,754,11,21,282,rose)
            piece(x,-52,754+s*126,134,21,12,elm)
            piece(x,-64,754+s*118,131,4,2.5,bronze)
            for k in (-1,0,1):
                piece(x+43*s,-55,755+73*k,4,12,75,elm)
                piece(x+21*s,-51,755+73*k,3.5,9,75,elm)
            piece(x+s*27,-61,755,80,13,7,teal,angle=s*pi/4)
            piece(x+s*27,-61,700,80,13,7,teal,angle=-s*pi/4)
        for h in (671,812,855):
            piece(x,-56,h,129,9,5,elm)
        piece(x,-57,813,34,8,34,rose,angle=pi/4)
        piece(x,-63,813,16,6,16,bronze,angle=pi/4)
    for z,thick,d,c in [(603,32,90,elm),(616,5,96,bronze),(899,23,74,teal),
                         (914,6,80,bronze),(939,39,73,rose),(964,9,87,elm)]:
        piece(0,-d*.5,z,660,d,thick,c)
    for x in (-315,315):
        piece(x,-44,755,27,40,278,elm)
    for k in range(-8,9):
        piece(k*36,-42,938,17,11,17,teal,angle=pi/4)
        piece(k*36,-49,938,7,5,7,bronze,angle=pi/4)

if hanguang:
    import hanguang_frame, hanguang_steps
    hanguang_frame.pier()
    hanguang_steps.build()
    hanguang_frame.clerestory()
else:
    tarn_pier.build()
    tarn_steps.build()
    clerestory()
manifest,objects=export_meshes('SM_',out,sharp_angle=.65)
assert set(objects)=={prefix+k for k in ('Steps','Pier','Light')}
for name,info in manifest.items():
    print('JC_TARN_SOURCE',name,info['triangles'],info['slots'],info['bounds'])
    assert 0<len(info['slots'])<=4

# Keep the three originals at the common local origin for re-export.
# Linked copies in a separate collection form the authoring preview.
preview=b.data.collections.new('Listening pool')
scene.collection.children.link(preview)
for name,n,y in [(prefix+'Pier',5,1745),(prefix+'Light',4,1800)]:
    seed=objects[name]
    for i in range(4):
        a=i*pi/2
        for j in range(n):
            x=756*(j-(n-1)/2)
            ob=seed.copy()
            preview.objects.link(ob)
            ob.location=(x*cos(a)-y*sin(a),-x*sin(a)-y*cos(a),0)
            ob.rotation_euler.z=-a
    seed.hide_set(True)
    seed.hide_render=True
for area in b.context.screen.areas:
    if area.type=='VIEW_3D':
        view=area.spaces.active
        view.shading.color_type='VERTEX'
        view.shading.show_cavity=True
        view.overlay.show_overlays=False
        view.clip_end=9000
        eye=Vector((975,632,585))
        target=Vector((0,-703,257))
        view.region_3d.view_distance=(target-eye).length
        view.region_3d.view_location=target
        view.region_3d.view_rotation=(target-eye).to_track_quat('-Z','Y')
b.context.preferences.filepaths.save_version=0
if '--publish' in sys.argv or '--draft' in sys.argv:
    b.ops.wm.save_as_mainfile(filepath=str(dest if '--publish' in sys.argv else out/(prefix+'.blend')),compress=True)

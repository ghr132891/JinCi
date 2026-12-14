"""Original fishpond guardian, four-way turning figure, plinth and ring telegraphs.
Blender -b --factory-startup --python-exit-code 1 -P Tools/ritual.py -- --preview
Blender -b --factory-startup --python-exit-code 1 -P Tools/ritual.py -- --publish
"""
from pathlib import Path
import sys
import bpy as b
from math import sin,cos,pi,tau,radians
from mathutils import Vector as V
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
from pilgrim_shapes import (scene, slots, rng, value, colour, ink, gilt, copper, jade, celadon, red, berry,
    cream, joint, add, loom, ell, band, tube, braid, circ, smooth, plaque, export_meshes)
out=root/'Saved/Ritual'
out.mkdir(exist_ok=True,parents=True)
patina,verdigris,cast,brass,slate,basalt,turquoise,solar,coral,stone=map(colour,
    '244846 497E71 765032 DB9851 434749 6B6E6B 56F4DD FFC555 F56635 B3A789'.split())
for name,metal,rough,glow in [('Inlay',.05,.38,.83),('Carving',.33,.51,0),('Stone',0,.82,0)]:
    mat=b.data.materials.new(name)
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    vc=nodes.new('ShaderNodeVertexColor')
    vc.layer_name='Col'
    vc.location=(-285,240)
    bs=nodes.get('Principled BSDF')
    mat.node_tree.links.new(vc.outputs['Color'],bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    if glow:
        mat.node_tree.links.new(vc.outputs['Color'],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=glow
    slots[name]=mat
def sweep(path,w,c,m='Bronze',n=8):
    smooth(path,w,c,m,n,4)
def diamond(x,y,z,d,w,h,c,m='Bronze'):
    add([(x-d,y,z),(x+d,y,z),(x,y-w,z),(x,y+w,z),(x,y,z-h),(x,y,z+h)],
        [(0,2,5),(0,5,3),(0,3,4),(0,4,2),(1,5,2),(1,3,5),(1,4,3),(1,2,4)],c,m)
def ring(rx,ry,z,w,c,m='Bronze',n=56):
    braid(0,0,z,rx,ry,w,c,m,n=n)
def studs(rx,ry,z,n,r,c,m='Bronze',phase=0):
    for i in range(n):
        a=(i+phase)*tau/n
        ell((rx*cos(a),ry*sin(a),z),(r,r,r),c,m,10,6)
def fret(rx,ry,z,h,n,w,c,m='Bronze'):
    pts=[]
    for i in range(n):
        for u,v in [(0,.22),(.16,.72),(.33,.72),(.33,-.31),(.64,-.31),(.64,.22),(.47,.22)]:
            a=tau*(i+u)/n
            pts.append((rx*cos(a),ry*sin(a),z+h*v))
        tube(pts,w,c,m,6)
        pts=[]
def mask(x,z,k,colour_eye,crest):
    # Relief brow, convex cheeks, inset eye wells, nostrils and scrolling whiskers.
    def p(a,b,h):return (x+k*a,k*b,z+k*h)
    def bead(a,b,h,r,c,m='Carving'):
        ell(p(a,b,h),tuple(v*k for v in r),c,m,18,10)
    def curl(pts,r,c,m='Bronze',n=8):
        sweep([p(*q) for q in pts], [v*k for v in r] if isinstance(r,list) else r*k,c,m,n)
    bead(-3,0,1,(9,23,19),patina)
    bead(-1,0,-7,(8,19.4,11.7),cast)
    for s in (-1,1):
        def paw(pts,r,c,m='Carving',n=8):
            curl([(a,s*y,h) for a,y,h in pts],r,c,m,n)
        # Ear with inlaid swept edge. The guardian has curled forehead horns,
        # the plinth figure has shorter, wide cheek flares.
        paw([(-4,13,8),(-7,21,14),(-9,29,20),(-10,31,23)],[4.5,6,3,.36],verdigris)
        paw([(-2,17,9),(-3,23,13),(-5,28,18),(-9,31,23)],[1.1,1.6,1,.2],gilt,'Bronze')
        if crest:
            paw([(-4,8,11),(-4,13,20),(-8,17,26),(-7,23,24),(-7,23,19),(-6,21,19)],
                [5.41,4.86,3.3,2.4,1.23,.18],brass,'Bronze')
            paw([(1,8,12),(1,13,20),(-4,17,26),(-4,23,24)],[1.28,1.2,.87,.1],gilt,'Bronze')
        bead(2,10*s,4,(4.85,8.53,8.41),verdigris)
        bead(6.35,10*s,4,(2.1,6.53,6.48),ink)
        circ(x+8*k,10*k*s,z+4*k,5.67*k,5.75*k,.83*k,copper,n=24)
        bead(8.5,10*s,4,(2.31,4.02,4.02),colour_eye,'Inlay')
        bead(10.71,9.66*s,4,(.71,1.41,2.82),ink,'Lacquer')
        bead(11.42,9.21*s,5.17,(.27,.63,.63),cream,'Inlay')
        paw([(8,1.7,6.8),(8,6.7,10.3),(6,12,13.4),(3,17,14),(-.5,21,11),(-1,20,7)],
            [1.75,3,3.5,2.75,2.44,.62],cast)
        paw([(10,1.7,7),(10.8,6.7,10.3),(9.2,12,13.4),(5.32,17,14),(2,21,11),(1,20,7)],
            [.75,.96,1.03,.85,.77,.15],gilt,'Bronze')
        bead(3,16*s,-5,(4.9,6.5,6.4),verdigris)
        paw([(6,5,-3),(9,10,-7.4),(8,16,-9),(6.5,21,-7.2),(6,19,-2.66),(7.75,16,-3.2),(8.6,17,-5.4)],
            [1.05,1.23,1.37,1.57,1.31,.97,.25],brass,'Bronze')
        for i in range(3):
            paw([(0,15,-5*i),(3,20,-3-5*i),(-1,26,-2-5*i),(-6,31-i,-5*i+2)],
                [1.47,2.79,1.59,.18],verdigris if i!=1 else copper)
        bead(8,3.7*s,-4,(4.13,4.94,3.62),brass,'Bronze')
        bead(11.8,3.7*s,-4.8,(.69,2.21,1.47),ink)
        paw([(5,12,-8),(7,12,-12),(5,13,-16.4)],[2.37,1.61,.11],gilt,'Bronze')
        paw([(6,4,-9),(10,9,-10),(12,14,-11.79),(10,21,-14),(7,28,-12),(6,31,-7.41)],
            [1.38,1.2,1.04,.81,.56,.17],gilt,'Bronze')
    curl([(7,0,-4),(8.47,0,1),(7.75,0,6),(3.5,0,13),(0,0,15)],
         [2.97,2.61,2.34,1.6,.83],copper)
    curl([(10.32,0,-4),(11.1,0,1),(10.2,0,5),(9.6,0,8)],
        [.68,.8,.72,.41],gilt)
    diamond(*p(5.4,0,13.8),1.76*k,3.8*k,4.8*k,colour_eye,'Inlay')
    bead(6,0,-10.33,(2.75,10.53,4.68),ink)
    curl([(6,-11,-10),(8,-6,-13.7),(9,0,-14.76),(8,6,-13.7),(6,11,-10)],
         [1,1.84,2.28,1.84,1],brass)
    for i in range(-2,3):
        bead(8.74,i*3.36,-8.81,(1.56,1.44,2.05),cream,'Bronze')
    for i in range(-2,3):
        curl([(4,i*3,-14),(6,i*3.4,-17),(4,i*4.71,-20+abs(i))],
             [1.74,1.73,.12],verdigris if i else brass)
def tassel(x,y,z,length,width,colour_t,amount):
    tube([(x,y,z),(x,y,z-4.5)],.92,cast,'Bronze')
    ell((x,y,z-4.8),(2.16,2.13,2.7),jade,'Lacquer',12,8)
    band(x,y,z-7.6,width,width,3.33,gilt,'Bronze',n=16)
    for i in range(amount):
        a=i*2.39996
        k=width*((i+1)/amount)**.5
        a1,d1=k*cos(a),k*sin(a)
        pts=[(x+.53*a1,y+.53*d1,z-8),(x+.97*a1,y+.97*d1,z-11),
             (x+1.1*a1,y+1.1*d1+1,z-length*.64),(x+1.46*a1-2,y+1.46*d1-2,z-length+rng.uniform(0,3.28))]
        tube(pts,[.42,.58,.69,.33],value(colour_t,rng.uniform(.76,1.17)) if i%6 else orange,n=5)
orange=colour('F08A4F')
joint('BellWarden',(0,0,0))
# Raised aureole with lit segments in the plane perpendicular to +X.
for r,w,c,m in [(48,1.47,gilt,'Bronze'),(46.02,.55,solar,'Inlay'),(43.28,.78,copper,'Bronze')]:
    circ(-17,0,12,r,r,w,c,m,n=96)
for i in range(16):
    a=i*tau/16
    if i%4==0:
        diamond(-16,46*cos(a),12+46*sin(a),1.61,4,4,solar,'Inlay')
    else:
        ell((-16,46*cos(a),12+46*sin(a)),(1.21,1.93,1.93),patina,'Carving',12,6)
        ell((-14.91,46*cos(a),12+46*sin(a)),(.62,1.18,1.18),gilt,'Bronze',9,5)
    seg=[(-16,43.3*cos(a+t*.017),12+43.3*sin(a+t*.017)) for t in range(-8,9)]
    tube(seg,.55,solar,'Inlay',6)
# Flared bell wall, scalloped lip, sounding plate and raised bosses.
loom([(-32,27,32),(-26,26.5,31),(-15,24,28),(-3,22.6,27),(14,20,25),(28,18,23),(36,15,21),(40,12,17),(41,7,9)],patina,'Carving',64,flutes=.01)
for rx,ry,z,r,c in [(26.65,31.93,-32,2.45,brass),(26.9,31,-28,1.21,gilt),(24.65,29,-19,1.54,copper),
                    (20.5,25.7,19,1.12,brass),(18.33,23.32,28,.74,copper),(15,21,35.6,1.67,gilt),
                    (12.1,17.1,40,1.29,copper)]:ring(rx,ry,z,r,c)
fret(26.85,30.8,-24,5.29,24,.57,brass)
studs(18.8,24.06,23.67,16,2.43,copper)
studs(16.86,22.42,31.77,14,1.82,brass,phase=.5)
for s in (-1,1):
    sweep([(0,6*s,39),(-2,14*s,46),(-1,14*s,51),(0,9*s,53),(.51,7*s,49),(2,10*s,48)],
          [4.52,3.67,2.96,2.26,1.58,.44],copper)
    ring_path=[(-6,33*s,-13),(-5,38*s,-18),(-4,33*s,-23),(-3,29*s,-18),(-6,33*s,-13)]
    tube(ring_path,1.11,gilt,'Bronze',8,True)
    tassel(-4,33*s,-21,29,2.65,red,17)
    sweep([(-5,24*s,7),(-4,34*s,3),(-1,38*s,-6),(-4,34*s,-13),(-6,30*s,-14)],
          [4.67,4.45,3.9,3.6,1.53],verdigris,'Carving')
mask(18,2,1.02,coral,True)
for r,z,c in [(8,43,patina),(6,46,brass),(4.6,50,cast),(4.6,54,gilt)]:
    band(0,0,z,r,r,4,c,'Bronze',n=24)
circ(0,0,64,8.41,9.19,1.63,gilt)
ell((0,0,64),(3.41,3.54,3.54),coral,'Inlay')
ell((0,0,-32),(11,11,8),cast,'Carving')
tassel(0,0,-39,36,3.5,red,34)
for s in (-1,1):tassel(-2,s*17,-32,25,2.28,verdigris,14)
# Cast-in back motif: concentric arcs and three water strokes.
ell((-22,0,1),(2.85,16,16),ink,'Carving')
plaque(-24,0,1,13.17,-1)
joint('BeastHead',(0,0,0))
loom([(0,39,39),(3,42.37,42.37),(7.4,41.4,41.4),(10,38,38),(12,33,33),(18,27,27),
      (24,25,25)],patina,'Carving',48)
for r,z,w,c in [(40.9,2,1.42,copper),(41.34,7.6,1,gilt),(33.6,12.96,1.13,brass),(24.8,22,1.3,copper)]:
    ring(r,r,z,w,c)
studs(39.37,39.37,9.3,28,1.34,brass)
ell((1,0,33),(26.5,26.14,22),patina,'Carving',32,18)
mask(24.5,35,1.09,turquoise,False)
for s in (-1,1):
    sweep([(-11,8*s,47),(-17,16*s,52),(-19,21*s,46),(-17,26*s,39),(-8,30*s,38),(-4,26*s,43),(-8,23*s,45)],
          [6.77,5.56,5.18,4.68,3.61,2.44,.72],copper)
    for i in range(4):
        u=i*5.65
        sweep([(-3,(9+u)*s,45-i*3),(-13,(12+u)*s,40-i*3),(-19,(13+u)*s,25-i*2),(-12,(13+u)*s,17-i*1.25)],
              [3.3,4.61,4.13,1],brass if i%2 else verdigris,'Carving')
# Raised compass needle. Shaft is in local +X, visible from both ground and overhead.
for x in (-23,18):
    loom([(45,6.23,7,x),(57,4.92,5.1,x),(61.1,5.6,6.1,x)],brass,'Bronze',14)
def arrow(s,z,h,c,m):
    xy=[(-32,-5),(8,-5),(3,-16),(39,0),(3,16),(8,5),(-32,5),(-25,0)]
    n=len(xy)
    pts=[(a*s,d*s,Z) for Z in (z,z+h) for a,d in xy]
    faces=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))]
    add(pts,faces,c,m)
arrow(1.06,59,6,copper,'Bronze')
arrow(1,65,1.75,gilt,'Bronze')
arrow(.88,66.75,1,turquoise,'Inlay')
for i in (-1,1):
    tube([(-20,3.2*i,68.11),(8,3.2*i,68.11),(32.5,0,68.11)],.5,cream,'Inlay',5)
joint('SealPlinth',(0,0,0))
loom([(0,42.6,42.6),(5,42.6,42.6),(7.3,40,40),(11,39.7,39.7),(17,32,32),(18,32,32),
      (20,29.6,29.6),(23,30.4,30.4),(28,28,28),(74,28,28),(80,32.65,32.65),
      (86,36,36),(90,39,39),(93,42.35,42.35),(98,42.35,42.35),(102,39.5,39.5)],basalt,'Stone',12)
for r,z,h,c,m in [(40.67,9,3,slate,'Stone'),(34,16.55,3.55,patina,'Carving'),(30.8,24.46,6.46,cast,'Carving'),
               (28.12,50.66,48.5,patina,'Carving'),(31.55,76.4,4.72,cast,'Carving'),
               (35.1,83.4,5.6,patina,'Carving'),(42.55,95.25,4.51,brass,'Bronze')]:
    band(0,0,z,r,r,h,c,m,n=12)
for z,r,c in [(15,34.53,copper),(18.1,33.4,gilt),(21.7,30.86,copper),(27.56,30.73,brass),(74.7,30.82,gilt),
              (78.51,32.67,copper),(85.63,36.12,brass),(92,42,cast),(98.16,42.53,cast)]:
    ring(r,r,z,.87,c,'Bronze',24)
studs(42.45,42.45,95,24,1.17,gilt)
fret(35.64,35.64,82.4,3.71,20,.62,copper)
for i in range(12):
    a=i*tau/12
    def radial(u,v,h):
        return (u*cos(a)-v*sin(a),u*sin(a)+v*cos(a),h)
    tube([radial(u,0,h) for u,h in [(28.4,26),(28.5,32),(28.55,69),(29.3,75)]],[2.84,2,2,2.84],cast,'Carving',7)
    tube([radial(30.51,0,h) for h in [28,74]],.54,brass,'Bronze',6)
    if i%3:
        a+=pi/12
        tube([radial(27.88,v,z) for v,z in [(-4,39),(0,34),(4,39),(0,65),(-4,39)]],.74,verdigris,'Carving',6,True)
        ell(radial(28,0,40),(1.64,1.64,1.61),copper,'Bronze',10,5)
for i in range(4):
    a=i*pi/2
    for r,h,m,c in [(10.74,.84,'Bronze',copper),(9.1,.47,'Bronze',brass)]:
        tube([radial(30.73,r*cos(j*tau/32),51+r*sin(j*tau/32)) for j in range(33)],h,c,m,6,True)
    for j in (-2,0,2):
        tube([radial(30.89,q*.87,51+j*1.6+1.25*sin(q*.5)) for q in range(-8,9)],.54,jade,'Lacquer',6)
    for j in (-1,1):
        ell(radial(30.51,0,51+14.88*j),(1.52,1.52,1.87),gilt,'Bronze',11,6)
ring(36.75,36.75,101.32,.62,gilt)

for name,c in [('Halo',solar),('Tide',turquoise)]:
    joint(name,(0,0,0))
    ring(100,100,0,1.02,c,'Inlay',128)
    for k in range(8):
        p=[(96*cos(a),96*sin(a),0) for a in [(k+.11+.78*i/14)*tau/8 for i in range(15)]]
        tube(p,.58,c,'Inlay',5)
        a=k*tau/8
        tube([(x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),0) for x,y in [(97,-3),(91,0),(97,3)]],.74,c,'Inlay',6)
manifest,objects=export_meshes('SM_',out)
assert len(manifest)==5
for name,item in manifest.items():print('RITUAL_MESH',name,item['triangles'],item['bounds'])
objects['SealPlinth'].location=(0,-85,0)
objects['BeastHead'].location=(0,-85,102)
objects['BellWarden'].location=(0,85,96)
objects['Halo'].location=(0,-106,0)
objects['Tide'].location=(0,106,0)
scene.world=b.data.worlds.new('Daylight')
scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.18,.22,.29,1)
for pt,energy,rgb in [((165,120,240),5.1,(1,.81,.63)),((115,-185,70),2.1,(.65,.89,1)),((-115,-80,47),2.4,(1,.68,.44))]:
    b.ops.object.light_add(type='SUN',location=pt)
    light=b.context.object
    light.rotation_euler=(-V(pt)).to_track_quat('-Z','Y').to_euler()
    light.data.energy=energy
    light.data.color=rgb
    light.data.angle=radians(15)
b.ops.object.camera_add(location=(520,135,239))
cam=scene.camera=b.context.object
cam.rotation_euler=(V((0,0,68))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO'
cam.data.ortho_scale=417
cam.data.clip_end=9000
scene.render.resolution_x=1512
scene.render.resolution_y=900
scene.cycles.samples=9
scene.cycles.max_bounces=3
scene.render.filepath='//Ritual.png'
b.ops.object.select_all(action='DESELECT')
for scr in b.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active
            v.shading.color_type='VERTEX'
            v.shading.show_cavity=True
            v.overlay.show_overlays=False
            v.region_3d.view_distance=383
            v.region_3d.view_location=(0,0,68)
            v.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
if '--publish' in sys.argv:
    dest=root/'Art/JinCi_Ritual.blend'
    assert not dest.exists(),'Preserve existing artist edits. Use a fresh target.'
    b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
if '--preview' in sys.argv:
    scene.render.filepath=str(out/'Ritual.png')
    b.ops.render.render(write_still=True)

"""Shen Ting's black-scale rain mantle. Authored in Unreal rest-space centimetres.
Blender -b --factory-startup --python-exit-code 1 -P Tools/cloak.py -- --preview --check
Use --publish only for the initial source file.
"""
from pathlib import Path
import sys,json
from math import sin,cos,tau,pi,radians
from collections import Counter
import bpy as b
import bmesh
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
from pilgrim_shapes import (scene, colour, value, gilt, copper, jade, celadon, red, berry, rng,
    joint, add, solid, ell, tube, circ, smooth, parts, export_meshes)
out=root/'Saved/Cloak'
out.mkdir(exist_ok=True,parents=True)
tar,sea,pearl,silt,pine,kelp,night,reed,moss,brass=map(colour,
    '0A141C 27545B 6FA79A 142C35 123D3E 356464 101E28 467A73 375C50 BD854B'.split())

# Longitudinal pattern pieces around the left shoulder streamers. Negative X is back.
# Each rail sample gives drop from the clasp, depth, left and right selvages.
rails=[(0,16.2,1,12.4),(5,18.7,1,14.5),(12,21.5,.6,15.5),(17,22.5,-1,16),
       (27,24.4,-3.4,16.4),(39,26.4,-7.9,18.5),(51,30.1,-13.3,20.5),
       (63,33.8,-18.4,22),(83,38.6,-21,23)]
def skin(u,d,lift=0):
    k=next(i for i in range(1,len(rails)) if d<=rails[i][0])
    a,h=rails[k-1],rails[k]
    t=(d-a[0])/(h[0]-a[0])
    dep,lo,hi=[v*(1-t)+w*t for v,w in zip(a[1:],h[1:])]
    f=2*u-1
    x=-dep-lift+(1.62+d*.03)*f*f-2.12*max(0,-f)*max(0,min(1,(18-d)/5))-.19*sin(25*u+d*.05)
    z=51-d+f*f*(1.17+.047*d)+max(0,d-52)*.21*f
    return (x,lo+(hi-lo)*u,z)
def along(u,start,end,r,c,off=0,m='Silk',n=6):
    count=10
    tube([skin(u,start+(end-start)*i/count,off) for i in range(count+1)],r,c,m,n)
def across(d,r,c,off=0,m='Silk',sag=0):
    tube([skin(i/16,d+sag*sin(pi*i/16),off) for i in range(17)],r,c,m,6)
def backing(start,end,drop):
    # Folded double-faced silk backing, twisted selvage strands and narrow bronze staples.
    rings=[]
    for i in range(11):
        d=start+(end-start)*i/10
        rings.append([skin(j/16,d,off+drop) for off,js in [(0,range(17)),(-.45,range(16,-1,-1))] for j in js])
    solid(rings,lambda i:night if i%34<17 else tar,'Silk')
    for sign in [-1,1]:
        u=0 if sign<0 else 1
        along(u,start,end,.5,silt,drop)
        for phase,c in [(0,reed),(pi,kelp)]:
            path=[]
            for j in range(42):
                a=j*.87+phase
                x,y,z=skin(u,start+(end-start)*j/41,drop+.4*cos(a))
                path.append((x,y+.42*sin(a),z))
            tube(path,.21,c,'Silk',5)
        for frac in [.16,.76]:
            d=start+frac*(end-start)
            along(u,d-.44,d+.44,.73,brass,drop,'Bronze',8)
            along(u,d-.12,d+.12,.75,gilt,drop,'Bronze',8)

def row(d,n,index,l=8.5,off=0):
    # Overlapping lacquered scales with a convex spine, rounded point, and a hand-coloured lip.
    for i in range(n):
        u=(i+.5)/n
        w=.56/n
        depth=d+.55*sin(i*1.98+index*1.8)
        length=l*rng.uniform(.94,1.05)
        tint=value([silt,pine,night,silt,sea][(index+3*i)%5],rng.uniform(.75,1.15))
        rim=kelp if (index+i)%4 else reed
        ornate=(index in (1,5,9) and i%2==0)
        def p(f,v,r):
            return skin(u+f*w,depth+v*length,off+.26+1.35*v+r)
        rings=[]
        for v,sw in [(0,.76),(.52,1),(.75,.91),(.92,.55),(1,.09)]:
            rings.append([p(f*sw,v,h*sw) for f,h in
                [(-1,0),(-.61,.41),(0,.68),(.61,.41),(1,0),(.62,-.26),(0,-.38),(-.62,-.26)]])
        solid(rings,lambda j: (value(tint,1.36 if j%8 in (1,2) else .94) if j<24 else
                                (rim if 24<=j<28 else tar)),'Lacquer')
        if ornate:
            tube([p(f,v,h) for f,v,h in [(-.8,.76,.19),(-.51,.89,.33),(0,.97,.24),(.51,.89,.33),(.8,.76,.19)]],
                 .099,brass,'Bronze',5)
            ell(p(0,.74,.59),(.19,.24,.36),gilt,'Bronze',7,4)
        elif i%3==index%3:
            tube([p(0,.45,.69),p(0,.69,.66),p(0,.85,.5)],[.04,.12,.03],kelp,'Lacquer',5)

joint('Yoke',(-13,6,51))
backing(0,20,.65)
for i in range(3):row(.3+5.6*i,4+i%2,i,9,.95)
# The shoulder rope hooks around the existing short cape without covering the red knot.
for shift in [-1,1]:
    path=[(-18.7,5+shift*2,46),(-17.6,6+shift*2,50.2),(-15.5,8+shift*1.4,52.8),
          (-11.1,13+shift*.91,53.3),(-9.4,14.1+shift*.86,53.4),(-7.4,13+shift*.85,53.2)]
    smooth(path,1.04,silt)
    smooth([(x-.62,y+.46*shift,z+.57) for x,y,z in path],.37,reed)
    smooth([(x-.6,y,z+.79) for x,y,z in path],.18,brass,'Bronze')
ell((-11.6,13.52,53.74),(1.51,1.86,1.61),brass,'Bronze',12,7)
ell((-12.36,14.28,54.42),(.99,1.2,1.26),pine,'Lacquer',12,7)
across(.93,.78,sea,1.87)
across(1.55,.32,brass,2.07)
for sign in [-1,1]:
    side=.5+.49*sign
    smooth([skin(u,d,o) for u,d,o in [(side,2,1.4),(.5+.39*sign,6,2.5),(.5+.32*sign,11,3),
           (.5+.22*sign,15,2.8),(.5,18,3.1)]],.49,night)
    smooth([skin(u,d,o) for u,d,o in [(side,2,1.8),(.5+.39*sign,6,2.95),(.5+.32*sign,11,3.4),
           (.5+.22*sign,15,3.2),(.5,18,3.5)]],.21,brass,'Bronze')
# Polished river-stone buckle suspended in an openwork brass water loop.
def gem(u,v,lift=0):return (-23.8+.385*v-lift,6.85+u,41+v)
ell(gem(0,0,-1.28),(1.9,4.21,4.71),tar,'Lacquer')
for w,h,c,r,off in [(4.44,5.08,brass,.48,.48),(4.06,4.68,gilt,.2,.86),(3.39,3.8,kelp,.33,.8)]:
    tube([gem(w*cos(tau*i/32),h*sin(tau*i/32),off) for i in range(33)],r,c,'Bronze',7,True)
for s in [-1,1]:
    smooth([gem(s*y,z,1.2) for y,z in [(0,3.25),(1.42,.88),(2.02,-.88),(1.29,-2.29),(0,-2.62)]],.27,gilt,'Bronze')
    for z in [-2.4,2.4]:
        ell(gem(s*3.64,z,1),(.51,.44,.49),gilt,'Bronze',8,5)
ell(gem(0,-.7,1.34),(.92,1.35,1.62),jade,'Lacquer',14,9)
ell(gem(-.43,-.48,2.19),(.09,.23,.39),celadon,'Lacquer',9,5)
ell(gem(0,-5.2,1),(.7,.72,.76),red,'Silk',10,6)

joint('Mantle',(-21,6,34),'Yoke')
backing(16.1,42,.07)
for i in range(4):row(17+i*5.92,5+i,3+i,9.3,.36)
joint('Fringe',(-26,6,12),'Mantle')
backing(38.3,67,-.54)
for i in range(4):row(39.4+i*6.2,7+i%2,i+7,9.45 if i<3 else 7.7,-.24)
for d,r,c,m in [(65,.6,silt,'Silk'),(65.8,.38,kelp,'Silk'),(66.49,.21,brass,'Bronze'),(67.1,.57,night,'Silk')]:
    across(d,r,c,1.73,m,.31)
# Bundles of dyed reed, tipped with lacquer. Keep irregular lengths rather than a straight hem.
for i in range(17):
    u=(i+.5)/17
    length=rng.uniform(6.4,9.7)+3*sin(pi*u)
    for k in range(-1,2):
        w=u+k*.014
        e=length+rng.uniform(-1,1)
        tube([skin(w,67,1),skin(w,70,.7),skin(w-.007,67+.77*e,1.22),skin(w+.007,67+e,1.6)],
             [.36,.49,.37,.095],value([sea,night,kelp][(i+k)%3],.82),'Silk',5)
    along(u,67,68.4,.92,silt,.92)
    along(u,68.3,68.75,.85,brass if i%2==0 else reed,.92,'Bronze')
manifest,objects=export_meshes('SM_',out)
print('JC_CLOAK_TRIS',sum(item['triangles'] for item in manifest.values()))

rig_file=root/'Art/JinCi_PilgrimRig.blend'
def fit(link):
    with b.data.libraries.load(str(rig_file),link=link,relative=True) as (src,dst):
        dst.objects=['Armature','SK_ShenTing']
        if not link:dst.actions=[name for name in src.actions if name.startswith('A_ST_')]
    rig,body=dst.objects
    for obj in [rig,body]:scene.collection.objects.link(obj)
    shoulder=objects['Yoke']
    shoulder.parent=rig
    shoulder.parent_type='BONE'
    shoulder.parent_bone='Spine'
    bone=rig.data.bones['Spine']
    shoulder.matrix_parent_inverse=(rig.matrix_world @ bone.matrix_local @ M.Translation((0,bone.length,0))).inverted()
    scene.frame_set(1)
    return rig,body
scene.world=b.data.worlds.new('Mist')
scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.065,.108,.139,1)
for pt,power,rgb in [((-165,117,230),5.2,(1,.86,.68)),((-90,-180,75),2.3,(.54,.81,1)),((110,-70,65),5,(.89,.58,.3))]:
    b.ops.object.light_add(type='SUN',location=pt)
    light=b.context.object
    light.rotation_euler=(-V(pt)).to_track_quat('-Z','Y').to_euler()
    light.data.energy=power
    light.data.color=rgb
    light.data.angle=radians(15)
b.ops.object.camera_add()
cam=scene.camera=b.context.object
cam.data.type='ORTHO'
cam.data.clip_end=2000
def view(target,offset,span):
    cam.location=V(target)+V(offset)
    cam.rotation_euler=(V(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=span
view((-9,0,19),(-345,-115,62),144)
scene.render.resolution_x=720
scene.render.resolution_y=970
scene.render.fps=60
scene.frame_end=181
scene.cycles.samples=4
scene.cycles.max_bounces=3
scene.render.filepath='//Cloak.png'
b.ops.object.select_all(action='DESELECT')
for scr in b.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active
            v.shading.color_type='VERTEX'
            v.shading.show_cavity=True
            v.overlay.show_overlays=False
            v.region_3d.view_distance=153
            v.region_3d.view_location=(-9,0,17)
            v.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
if '--publish' in sys.argv:
    dest=root/'Art/JinCi_Cloak.blend'
    assert not dest.exists(),'Preserve existing artist edits. Build in a fresh target.'
    assert not any(k in sys.argv for k in ('--preview','--check','--all'))
    fit(True)
    b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    b.ops.wm.open_mainfile(filepath=str(dest))
    assert b.data.objects.get('SM_Yoke').parent.name=='Armature'
    assert b.data.objects.get('SK_ShenTing')
    print('JC_CLOAK_SOURCE_OK',str(dest))
    sys.exit(0)
rig,body=fit(False)
def pose(tag,frame):
    clip=b.data.actions['A_ST_'+tag]
    if rig.animation_data.action!=clip:rig.animation_data.action=clip
    scene.frame_set(frame+1)
    t=frame/(clip.frame_range[1]-1)
    wind={'Walk':.33,'Run':1,'Dodge':sin(pi*t),'Jump':sin(pi*t)}.get(tag,0)
    recoil=max(0,min(1,t/.13,(1-t)/.6)) if tag=='Hurt' else 0
    objects['Mantle'].rotation_euler.y=radians(2+wind*10+recoil*16)
    objects['Fringe'].rotation_euler.y=radians(2+wind*8+recoil*8+1.6*sin(t*tau))
    b.context.view_layer.update()
    spine=rig.pose.bones['Spine']
    expected=spine.matrix @ spine.bone.matrix_local.inverted() @ V((-13,-6,51))
    assert (expected-objects['Yoke'].matrix_world.translation).length<.005
if '--preview' in sys.argv:
    for name,tag,frame,focus,offset,span in [
            ('Rear','Idle',0,(-9,0,19),(-345,-39,68),139),
            ('Run','Run',0,(-15,0,7),(-207,-287,47),188),
            ('Jump','Jump',29,(-15,0,4),(-244,183,76),197)]:
        pose(tag,frame)
        view(focus,offset,span)
        scene.render.filepath=str(out/(name+'.png'))
        b.ops.render.render(write_still=True)
if '--check' in sys.argv or '--all' in sys.argv:
    audit={}
    # Source body topology is unchanged by the armature deform modifier.
    labels=[]
    names=[g.name for g in body.vertex_groups]
    for v in body.data.vertices:
        weights=[(g.weight,names[g.group]) for g in v.groups]
        labels.append(max(weights)[1])
    faces=[labels[p.vertices[0]] for p in body.data.polygons]
    for tag in ['Idle','Walk','Run','Jump','Dodge','Seal','Echo','Hurt','Drink']:
        last=int(b.data.actions['A_ST_'+tag].frame_range[1])-1
        frames=range(last+1) if '--all' in sys.argv else sorted({round(last*i/6) for i in range(7)})
        report={}
        all_hits=Counter()
        for frame in frames:
            pose(tag,frame)
            tree=BVHTree.FromObject(body,b.context.evaluated_depsgraph_get())
            hits=Counter()
            for name,obj in objects.items():
                geo=obj.data.copy()
                geo.transform(obj.matrix_world)
                bm=bmesh.new()
                bm.from_mesh(geo)
                part=BVHTree.FromBMesh(bm)
                contact=part.overlap(tree)
                bm.free()
                b.data.meshes.remove(geo)
                for j,i in contact:
                    hits[name+'-'+faces[i]]+=1
            all_hits.update(hits)
            report[frame]=dict(hits)
        audit[tag]=report
        print('JC_CLOAK_FIT',tag,len(frames),dict(all_hits),flush=True)
    (out/'fit.json').write_text(json.dumps(audit,indent=2))
    # Only the cord anchored inside the collar may meet the original body.
    baseline=audit['Idle'][0]
    assert set(baseline)=={'Yoke-Spine'}
    assert all(counts==baseline for report in audit.values() for counts in report.values())

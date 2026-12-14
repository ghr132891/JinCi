"""Blender 5.2. Build the Spring Envoy deformation rig from our original mesh file.

Run Blender -b --factory-startup --python-exit-code 1 -P Tools/pilgrim_rig.py -- --publish
Skip --publish for a throwaway FBX and weight audit in Saved/Rig/.
"""
from pathlib import Path
import sys, json
import bpy as b
from mathutils import Vector, Matrix
from math import sin, cos, pi, radians

root = Path(__file__).resolve().parents[1]
out = root/'Saved/Rig'
out.mkdir(parents=True,exist_ok=True)
target = root/'Art/JinCi_PilgrimRig.blend'
if '--publish' in sys.argv:
    assert not target.exists(), 'Existing artist file preserved. Build in a clean target.'
b.ops.wm.open_mainfile(filepath=str(root/'Art/JinCi_Pilgrim.blend'))
sc = b.context.scene
assert abs(sc.unit_settings.scale_length-.01)<1e-7
parts = {o.name.removeprefix('SM_Pilgrim_'):o for o in sc.objects if o.type=='MESH'}
assert len(parts)==14
for o in parts.values():
    o.rotation_euler = (0,0,0)
b.context.view_layer.update()
world = {n:o.matrix_world.copy() for n,o in parts.items()}
for name,o in parts.items():
    o.parent = None
    o.data.transform(world[name])
    o.matrix_world = Matrix.Identity(4)

# Rig coordinates in cm, +X forward, +Y left in Blender. The FBX reader
# reflects the Y coordinates to Unreal. Bone axes follow anatomical segments.
joints = {}
def bone(name, parent, start, end):
    if start is None:
        start = tuple(world[name].translation)
    if isinstance(end,str):
        end = tuple(world[end].translation)
    joints[name] = parent,start,end

bone('Root',None,(0,0,-90),(0,0,-75))
bone('Waist','Root',None,'Chest')
bone('Chest','Waist',None,(0,0,35))
bone('Spine','Chest',(0,0,35),(0,0,56))
bone('Neck','Spine',(0,0,56),'Head')
bone('Head','Neck',None,(0,0,82))
bone('Scarf','Spine',None,(-19,13,38))
bone('Ribbon','Scarf',(-19,13,38),(-27,20,18))
bone('Hem','Ribbon',(-27,20,18),(-30,27,-6))
for side,sgn in (('L',1),('R',-1)):
    bone('Thigh'+side,'Waist',None,'Shin'+side)
    bone('Shin'+side,'Thigh'+side,None,'Foot'+side)
    bone('Foot'+side,'Shin'+side,None,(15,10*sgn,-86))
    bone('Arm'+side,'Spine',None,'Forearm'+side)
    bone('Forearm'+side,'Arm'+side,None,(0,22*sgn,-5))
    bone('Hand'+side,'Forearm'+side,(0,22*sgn,-5),(0,22*sgn,-17))

arm = b.data.armatures.new('SpringEnvoy')
rig = b.data.objects.new('Armature',arm)
sc.collection.objects.link(rig)
b.ops.object.select_all(action='DESELECT')
rig.select_set(True)
b.context.view_layer.objects.active = rig
b.ops.object.mode_set(mode='EDIT')
for n,(parent,head,tail) in joints.items():
    joint = arm.edit_bones.new(n)
    joint.head,joint.tail = head,tail
    if parent:
        joint.parent = arm.edit_bones[parent]
        joint.use_connect = (joint.parent.tail-joint.head).length<.0001
b.ops.object.mode_set(mode='OBJECT')
arm.display_type = 'OCTAHEDRAL'
rig.show_in_front = True

def blend(start,end,t):
    u = min(max((t-start)/(end-start),0.),1.)
    return u*u*(3-2*u)

# Ease the tunic onto the belt, split coat panels onto the thighs, and wrap
# the flexible layers of each sleeve/boot across its anatomical joint.
def pair(a,b0,t):
    if t < .004: return [(a,1.)]
    if t > .996: return [(b0,1.)]
    return [(a,1-t),(b0,t)]

def skin(part,pos):
    x,y,z = pos
    suffix = part[-1]
    if part=='Chest':
        if z<22: return pair('Waist','Chest',blend(10,21,z))
        return pair('Chest','Spine',blend(22,43,z))
    if part=='Head':
        if z<56: return pair('Spine','Neck',blend(51,56,z))
        return pair('Neck','Head',blend(56,61,z))
    if part=='Scarf':
        if z>47: return pair('Spine','Scarf',blend(54,47,z))
        if z>28: return pair('Scarf','Ribbon',blend(46,29,z))
        return pair('Ribbon','Hem',blend(26,10,z))
    if part=='Waist' and z<4 and abs(y)<11 and abs(x)>11:
        return pair(part,'ThighL' if y>0 else 'ThighR',
                    .53*blend(4,-17,z)*blend(0,8,abs(y)))
    if part.startswith('Thigh'):
        if z>-14: return pair('Waist',part,blend(5,-14,z))
        return pair(part,'Shin'+suffix,.65*blend(-37,-48,z))
    if part.startswith('Shin'):
        if z>-50: return pair(part,'Thigh'+suffix,.58*blend(-50,-41,z))
        return pair(part,'Foot'+suffix,.51*blend(-75,-81,z))
    if part.startswith('Foot'):
        return pair(part,'Shin'+suffix,.51*blend(-83,-76,z))
    if part.startswith('Arm'):
        if z>44: return pair(part,'Spine',.61*blend(44,56,z))
        return pair(part,'Forearm'+suffix,.49*blend(28,21,z))
    if part.startswith('Forearm'):
        if z>14: return pair(part,'Arm'+suffix,.58*blend(15,23,z))
        return pair(part,'Hand'+suffix,blend(-3,-8,z))
    return [(part,1.)]

b.ops.object.select_all(action='DESELECT')
for name,o in parts.items():
    o.select_set(True)
    groups = {n:o.vertex_groups.new(name=n) for n in joints}
    for v in o.data.vertices:
        for n,w in skin(name,v.co):
            groups[n].add([v.index],w,'REPLACE')
b.context.view_layer.objects.active = parts['Waist']
b.ops.object.join()
mesh = b.context.object
mesh.name = 'SK_ShenTing'
mesh.data.name = mesh.name
modifier = mesh.modifiers.new('SpringEnvoy','ARMATURE')
modifier.object = rig
mesh.parent = rig
rig.select_set(True)
b.context.view_layer.objects.active = rig
b.context.view_layer.update()
assert len(mesh.data.materials)==4 and mesh.data.color_attributes.get('Col') and mesh.data.uv_layers.active
assert len(mesh.data.loop_triangles)==91924
assert all(abs(sum(g.weight for g in v.groups)-1.)<.00001 for v in mesh.data.vertices)
deforming = sum(len(v.groups)>1 for v in mesh.data.vertices)
assert deforming>2000
print('JC_RIG_SKIN',len(mesh.data.vertices),deforming,len(arm.bones),len(mesh.data.loop_triangles))
(out/'bind.json').write_text(json.dumps({n:[parent,[x,-y,z]] for n,(parent,(x,y,z),_) in joints.items()},indent=2))

def export(name, animate):
    b.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,
        object_types={'MESH','ARMATURE'} if not animate else {'ARMATURE'},
        axis_forward='-Y',axis_up='Z',colors_type='LINEAR',mesh_smooth_type='FACE',
        use_triangles=True,add_leaf_bones=False,armature_nodetype='NULL',
        bake_anim=animate,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,
        bake_anim_step=1,bake_anim_simplify_factor=0.)
export(mesh.name,False)

# Animation curves, keyed at 60 Hz. The character component supplies all root
# motion. Horizontal foot displacement during stance matches world travel.
from math import acos, atan2, degrees
from mathutils import Quaternion
sc.render.fps = 60
sc.render.fps_base = 1
sc.frame_start = 1
clips = {'Idle':180,'Walk':42,'Run':26,'Jump':60,'Dodge':22,'Seal':25,'Echo':30,'Hurt':15,'Drink':48}
axes = {n:arm.bones[n].matrix_local.to_quaternion() for n in joints}
def pose(n,pitch=0.,yaw=0.,roll=0.,offset=(0,0,0)):
    # Convert forward pitch and twist into the local frame of each deform bone.
    rot = (Quaternion((0,0,1),-radians(yaw)) @ Quaternion((0,1,0),-radians(pitch))
           @ Quaternion((1,0,0),radians(roll)))
    p = rig.pose.bones[n]
    p.rotation_mode='QUATERNION'
    p.rotation_quaternion=axes[n].inverted() @ rot @ axes[n]
    p.location=axes[n].inverted() @ Vector(offset)

def rest_angles(phase,kind):
    stride = kind in ('Walk','Run')
    run = kind=='Run'
    theta = phase*2*pi
    sway = cos(theta) if stride else 0.
    flow = sin(theta) if stride else 0.
    breathe = sin(theta) if kind=='Idle' else 0.
    weight = max(0.,sin(pi*phase))
    jump = weight if kind=='Jump' else 0.
    dodge = weight if kind=='Dodge' else 0.
    seal = blend(0,.33,phase)*blend(.97,.43,phase) if kind=='Seal' else 0.
    echo = blend(0,.16,phase)*blend(.98,.53,phase) if kind=='Echo' else 0.
    hurt = blend(0,.21,phase)*blend(1,.25,phase) if kind=='Hurt' else 0.
    sip = blend(0,.33,phase)*blend(.99,.68,phase) if kind=='Drink' else 0.
    bob = -1.6+.27*breathe
    if stride:
        bob = (-2.4-5.7*cos(2*theta-2.7)) if run else (-5.5-3.5*cos(2*theta+.09))
    lean = -9*run-2*stride-32*dodge-9*jump+18*hurt-11*seal-5*echo+2*sip+1.15*breathe
    twist = 9*sway-30*seal+20*echo+5*hurt
    bend = dodge*33 + 9*echo+8*hurt+11*seal
    bob -= 81*(1-cos(radians(bend)))
    pose('Root')
    pose('Waist',0,-6*sway-5*seal,1.8*flow,(0,1.5*flow,bob))
    pose('Chest',lean*.62,twist*.35,flow*2.4-12*dodge)
    pose('Spine',lean*.38,twist*.65,-1.45*flow)
    pose('Neck',-lean*.35+8*sip,-twist*.3)
    pose('Head',-lean*.48+12*sip,-twist*.47,1.3*breathe)
    trail = 11*stride+19*run+21*dodge+26*jump+8*seal+11*hurt
    pose('Scarf',-trail*.54+1.5*breathe,4*flow)
    pose('Ribbon',-trail*.4+4*flow+2*breathe,4*sway,2.1*flow)
    pose('Hem',-trail*.19-5*sway+3*breathe,-7*flow,3*breathe+2.5*sway)
    for side,s in [('L',-1),('R',1)]:
        cycle = (phase + (0 if s==1 else .5))%1
        foot_x, foot_z, ankle = 0.,0.,0.
        if stride:
            contact,step = (.295,258) if run else (.49,168)
            if cycle<contact:
                foot_x = (contact*.5-cycle)*step
            else:
                u = (cycle-contact)/(1-contact)
                foot_x = -.5*step*contact*cos(pi*u)
                foot_z = (34 if run else 12)*sin(pi*u)**1.25
                ankle = -(32 if run else 14)*sin(2*pi*u)*sin(pi*u)
        if jump:
            foot_x = (28*s-2)*jump
            foot_z = (32+11*s)*jump
            ankle = -22*jump
        rise = 81 + bob - foot_z
        knee = -acos(min(1,max(-1,(foot_x**2+rise**2-43**2-38**2)/(2*43*38))))
        hip = atan2(foot_x,rise)-atan2(38*sin(knee),43+38*cos(knee))
        hip,knee = degrees(hip),degrees(knee)
        pose('Thigh'+side,hip,0,-s*(1+13*dodge+5*echo+7*seal))
        pose('Shin'+side,knee)
        pose('Foot'+side,ankle-hip-knee,6*s,-s*2)
        reach = seal if s>0 else echo
        guard = echo if s>0 else seal
        swing = (30 if run else 21)*s*sway
        pose('Arm'+side,-7-swing-11*jump-23*dodge+91*reach+42*guard+16*hurt+(37 if s>0 else 4)*sip,
             -s*9*reach+5*s*jump,-s*(7+53*jump+20*dodge+17*guard+12*hurt+6*reach+13*sip))
        pose('Forearm'+side,17+11*stride+28*run+17*jump+28*dodge+3*reach+56*guard+(108 if s>0 else 9)*sip,
             -s*(23*reach+56*guard+24*sip),0)
        pose('Hand'+side,4*s*sway+16*reach+8*guard-5*hurt,-s*6*guard,12*s*reach)

rig.animation_data_create()
actions={}
for clip,frames in clips.items():
    name='A_ST_'+clip
    action=b.data.actions.new(name)
    action.use_fake_user=True
    actions[clip]=action
    rig.animation_data.action=action
    sc.frame_end=frames+1
    for frame in range(frames+1):
        rest_angles(frame/frames,clip)
        for p in rig.pose.bones:
            p.keyframe_insert(data_path='rotation_quaternion',frame=1+frame,group=p.name)
            if p.name=='Waist':
                p.keyframe_insert(data_path='location',frame=1+frame,group=p.name)
    sc.frame_set(1)
    export(name,True)
    print('JC_RIG_CLIP',name,frames)
(out/'clips.json').write_text(json.dumps(clips,indent=2))
samples={}
for tag,frames in clips.items():
    rig.animation_data.action=actions[tag]
    samples[tag]={}
    for frame in sorted(set(range(0,frames+1,6)) | {frames}):
        sc.frame_set(frame+1)
        samples[tag][frame]={n:[p.head.x,-p.head.y,p.head.z] for n,p in rig.pose.bones.items()}
(out/'samples.json').write_text(json.dumps(samples))
rig.animation_data.action=actions['Idle']
sc.frame_end=clips['Idle']+1
sc.frame_set(1)
sc.render.filepath='//ShenTing.png'
rig.show_in_front=False
if '--publish' in sys.argv:
    b.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
if '--preview' in sys.argv:
    sc.render.resolution_percentage = 62
    sc.cycles.samples=4
    for clip,frame in [('Idle',1),('Run',8),('Seal',9),('Jump',31)]:
        rig.animation_data.action=actions[clip]
        sc.frame_set(frame)
        sc.camera=b.data.objects['Rear' if clip in ('Run','Jump') else 'Front']
        sc.render.filepath=str(out/(clip+'.png'))
        b.ops.render.render(write_still=True)

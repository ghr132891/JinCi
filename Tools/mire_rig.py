"""Continuous skin and corroded vessel for the FigJam cave newt.
Invoked by Blender through newt_detail.py -- (--futan | --chenyuan | --deep | --abyss | --mire) [--publish].
"""
import bpy as b
from math import cos, sin, pi, tau
from random import Random
from array import array
from mathutils import Vector
import sys
import json

limbs={}
feelers={}
bronze_start=0


def record_limb(start,end,side,front):
    limbs[('Front' if front else 'Rear')+('R' if side>0 else 'L')]=(start,end)


def infection(g):
    """Drape uneven wet cords onto the actual flank, below the bronze wall."""
    rng=Random(952)
    for s in (-1,1):
        for n in range(15):
            across=4.0+n*.415+rng.uniform(-.17,.17)
            length=rng.uniform(.56,1.08)
            weight=rng.uniform(1.,2.3)
            track=[]
            for j in range(17):
                u=j/16
                row=g.curve(g.trunk,across+.44*sin(3.9*u+n)*u+.28*u)
                a=1.21-length*u
                x,y,z=g.position(row,a if s>0 else pi-a)
                track.append((x,y+s*.39*cos(a),z+.39*sin(a)))
            col=rng.choice(['49372D','533F35','3D3430','5B5341'])
            g.sweep(track,[.12+weight*sin(pi*j/16)**.5 for j in range(17)],g.colour(col),g.wet,7)
            for j in (4,7,9,10,12):
                pt=track[j]
                r=rng.uniform(1.3,3.7)
                g.oval(pt,(0,s*.74,.64),(r*1.15,r,r*.78),
                       g.colour(rng.choice(['352B24','685141','44372F','64523F'])),g.wet,8,4)


def crown(g):
    """Broken radial seat and lip around the playable mark. Leave its centre open."""
    rng=Random(1928)
    for i in range(22):
        a0=tau*i/22
        if i in (3,9,15):
            continue
        h=rng.uniform(2.0,5.8)
        rings=[]
        for j in range(5):
            a=a0+(j/4)*tau/22*.948
            ring=[]
            for r,z in [(28,128),(33,128),(33,130+h*.72),(32,130+h),(29,130+h),(28,130+h*.8)]:
                x,y=1.14*r*cos(a),.852*r*sin(a)
                ring.append((x+.82,y-.42,z-.055*x+.031*y))
            # r cross z faces against the direction of travel.
            rings.append(ring[::-1])
        g.solid(rings,g.colour(rng.choice(['927346','71644B','7F8169','456258'])),'Carving')
    # Stitch irregular clots and branching tendrils directly over the mouldings.
    for s in (-1,1):
        for j in range(18):
            x=rng.uniform(-58,58)
            k=rng.uniform(0,1)
            end=rng.uniform(94,129)
            c=g.colour(rng.choice(['4C3930','42362E','685243','344037','69482F']))
            path=[]
            for i in range(12):
                u=i/11
                z=66+(end-66)*u
                x1=x+3.8*sin(6*u+j)+6*(k-.5)*u
                y1=s*(42+11*g.ease(z,92,61)-8*g.ease(z,110,133)+sin(7*u+j))
                path.append((x1,y1,z-.055*x1+.031*y1))
            g.sweep(path,[.24+2.27*sin(pi*i/11)**.6 for i in range(12)],c,'Carving',7)
            for i in (2,3,4,6,9):
                d=rng.uniform(1.5,3.83)
                g.oval(path[i],(0,s,.3),(d,d*1.22,d*.73),g.value(c,.61+k),'Carving',8,4)
    # Give the four broken legs different lengths and lean the remnant backwards.
    for i in range(bronze_start,len(g.points)):
        x,y,z=g.points[i]
        u=g.ease(z,83,155)
        g.points[i]=(x-u*11,y+u*4,z+g.ease(z,131,160)*(8-9*sin(.104*x+.06*y)))


def joints():
    data={
        'Root':(None,(0,0,0)),
        'Chest':('Root',(0,0,45)),
        'Head':('Root',(117,0,41)),
        'Jaw':('Root',(135,0,40)),
        'TailA':('Root',(-115,0,40)),
        'TailB':('TailA',(-163,9,36)),
        'TailC':('TailB',(-207,9,31)),
    }
    for s,tag in [(-1,'L'),(1,'R')]:
        data['Feel'+tag]=('Head',(198,s*51,43))
        for prefix,front in [('Front',True),('Rear',False)]:
            label=prefix+tag
            data[label]=('Root',(80 if front else -69,39*s,40))
            data[label+'B']=(label,(56 if front else -45,74*s,24))
            data[label+'C']=(label+'B',(89 if front else -78,111*s,9))
            data[label+'D']=(label+'C',(94 if front else -83,122*s,6))
    return data


def blend(a,b,t):
    if t<=.006: return ((a,1.),)
    if t>=.994: return ((b,1.),)
    return ((a,1.-t),(b,t))


def weights(g,part,i,p):
    x,y,z=p
    if part=='NewtJaw':
        return blend('Root','Jaw',g.ease(x,110,144))
    if part=='NewtTail':
        if x>-140:return blend('Root','TailA',g.ease(x,-94,-131))
        if x>-185:return blend('TailA','TailB',g.ease(x,-140,-183))
        return blend('TailB','TailC',g.ease(x,-185,-222))
    if i>=bronze_start:
        return (('Root',1.),)
    for label,(a,b0) in limbs.items():
        if a<=i<b0:
            u=abs(y)
            if u<57:return blend('Root',label,g.ease(u,36,56))
            if u<91:return blend(label,label+'B',g.ease(u,57,90))
            if u<117:return blend(label+'B',label+'C',g.ease(u,93,116))
            return blend(label+'C',label+'D',g.ease(u,117,131))
    for s,(a,b0) in feelers.items():
        if a<=i<b0:
            return blend('Head','Feel'+('R' if s>0 else 'L'),g.ease(z,41,17))
    if x>95:
        return blend('Root','Head',g.ease(x,98,153))
    if x<-90:
        return blend('Root','TailA',g.ease(x,-94,-131))
    w=g.ease(z,12,52)*g.ease(z,88,70)*g.ease(abs(x),92,55)
    return blend('Root','Chest',w)


def export(g):
    root=g.root
    out=g.out
    assert len(limbs)==4 and len(feelers)==2
    edition='Futan' if g.futan else 'Chenyuan' if g.chenyuan else 'Deep' if g.sunken else 'Abyss' if g.abyss else 'Mire'
    master='Art/JinCi_'+edition+'.blend'
    dest=root/master if '--publish' in sys.argv else out/'draft.blend'
    if '--publish' in sys.argv and dest.exists():
        raise FileExistsError(dest)
    verts=[]; faces=[]; shades=[]; skin=[]
    for name,(_,_,points,polygons,paint) in g.parts.items():
        base=len(verts)
        for i,(x,y,z) in enumerate(points):
            if g.abyss:
                x,y,z=g.abyss_body.profile(g,name,i,x,y,z)
            elif name=='NewtDetail' and i<bronze_start and not any(a<=i<e for a,e in limbs.values()):
                # A heavy nape rising to the vessel, drawn in across the muzzle.
                back=g.ease(x,-129,-66)*g.ease(x,162,64)
                z+=g.ease(z,46,91)*back*13.8
                y*=1+.087*back
            if not g.abyss and name!='NewtTail':
                y*=1.-.089*g.ease(x,124,217)
            skin.append(weights(g,name,i,(x,y,z)))
            verts.append((x,-y,z))
        for f,(c,m) in zip(polygons,paint):
            faces.append(tuple(base+i for i in reversed(f)))
            shades.append((g.tones[name],base,c,m))
    key='SK_'+edition
    data=b.data.meshes.new(key)
    data.from_pydata(verts,[],faces)
    data.update()
    assert not data.validate(verbose=True)
    data.polygons.foreach_set('use_smooth',[True]*len(faces))
    data.set_sharp_from_angle(angle=1.03)
    labels=['Lacquer','Carving','Radiance']
    for m in labels:data.materials.append(g.slots[m])
    attr=data.color_attributes.new(name='Col',type='BYTE_COLOR',domain='CORNER')
    colors=array('f'); uv=array('f'); slots=array('i')
    for f,(tones,start,c,m) in zip(faces,shades):
        slots.append(0 if m=='Lacquer' else 2 if m in ('Inlay','Radiance') else 1)
        for idx in f:
            x,y,z=verts[idx]
            rgb=tones.get(idx-start,c)
            if m=='Carving':rgb=g.value(rgb,1.27)
            if m=='Inlay':rgb=g.value(rgb,.35)
            colors.extend((*rgb,1.))
            uv.extend(((x+.34*z)/38.,(-y+.69*z)/38.))
    data.polygons.foreach_set('material_index',slots)
    attr.data.foreach_set('color',colors)
    data.uv_layers.new(name='River').data.foreach_set('uv',uv)
    data.update()
    mesh=b.data.objects.new(key,data)
    sc=g.scene
    sc.collection.objects.link(mesh)
    arm=b.data.armatures.new('Cistern')
    rig=b.data.objects.new('Armature',arm)
    sc.collection.objects.link(rig)
    rig.select_set(True)
    b.context.view_layer.objects.active=rig
    b.ops.object.mode_set(mode='EDIT')
    bones=joints()
    for label,(parent,(x,y,z)) in bones.items():
        joint=arm.edit_bones.new(label)
        joint.head=(x,-y,z)
        # Parallel bind axes keep the procedural rotations easy to inspect.
        joint.tail=(x,-y,z+8)
        if parent:joint.parent=arm.edit_bones[parent]
    b.ops.object.mode_set(mode='OBJECT')
    groups={n:mesh.vertex_groups.new(name=n) for n in bones}
    for i,links in enumerate(skin):
        for n,w in links:groups[n].add([i],w,'REPLACE')
    assert all(abs(sum(g.weight for g in v.groups)-1.)<.00001 for v in data.vertices)
    assert set(bones)=={n for links in skin for n,_ in links}
    deform=sum(len(w)>1 for w in skin)
    total=len(data.loop_triangles)
    assert deform>15000 and min(v[2] for v in verts)==0.
    print('MIRE_SKIN',len(verts),deform,len(bones),total,flush=True)
    mesh.parent=rig
    mesh.modifiers.new('Cistern','ARMATURE').object=rig
    mesh.select_set(True)
    rig.select_set(True)
    rig.show_in_front=True
    arm.display_type='STICK'
    b.context.view_layer.update()
    b.ops.export_scene.fbx(filepath=str(out/(key+'.fbx')),use_selection=True,object_types={'MESH','ARMATURE'},
        axis_forward='-Y',axis_up='Z',colors_type='LINEAR',mesh_smooth_type='FACE',use_triangles=True,
        add_leaf_bones=False,armature_nodetype='NULL',bake_anim=False)
    (out/'rig.json').write_text(json.dumps(dict(bones=bones,vertices=len(verts),deform=deform,triangles=total,slots=labels),indent=2))
    b.ops.object.select_all(action='DESELECT')
    eye=Vector((560,275,225))
    target=Vector((0,0,69))
    for area in b.context.screen.areas:
        if area.type=='VIEW_3D':
            view=area.spaces.active
            view.shading.color_type='VERTEX'
            view.shading.show_cavity=True
            view.overlay.show_overlays=False
            view.region_3d.view_distance=605
            view.region_3d.view_rotation=(target-eye).to_track_quat('-Z','Y')
            view.region_3d.view_location=target
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)

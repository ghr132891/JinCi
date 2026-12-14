"""Reuse the original JinCi model. Assign material slots and grain per component."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import jinci_art as j
from jinci_art import (b, V, scene, root, group, tube, bead, add, manifest, groups, tint,
                       pi, sin, cos, Random, json, linear)
from math import atan2
from array import array
detail='--detail' in sys.argv
out=root/('Saved/Detail' if detail else 'Saved/Surfaces')
out.mkdir(exist_ok=True,parents=True)
plants=[]
def record_tree(x,y,z,h):
    plants.append((x,y,z,h))
j.cypress=record_tree
if detail:
    import detail_finish,detail_garden,detail_lantern
    detail_finish.install()
else:
    j.main()
j.offering()
j.bridge()
j.court()
j.bases()
j.timber_ways()
r=Random(16375)
bark=linear('634635')
sprig=linear('789467')
grass=linear('688036')
for side in (-1,1):
    for x in (3690,4210,5370,-4150,-4650,-5230):
        plants.append((x,r.uniform(2140,2950)*side,148,r.uniform(1350,2360)))
    for x in range(-5600,5700,600):
        plants.append((x,side*r.uniform(5540,5770),145,r.uniform(1400,2510)))
    for i in range(23):
        plants.append((r.uniform(7300,11700),side*r.uniform(900,8650),-40,r.uniform(2400,3880)))
if detail:
    plants=[(x,y,z,h) for x,y,z,h in plants if not (3950<x<5250 and 2250<y<4700)]
# Folded cards, with a ridge through each branch. UV runs root to tip.
def leaf(at,a,L,W,pitch,shade):
    f=V((cos(a)*cos(pitch),sin(a)*cos(pitch),sin(pitch)))
    side=V((-sin(a),cos(a),0))
    up=f.cross(side)
    t=r.uniform(-.94,.94)
    wing=(side*cos(t)+up*sin(t))*W/2
    tip=at+f*L
    add([at-wing,at-up*W*.09,at+wing,tip-wing,tip-up*W*.09,tip+wing],
        [(0,1,4,3),(1,2,5,4)],tint(sprig,shade))
def tree(x,y,z,h):
    twist=r.uniform(0,6.28)
    lean=V((r.uniform(-.12,.12),r.uniform(-.11,.12),.93))*h
    def core(t):
        return V((x,y,z))+lean*t+V((sin(7*t+twist)*.024*h,cos(10*t+twist)*.021*h,0))
    dense=abs(x)<6000 and abs(y)<6000
    tube([core(i/10) for i in range(11)],[h*(.032*(1-i*.096)+.001) for i in range(11)],bark,9)
    n=24 if dense else 17
    if detail:
        # Shift the aspect ratio of each crown, keeping interior trees in narrow beds.
        tilt=sin(twist*1.64)
        fan=.97+.23*tilt if not dense else .88+.13*tilt
        gap=.17+.1*sin(twist*.76)
    else:fan=1
    for i in range(n):
        a=twist+i*2.4+r.uniform(-.38,.38)
        t=i/n
        start=core(gap+(.97-gap)*t if detail else .24+.745*t)
        d=V((cos(a),sin(a),0))
        span=h*r.uniform(.13,.235)*(1-.7*t)*fan
        bend=start+d*span*.46+V((0,0,h*r.uniform(.005,.057)))
        end=start+d*span+V((0,0,h*r.uniform(.092,.198)))
        tube([start,bend,end],[h*.009,h*.005,h*.001],bark,5)
        for q in range(4 if dense else 3):
            k=a+(q-1.5)*.94
            mid=bend.lerp(end,r.uniform(.12,.97))
            fork=mid+V((cos(k),sin(k),r.uniform(.12,.96)))*h*.064
            if dense:tube([mid,fork],[h*.0035,h*.0008],bark,4)
            shade=r.uniform(.38,.99)*(.76+t*.84)
            for m in range(4 if dense else 3):
                L,W=(.079,.154) if detail and dense else (.092,.169)
                leaf(fork if m else mid,k+(m-1)*1.37,h*r.uniform(L,W),h*r.uniform(L+.004,W+.01) if detail else h*r.uniform(.098,.17),
                     r.uniform(-.32,1.37),shade*r.uniform(.84,1.43))
group('SM_Cypress_Grove')
for x,y,z,h in plants:
    # Keep the elevated view toward the central axis open above the western court.
    tree(x,y,z,h*(.58 if x<-3450 and y<1350 else 1))
# Smooth, overlapping distant ridges on the western mountain backdrop.
group('SM_Hills')
for seq in groups['SM_Hills']:seq.clear()
for layer in range(3):
    for k in range(29):
        for i in range(-164,164):
            def point(i,k):
                x=11800+layer*5720+k*223
                y=i*355
                apex=.54+.095*sin(y*.00057+layer)
                m=max(0,1-abs(k/28-apex)*1.84)
                crest=(3550+layer*975+730*sin(y*.00047+layer*4)+384*cos(y*.00118)+157*sin(y*.0031+layer))
                return x,y,crest*m**.71+111*sin(.002*y+k*.67)+74*cos(i*1.95-k)-230-4700*(1-m)**6
            add([point(i,k),point(i,k+1),point(i+1,k+1),point(i+1,k)],[(0,1,2,3)],tint(j.pine,1+.23*layer))
if detail:
    # Continue the wooded foothills behind both flanks. A skirt reaches below the old terrain.
    for side in (-1,1):
        def flank(i,k):
            x=i*390
            y=side*(10800+k*411)
            a=.43+.07*sin(i*.17)
            q=abs(k/32-a)
            z=(2100+887*sin(i*.13)+410*cos(i*.37)+97*sin(i*1.34+k*.22))*max(0,1-q*2)
            return x,y,z-250-6350*(q*2)**6
        for k in range(32):
            for i in range(-107,110):
                add([flank(i,k),flank(i+1,k),flank(i+1,k+1),flank(i,k+1)],[(0,1,2,3) if side>0 else (3,2,1,0)],j.pine,False)
    add([(-51000,-72000,-2800),(54000,-72000,-2800),(54000,72000,-2800),(-51000,72000,-2800)],
        [(0,1,2,3)],j.pine,False)
group('SM_Undergrowth')
for x,y,z,h in plants:
    if max(abs(x),abs(y))>5800:continue
    for i in range(12):
        a=2*pi*i/12
        at=V((x+cos(a)*r.uniform(41,160),y+sin(a)*r.uniform(41,160),z-3))
        if i%3==0:bead(*at,r.uniform(27,78),tint(j.ash,r.uniform(.55,1)),7,r.uniform(.66,1.03))
        for m in range(6):
            leaf(at,a+m*1.03,r.uniform(58,164),r.uniform(69,143),r.uniform(.34,1.37),r.uniform(.72,1.8))
        for m in range(29):
            base=at+V((r.uniform(-66,66),r.uniform(-66,66),0))
            d=V((sin(m*2.4),cos(m*2.4),0))
            mid=base+d*9+V((0,0,r.uniform(16,40)))
            tip=mid+d*r.uniform(9,32)+V((0,0,r.uniform(-8,24)))
            width=V((d.y,-d.x,0))*r.uniform(.96,2.95)
            add([base-width,base+width,mid+width,mid-width,tip],[(0,1,2,3),(3,2,4)],tint(grass,r.uniform(.5,1.7)))
if detail:detail_garden.enrich(plants,leaf,bark,sprig,grass)
slots={}
def key(c):return tuple(round(v/max(c),4) for v in c)
for channel,colors in [('Timber',[j.wood,j.tea,j.ink,j.shadow,bark]),('Lacquer',[j.red,j.rust]),
                       ('Scroll',[j.blue,j.green,j.jade]),('Limestone',[j.sand,j.ivory,j.ash,j.moss]),
                       ('Earthen',[j.tile,j.slate]),('Gilt',[j.gold,j.ochre,j.bronze]),
                       ('Spray',[sprig]),('Leaf',[grass,j.pine,j.leaf])]:
    for c in colors:slots[key(c)]=channel
if detail:
    slots[key(detail_lantern.silk)]='Silk'
    slots[key(detail_lantern.fringe)]='Fringe'
    slots[key(bark)]='Bark'
mats={}
def make_material(name):
    if name in mats:return mats[name]
    m=mats[name]=b.data.materials.new(name)
    m.use_nodes=True
    n=m.node_tree.nodes
    link=m.node_tree.links.new
    bs=n.get('Principled BSDF')
    vc=n.new('ShaderNodeVertexColor')
    vc.layer_name='Col'
    link(vc.outputs['Color'],bs.inputs['Base Color'])
    if name=='Spray':
        tex=n.new('ShaderNodeTexImage')
        tex.image=b.data.images.load(str(out/'T_Spray.png'))
        link(tex.outputs['Alpha'],bs.inputs['Alpha'])
    if name=='Scroll':bs.inputs['Roughness'].default_value=.68
    return m
for name,(verts,faces,colors) in groups.items():
    pivot=manifest[name]
    data=b.data.meshes.new(name)
    data.from_pydata([(x-pivot[0],pivot[1]-y,z-pivot[2]) for x,y,z in verts],[],[f[::-1] for f in faces])
    data.update()
    if detail:detail_finish.smooth(data,name)
    attr=data.color_attributes.new(name='Col',type='BYTE_COLOR',domain='CORNER')
    ao=detail_finish.corner_colours(name,data,colors) if detail else None
    attr.data.foreach_set('color',ao if ao is not None else array('f',(v for f,c in zip(faces,colors) for _ in f for v in (*c,1))))
    uv=data.uv_layers.new(name='Surface')
    coords=array('f')
    names=[]
    index=array('i')
    right_half=False
    for poly,f,c in zip(data.polygons,faces,colors):
        channel='Ridge' if name=='SM_Hills' else slots[key(c)]
        if channel=='Scroll' and ('Roof' in name or 'Eaves' in name or ('Pavilion' in name and verts[f[0]][2]>1725)
                                  or (name.startswith(('SM_North','SM_South')) and verts[f[0]][2]>890)):
            channel='Glaze'
        if channel=='Gilt' and key(c)==key(j.bronze) and name.endswith('Walkways'):channel='Timber'
        if detail and name=='SM_Wood_Dragons' and channel=='Gilt' and key(c)!=key(j.gold):channel='Carved'
        if detail and name.startswith('SM_Garden_') and key(c)==key(j.moss):channel='Leaf'
        if channel not in names:names.append(channel)
        index.append(names.index(channel))
        if channel=='Spray':
            s=.5 if right_half else 0
            right_half=not right_half
            coords.extend((s,1,s+.5,1,s+.5,0,s,0))
            continue
        n=poly.normal
        k=max(range(3),key=lambda q:abs(n[q]))
        i,l=((1,2),(0,2),(0,1))[k]
        U=[verts[a][i] for a in f]
        W=[verts[a][l] for a in f]
        m=min(W)
        span=max(W)-m
        if channel in ('Timber','Lacquer','Gilt','Carved','Bark') and span<max(U)-min(U):U,W=W,U
        for u,w in zip(reversed(U),reversed(W)):
            if channel=='Scroll':coords.extend((u/max(45,span*2),(w-m)*.5/max(span,.1)))
            elif channel=='Earthen':coords.extend((u/181,(w+verts[f[0]][2]*.17)/184))
            else:coords.extend((u/187,w/238))
    uv.data.foreach_set('uv',coords)
    for channel in names:data.materials.append(make_material(channel))
    data.polygons.foreach_set('material_index',index)
    obj=b.data.objects.new(name,data)
    scene.collection.objects.link(obj)
    obj.select_set(True)
    b.context.view_layer.objects.active=obj
    b.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH'},
        axis_forward='-Y',axis_up='Z',colors_type='LINEAR',mesh_smooth_type='FACE',use_triangles=True)
    obj.select_set(False)
    obj.location=(pivot[0],-pivot[1],pivot[2])
    print('JC_OBJECT',name,names,len(faces),'tris',sum(len(f)-2 for f in faces),flush=True)
(out/'scene.json').write_text(json.dumps(manifest,indent=2))
# Bake an upper hemisphere from the pond origin, for parallax-corrected reflections.
b.ops.object.camera_add(location=(0,0,134))
cam=scene.camera=b.context.object
cam.data.type='PANO'
cam.data.panorama_type='EQUIRECTANGULAR'
cam.data.latitude_min=0
cam.data.latitude_max=pi/2
cam.data.clip_end=65000
cam.rotation_euler=(pi/2,0,-pi/2)
scene.render.resolution_x=4096
scene.render.resolution_y=1024
if detail:
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=str(out/'JinCi_Detail.blend'),compress=True)
scene.cycles.samples=4
scene.cycles.max_bounces=1
scene.cycles.transparent_max_bounces=10
scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.47,.61,.72,1)
for a in (-1,1):
    for x,y in [(5920*a,0),(0,5920*a)]:
        b.ops.mesh.primitive_cube_add(size=1,location=(x,y,440))
        b.context.object.dimensions=(85 if x else 11840,85 if y else 11840,765)
b.ops.object.light_add(type='SUN',location=(0,0,6800))
sun=b.context.object
sun.rotation_euler=V((.83,-.44,-.51) if detail else (.8,-.47,-.68)).to_track_quat('-Z','Y').to_euler()
sun.data.energy=3.8
sun.data.angle=.075
scene.render.filepath=str(out/'T_Court.png')
scene.render.image_settings.color_mode='RGB'
b.ops.render.render(write_still=True)

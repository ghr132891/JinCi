"""Build the gilded apparition of section 26, in cm, facing local +X.

Blender -b --factory-startup --python-exit-code 1 -P Tools/yijiang.py -- --preview
Add --regalia for the 1.18 apparition, --lotus for 1.27, --xuanbo for 1.36 or --chengyi for 1.45. Add --publish once for a new file. Does not modify Sanctum.
"""
from pathlib import Path
import sys
from math import sin,cos,pi,tau,radians
from mathutils import Vector as V
import bpy as b

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
from pilgrim_shapes import (slots,parts,scene,colour,value,joint,add,loom,ell,
                            tube,smooth,circ,solid,braid,export_meshes)
regalia='--regalia' in sys.argv
lotus='--lotus' in sys.argv
xuanbo='--xuanbo' in sys.argv
chengyi='--chengyi' in sys.argv
assert sum((regalia,lotus,xuanbo,chengyi)) <= 1
if chengyi:
    import chengyi_head as yijiang_head, chengyi_robe as yijiang_robe, chengyi_silt as yijiang_silt
elif xuanbo:
    import xuanbo_head as yijiang_head, xuanbo_robe as yijiang_robe, xuanbo_silt as yijiang_silt
elif lotus:
    import lotus_head as yijiang_head, lotus_robe as yijiang_robe, lotus_silt as yijiang_silt
elif regalia:
    import regalia_head as yijiang_head, regalia_robe as yijiang_robe, regalia_silt as yijiang_silt
else:
    import yijiang_head,yijiang_robe,yijiang_silt

out=root/('Saved/Chengyi/mesh' if chengyi else 'Saved/Xuanbo/mesh' if xuanbo else 'Saved/Lotus/mesh' if lotus else 'Saved/Regalia/mesh' if regalia else 'Saved/Veil')
out.mkdir(parents=True,exist_ok=True)
artist=root/('Art/JinCi_YiJiangChengyi.blend' if chengyi else 'Art/JinCi_YiJiangXuanbo.blend' if xuanbo else 'Art/JinCi_YiJiangLotus.blend' if lotus else 'Art/JinCi_YiJiangRegalia.blend' if regalia else 'Art/JinCi_YiJiang.blend')
publish='--publish' in sys.argv
if publish:
    assert not artist.exists(), 'Keep the original artist file'
for channel,metal,rough in [('Torrent',.12,.21),('Radiance',0.,.29),('Skin',.36,.39),
                             ('Silk',.24,.44),('Bronze',.69,.30),('Lacquer',.18,.34)]:
    if channel not in slots:
        mat=slots[channel]=slots['Silk'].copy()
        mat.name=channel
    mat=slots[channel]
    nodes=mat.node_tree.nodes
    bsdf=nodes.get('Principled BSDF')
    bsdf.inputs['Roughness'].default_value=rough
    bsdf.inputs['Metallic'].default_value=metal
    if channel=='Radiance':
        mat.node_tree.links.new(bsdf.inputs['Base Color'].links[0].from_socket,bsdf.inputs['Emission Color'])
        bsdf.inputs['Emission Strength'].default_value=2.5

def spring():
    # The gameplay target stays on the axis of the lotus. A gilt, enamel
    # reliquary carries the old votive drop independently of the moving arms.
    joint('YiSpring',(0,0,0))
    gold,honey,copper,blue,white,water=map(colour,'E2B762 B58240 653721 174545 D8F9EC 73EBD8'.split())
    m='Bronze'
    # The drop is local to the socket, so the art and the seal use the same pivot.
    loom([(h,r*.75,r) for h,r in [(-12,.45),(-11,4.7),(-9,7),(-6,8.1),(-2,8.5),
          (2,7.5),(6,5.45),(10,3.35),(14,1.32),(18,.31)]],water,'Radiance',26)
    smooth([(5.3,-3.9,-6),(5.7,-4,-2),(5.1,-3.3,2),(3.8,-2.5,6)],
           [.22,.93,.79,.18],white,'Radiance',7,4)
    for z,r,t,c in [(-17,9,1.2,copper),(-15,10,1.25,honey),(-14,11,.7,gold)]:
        braid(-2,0,z,r*.7,r,t,c,m,n=34)
    loom([(-22,1,2,-2,0),(-18,5.5,8,-2,0),(-14,8,11,-2,0)],blue,'Lacquer',24)
    for i in range(9):
        a=i*tau/9
        rings=[]
        for z,r,w in [(-16,4,1),(-14,9,3.1),(-12,11,4.3),(-9,12.8,3.5),
                      (-5,14,1.7),(-3,14.5,.26)]:
            rings.append([(-1+.76*((r+.41*w*cos(t))*cos(a)-w*sin(t)*sin(a)),
                           (r+.41*w*cos(t))*sin(a)+w*sin(t)*cos(a),z)
                          for t in [tau*j/10 for j in range(10)]])
        solid(rings,gold if i%2 else honey,m)
    for side in (1,-1):
        path=[(-6,0,-18),(-6,13*side,-13),(-5,18*side,0),(-6,15*side,11),
              (-7,7*side,19),(-7,0,29)]
        smooth(path,[1.2,1.8,1.15,1.4,.73,.2],gold,m,9,6)
        smooth([(-7,12*side,-14),(-7,24*side,-4),(-8,23*side,7),(-8,18*side,5),
                (-8,20*side,1)], [.61,1.15,.82,.76,.13],honey,m,7,5)
        ell((-7,20*side,1),(1.5,1.5,1.5),gold,m,12,7)
    for z,w in [(27,1.6),(-21,1.8)]:
        ell((-6,0,z),(w,w,w*1.6),gold,m,14,8)

yijiang_robe.build()
yijiang_head.build()
yijiang_silt.build()
spring()
assert len(parts)==8
manifest,objects=export_meshes('SM_',out)
for n,spec in manifest.items():
    assert spec['origin']==(0,0,0) and set(spec['slots'])<=set(slots)
    print('JC_VEIL_SOURCE',n,spec['triangles'],spec['slots'],spec['bounds'],flush=True)
for n,o in objects.items():
    o.scale=(.86,)*3
objects['YiSpring'].scale=(1,1,1)
objects['YiSpring'].location=(120,0,210)
scene.world=b.data.worlds.new('Reflecting Pool')
scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.071,.068,.061,1)
target=V((0,0,275))
for p,power,c in [((520,-380,740),5.6,(1,.76,.53)),((150,410,585),2.7,(.68,.82,1)),
                  ((-430,65,640),6.2,(.92,.79,.51)),((440,-140,104),1.36,(.65,.88,1))]:
    b.ops.object.light_add(type='SUN',location=p)
    l=b.context.object
    l.rotation_euler=(target-l.location).to_track_quat('-Z','Y').to_euler()
    l.data.color=c
    l.data.energy=power
    l.data.angle=radians(16)
b.ops.object.camera_add(location=(1310,-317,208))
cam=scene.camera=b.context.object
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO'
cam.data.ortho_scale=621
cam.data.clip_end=3600
scene.render.resolution_x=864
scene.render.resolution_y=1040
scene.cycles.samples=5
scene.cycles.max_bounces=3
scene.render.filepath='//Gilded.png'
b.ops.object.select_all(action='DESELECT')
for screen in b.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            view=area.spaces.active
            view.shading.color_type='VERTEX'
            view.shading.show_cavity=True
            view.overlay.show_overlays=False
            view.region_3d.view_distance=659
            view.region_3d.view_location=target
            view.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
if publish:
    b.ops.wm.save_as_mainfile(filepath=str(artist),compress=True)
elif chengyi:
    b.ops.wm.save_as_mainfile(filepath=str(out/'Chengyi.blend'),compress=True)
elif xuanbo:
    b.ops.wm.save_as_mainfile(filepath=str(out/'Xuanbo.blend'),compress=True)
elif lotus:
    b.ops.wm.save_as_mainfile(filepath=str(out/'Lotus.blend'),compress=True)
elif regalia:
    b.ops.wm.save_as_mainfile(filepath=str(out/'Regalia.blend'),compress=True)
if '--preview' in sys.argv:
    scene.render.filepath=str(out/'Gilded.png')
    b.ops.render.render(write_still=True)

"""Set up a portable Blender source with PBR lookdev, collections and saved cameras."""
from pathlib import Path
import sys
import bpy as b
from mathutils import Vector
from math import radians
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
from setting import make_setting
src=root/'Saved/Detail'
target=root/'Art/JinCi_Detail.blend'
assert not target.exists(), 'Preserve local work. Use a fresh target path.'
b.ops.wm.open_mainfile(filepath=str(src/'JinCi_Detail.blend'))
sc=b.context.scene
b.context.preferences.filepaths.save_version=0
def collection(title):
    if title not in b.data.collections:
        c=b.data.collections.new(title)
        sc.collection.children.link(c)
    return b.data.collections[title]
def move(obj,group):
    for coll in list(obj.users_collection):coll.objects.unlink(obj)
    collection(group).objects.link(obj)
for obj in list(sc.objects):
    name=obj.name
    if name.startswith('SM_'):
        token=name.split('_')[1]
        move(obj,{'ShengMu':'01  |  圣母殿','Wood':'02  |  木雕盘龙与挂灯','Architrave':'02  |  木雕盘龙与挂灯',
                  'Shades':'02  |  木雕盘龙与挂灯','XianDian':'03  |  献殿','YuZhao':'04  |  鱼沼飞梁',
                  'Hills':'07  |  悬瓮山','Garden':'06  |  周柏及林下植被','Cypress':'06  |  周柏及林下植被',
                  'Undergrowth':'06  |  周柏及林下植被'}.get(token,'05  |  两翼庭院'))
    elif obj.type=='CAMERA':b.data.objects.remove(obj,do_unlink=True)
assert sum(o.name.startswith('SM_') for o in sc.objects)==24
def setup(name,key):
    m=b.data.materials[name]
    t=m.node_tree
    t.nodes.clear()
    def node(k,x,y):
        item=t.nodes.new('ShaderNode'+k)
        item.location=x,y
        return item
    def link(a,port,dst,pin):t.links.new(a.outputs[port],dst.inputs[pin])
    out=node('OutputMaterial',530,310)
    bs=node('BsdfPrincipled',205,310)
    link(bs,'BSDF',out,'Surface')
    vc=node('VertexColor',-730,560)
    vc.layer_name='Col'
    def load(suffix,y):
        file=('T_'+key+suffix+'.png')
        path=(src if (src/file).exists() else root/'Saved/Surfaces')/file
        n=node('TexImage',-764,y)
        n.image=b.data.images.load(str(path),check_existing=True)
        if name!='Spray':
            n.image.colorspace_settings.name='Non-Color'
            n.image.alpha_mode='CHANNEL_PACKED'
        return n
    tex=load('' if name=='Spray' else '_C',223)
    if name=='Scroll':link(tex,'Color',bs,'Base Color')
    else:
        mix=node('MixRGB',-328,411)
        mix.blend_type='MULTIPLY'
        mix.inputs[0].default_value=1.
        link(vc,'Color',mix,1)
        link(tex,'Color',mix,2)
        link(mix,'Color',bs,'Base Color')
    if name=='Spray':
        link(tex,'Alpha',bs,'Alpha')
        bs.inputs['Roughness'].default_value=.77
        m.surface_render_method='DITHERED'
    else:
        link(tex,'Alpha',bs,'Roughness')
        nm=node('NormalMap',-302,-184)
        nm.inputs['Strength'].default_value=.63
        invert=node('VectorMath',-510,-302)
        invert.operation='MULTIPLY_ADD'
        invert.inputs[1].default_value=(1,-1,1)
        invert.inputs[2].default_value=(0,1,0)
        link(load('_N',-224),'Color',invert,0)
        link(invert,'Vector',nm,'Color')
        link(nm,'Normal',bs,'Normal')
    if name=='Gilt':bs.inputs['Metallic'].default_value=.38
for name in ['Bark','Limestone','Lacquer','Timber','Earthen','Glaze','Scroll','Gilt','Fringe','Carved','Spray']:
    setup(name,{'Gilt':'Glaze','Fringe':'Timber','Carved':'Timber'}.get(name,name))
bs=b.data.materials['Silk'].node_tree.nodes.get('Principled BSDF')
bs.inputs['Emission Color'].default_value=(.86,.093,.021,1)
bs.inputs['Emission Strength'].default_value=.36
make_setting()
b.ops.object.light_add(type='SUN',location=(-1300,1200,5370))
sun=b.context.object
sun.data.energy=4.6
sun.data.angle=radians(1.47)
sun.data.color=(1,.843,.672)
sun.rotation_euler=Vector((.83,-.44,-.51)).to_track_quat('-Z','Y').to_euler()
move(sun,'08  |  日光与机位')
for title,eye,aim,lens in [
    ('龙首', (2765,484,595),(3100,343,633),37),
    ('檐下',(2640,711,668),(3170,370,789),27),
    ('屋脊',(1650,3100,1890),(3500,450,1360),31),
    ('周柏',(3450,-3300,350),(4640,-3610,690),21),
    ('圣母殿',(-1470,0,417),(3460,0,831),27)]:
    b.ops.object.camera_add(location=eye)
    cam=b.context.object
    cam.name=title
    cam.data.lens=lens
    cam.data.clip_end=100000
    cam.rotation_euler=(Vector(aim)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    move(cam,'08  |  日光与机位')
    sc.camera=cam
sc.render.filepath='//JinCi-view.png'
sc.render.resolution_x,sc.render.resolution_y=1920,1080
sc.cycles.samples=24
sc.cycles.max_bounces=5
sc.cycles.transparent_max_bounces=12
b.ops.object.select_all(action='DESELECT')
for scr in b.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active
            v.shading.color_type='VERTEX'
            v.shading.show_cavity=True
            v.overlay.show_overlays=False
            v.clip_end=120000
            v.region_3d.view_distance=5260
            v.region_3d.view_location=(3380,0,1010)
            v.region_3d.view_rotation=Vector((1,-.35,-.21)).to_track_quat('-Z','Y')
b.ops.file.pack_all()
assert all(img.packed_file for img in b.data.images if img.source=='FILE' and img.users)
print('JC_PACKED',sum(bool(img.packed_file) for img in b.data.images),flush=True)
b.ops.wm.save_as_mainfile(filepath=str(target),compress=True)

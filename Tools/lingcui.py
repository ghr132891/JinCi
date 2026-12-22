"""Export only the north-eave cypress sprays. Keep Qinian wood and all joints."""
from pathlib import Path
from math import sin,cos
from random import Random
import sys
import bpy
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import qinian as tree
import qinian_fronds as leaves
import pilgrim_shapes as geo

out=geo.root/'Saved/Lingcui/eave'
out.mkdir(parents=True,exist_ok=True)
rng=Random(170249).uniform
anchors=[]


def tuft(p,axis,wing,normal,length,fan,bend,shade,sun):
    anchors.append(tuple(p))
    points,coords,faces,colors=[],[],[],{}
    near=p.y<3700 and p.z>1060 and p.x<4900
    width=length*fan*rng(.53,.68)
    twist=rng(-.97,.97)
    light=.5+.5*sin(.009*p.x+.016*p.y-.013*p.z)
    gain=rng(.83,1.03)*(.65+.28*light)
    tint=(.63+.19*light,.90,1.42-.19*light)
    if not near:
        gain*=1.07

    def point(v,uv,t,brightness):
        dye=tuple((a+(b-a)*t)*brightness*gain*c for a,b,c in zip(shade,sun,tint))
        if tuple(v) in colors:
            assert colors[tuple(v)]==dye
        colors[tuple(v)]=dye
        points.append(v)
        coords.append(uv)
        return len(points)-1

    # Pin the tapered central shoot to the exact wooden joint. Two folded
    # cross sections carry the stem texture through a gradual twist.
    point(p,(.5,0.),0.,.72)
    for t,half in ((.34,.49),(.69,.37)):
        mid=p+length*(axis*t+bend*t*t+normal*(.095*sin(3.14*t)))
        side=wing*cos(t*twist)+normal*sin(t*twist)
        ridge=axis.cross(side)
        for sign in (-1,0,1):
            v=mid+side*(sign*width*half)-ridge*(abs(sign)*width*rng(.083,.177))
            point(v,(.5+sign*half,t),t,.73+.35*t+.06*sign)
    point(p+length*(axis+bend),(.5,1.),1.,1.06)
    faces.extend([(0,2,1),(0,3,2),(1,2,5,4),(2,3,6,5),(4,5,7),(5,6,7)])
    # A pair of short, non-coplanar tips replaces the broad outside edges
    # only on the side facing the deck. Each begins on an existing midrib.
    if near:
        hand=1 if rng(-1,1)>0 else -1
        for anchor,sign,reach in ((2,hand,.58),(5,-hand,.39)):
            base=points[anchor]
            d=(axis*.77+wing*(sign*rng(.5,.96))+normal*rng(-.72,.76)).normalized()
            side=d.cross(wing+normal*rng(.37,1.2)).normalized()
            n=d.cross(side)
            end=base+d*(length*reach*rng(.83,1.07))
            span=width*rng(.19,.32)*reach
            mid=base.lerp(end,.48)+n*span*.41
            left=point(mid-side*span-n*.36*span,(.02,.48),.67,.92)
            centre=point(mid,(.5,.48),.7,1.)
            right=point(mid+side*span-n*.44*span,(.98,.48),.75,.94)
            tip=point(end,(.5,.98),.91,1.04)
            assert abs((mid-base).dot((points[left]-base).cross(end-base)))>.0001
            faces.extend([(anchor,centre,left),(anchor,right,centre),(left,centre,tip),(centre,right,tip)])
    for j,face in enumerate(faces):
        leaves.uv[len(geo.faces)+j]=[coords[i] for i in face]
    geo.add(points,faces,lambda i:lambda x,y,z:colors[x,y,z],'Spray')


def sample(path):
    bpy.ops.object.select_all(action='DESELECT')
    assert bpy.ops.import_scene.fbx(filepath=str(path),colors_type='LINEAR')=={'FINISHED'}
    obj,=[o for o in bpy.context.selected_objects if o.type=='MESH']
    data=obj.data
    def read(seq,key,d=1,kind=np.float32):
        a=np.empty(len(seq)*d,kind)
        seq.foreach_get(key,a)
        return a.reshape(-1,d) if d>1 else a
    pos=read(data.vertices,'co',3)
    ids=read(data.loops,'vertex_index',1,np.int32)
    uv=read(data.uv_layers.active.data,'uv',2)
    paint=read(data.color_attributes[0].data,'color',4)
    wood=np.repeat(read(data.polygons,'material_index',1,np.int32)==0,3)
    roots=pos[np.unique(ids[~wood&(np.abs(uv[:,0]-.5)<.0001)&(np.abs(uv[:,1])<.0001)])]
    all_data=np.column_stack((pos[ids],uv,paint))
    assert np.isfinite(all_data).all()
    return all_data[wood],roots


for name in ('Rind','Twig','Spray'):
    mat=geo.slots['Silk'].copy()
    mat.name=name
    geo.slots[name]=mat
g=tree.Stonework()
geo.joint('QinianBole',(0,0,0))
tips=tree.bole(g)
geo.parts.clear()
geo.joint('LingcuiSprays',(0,0,0))
leaves.build(g,tips,tuft)
info,_=geo.export_meshes('SM_',out,sharp_angle=.94,corner_uv=lambda part,i:leaves.uv.get(i))
count=info['SM_LingcuiSprays']['triangles']
assert 54630<count<95000
a,r=sample(geo.root/'Saved/QiNian/mesh/SM_QinianSprays.fbx')
b,s=sample(out/'SM_LingcuiSprays.fbx')
assert len(r)==len(s)==len(anchors),(len(r),len(s),len(anchors))
assert np.allclose(a,b,rtol=0,atol=.0001) and np.allclose(r,s,rtol=0,atol=.0001)
print('JC_LINGCUI_EAVE',count,'shoots',len(anchors),'forks',(count-54630)//4,
      'wood delta',np.max(abs(a-b)),'root delta',np.max(abs(r-s)))

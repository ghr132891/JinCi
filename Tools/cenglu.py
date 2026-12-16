"""Rebuild just the side valleys of SM_Hills in a copy of JinCi_Detail.blend."""
from pathlib import Path
from math import sin,cos
import json
import bpy
import numpy as np

out=Path(__file__).resolve().parents[1]/'Saved/Cenglu/mesh'
out.mkdir(parents=True,exist_ok=True)
src=bpy.data.objects['SM_Hills'].data
assert len(src.polygons)==42425 and len(src.vertices)==169700
assert src.polygons[-1].center.z==-2800 and src.polygons[28536].center.y==11005.5
assert [m.name for m in src.materials]==['Ridge']
# West ridge quads then the low closure. Keep the corner colours, UVs and winding.
original=list(src.polygons[:28536])+[src.polygons[-1]]
verts=[tuple(src.vertices[i].co) for p in original for i in p.vertices]
faces=[(i,i+1,i+2,i+3) for i in range(0,len(verts),4)]
uv=[tuple(src.uv_layers['Surface'].data[j].uv) for p in original for j in p.loop_indices]
colors=[tuple(src.color_attributes['Col'].data[j].color) for p in original for j in p.loop_indices]
assert len(verts)==4*len(original)
columns=672


def slope(side,back):
    # Two overlapping spurs. Vary their separation along the valley, with
    # smaller cross gullies cutting down diagonally from each drainage divide.
    start=len(verts)
    phase=side*1.73+back*4.73
    dye=[]
    mapping=[]
    rows=(0.,.29,.53,.73,.91,1.)
    for i in range(columns+1):
        t=2.*i/columns-1.
        x=585.+42315.*(.58*t+.42*t**3)
        a=x/390.
        top=2100.+840.*sin(a*.13)+358.*cos(a*.37)
        broad=sin(.34*a+phase)+.46*cos(.61*a-phase)
        apex=top*(.85 if back else .61)+broad*202.+(155. if back else -95.)
        ridge=apex+102.*sin(1.14*a+phase)+57.*cos(2.53*a-phase)+24.*sin(5.4*a+phase)+15.*sin(9.5*a)
        for v in rows:
            u=a+2.34*(1.-v)*cos(.28*a+phase)
            fold=sin(.78*u+phase)+.47*sin(1.93*u-phase)+.22*cos(3.74*u+.83*phase)
            # Preserve the western approach. Along the court bring the foot
            # of the ridge up to the outside edge of the garden wall.
            apron=max(0.,min(1.,(12300.-x)/4300.))
            apron=apron*apron*(3.-2.*apron)
            toe=10300.-4000.*apron
            reach=5800. if back else 14250.-toe
            # Keep relief along the lower run, taper lateral bends along the
            # crest so an oblique camera never sees a hooked silhouette.
            bend=209.*broad+92.*fold*(1.-.63*v)
            distance=(14300. if back else toe)+reach*v+v*bend
            z=-3330.+(ridge+3330.)*(1.-(1.-v)**1.72)+640.*fold*v*(1.-v)
            if not back:
                # A low rolling shoulder meets the old garden apron before
                # the first spur. Keep its toe below grade outside the walls.
                shoulder=382.+98.*sin(.69*a+phase)+68.*fold+45.*sin(2.7*a)+32.*sin(5.19*a)
                if v==0.:
                    z=-680.+620.*apron
                    assert distance>=6300.
                else:
                    h=(v-.29)/.71
                    z=shoulder+(ridge-shoulder)*(h*(2.-h))+481.*fold*h*(1.-h)
            verts.append((x,-side*distance,z))
            # Arc and run preserve texture density as the ravines curve.
            scale=2050. if back else 1240.
            mapping.append((x/scale+side*.22,(z*.49+v*reach)/(scale*1.11)+back*.63))
            light=.49+.236*cos(.78*u+phase)+.14*cos(1.93*u-phase)+.105*sin(3.74*u)+.09*broad
            light=max(0.,min(1.,light))*(1. if back else .52+.48*v)
            haze=(.23 if back else .055)+(.24 if back else -.025)*(1.-v)
            rock=max(0.,.55*fold+.35*sin(a*.39+phase)-.37)*v
            grain=.0065*cos(6.4*a-v*8.)+.004*sin(10.8*a+v*25.)
            if not back:
                grain+=(1.-v)*(.012*cos(4.25*a+v*17.)+.011*sin(7.3*a-v*14.))
            c=(.028+.083*light+.038*rock+grain,.060+.081*light+.015*rock+grain,
               .052+.048*light+.013*rock+grain)
            dye.append(tuple((1.-haze)*k+haze*h for k,h in zip(c,(.25,.325,.396)))+(1.,))
    for i in range(columns):
        for k in range(5):
            n=i*6+k
            face=(n,n+6,n+7,n+1)
            if side>0:
                face=face[::-1]
            faces.append(tuple(start+j for j in face))
            colors.extend(dye[j] for j in face)
            uv.extend(mapping[j] for j in face)


for side in (-1,1):
    for back in (True,False):
        slope(side,back)

name='SM_Cenglu'
mesh=bpy.data.meshes.new(name)
mesh.from_pydata(verts,[],faces)
mesh.update()
assert not mesh.validate(verbose=True)
mesh.materials.append(src.materials[0])
mesh.materials.append(bpy.data.materials.new('Spurs'))
mesh.polygons.foreach_set('material_index',np.array([0]*len(original)+[1]*(len(faces)-len(original)),np.int32))
mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),np.bool_))
mesh.set_sharp_from_angle(angle=1.14)
mesh.uv_layers.new(name='Surface').data.foreach_set('uv',np.asarray(uv,np.float32).ravel())
attr=mesh.color_attributes.new(name='Col',type='BYTE_COLOR',domain='CORNER')
attr.data.foreach_set('color',np.asarray(colors,np.float32).ravel())
obj=bpy.data.objects.new(name,mesh)
bpy.context.scene.collection.objects.link(obj)
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
bpy.context.view_layer.objects.active=obj
mesh.calc_loop_triangles()
tris=len(mesh.loop_triangles)
assert tris==83954 and len(mesh.polygons)<len(src.polygons)
assert all(p.normal.z>0 and p.area>1 for p in mesh.polygons[len(original):])
xyz=np.asarray(verts)*[1,-1,1]
info=dict(triangles=tris,slots=['Ridge','Spurs'],bounds=[xyz.min(axis=0).tolist(),xyz.max(axis=0).tolist()])
assert bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,
    object_types={'MESH'},axis_forward='-Y',axis_up='Z',colors_type='LINEAR',
    mesh_smooth_type='FACE',use_triangles=True)=={'FINISHED'}
(out/'parts.json').write_text(json.dumps({name:info}))
print('JC_CENGLU_EXPORT',info)

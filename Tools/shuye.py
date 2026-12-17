"""Curved wetland foliage for the exposed stair feet. Run in Blender."""
from math import sin, pi
from pathlib import Path
import sys

import bpy
from mathutils import Vector

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
from pond_strips import pieces


def midpoint(row,j):
    # Cubic Hermite at half arc, damping tangents beside a short segment.
    a,b=row[j:j+2]
    left=a-row[j-1] if j else b-a
    right=row[j+2]-b if j+2<len(row) else b-a
    length=(b-a).length
    def tangent(delta):
        return (delta+b-a)*(length/(length+delta.length))
    return (a+b)*.5+(tangent(left)-tangent(right))*.125


def sculpt(data,index):
    name=f'SM_Shuye{index}'
    points=[v.co.copy() for v in data.vertices]
    uv=data.uv_layers['Cloth'].data
    coords={l.vertex_index:uv[l.index].uv.copy() for l in data.loops}
    colors=data.color_attributes['Col'].data
    faces=[]
    slots=[]
    dye=[]
    broad=grass=0
    strips=list(pieces(data))
    for ordinal,(start,size,first,slot) in enumerate(strips):
        if slot==0 or size not in (24,36,40):
            # Preserve the original winding and corner colours of every
            # pebble, flower, closed bud, bract, stalk and basal shoot.
            end=strips[ordinal+1][2] if ordinal+1<len(strips) else len(data.polygons)
            for i in range(first,end):
                p=data.polygons[i]
                faces.append(tuple(p.vertices))
                slots.append(slot)
                dye.extend(tuple(colors[k].color) for k in p.loop_indices)
            continue
        wide=size==40
        broad+=int(wide)
        grass+=int(not wide)
        n=5 if wide else 3
        rows=size//n
        assert tuple(data.polygons[first].vertices)==(start+n,start+n+1,start+1,start)
        # Use the colour of the original mature flank as the source hue.
        # Interpolate tints at vertices so each new strip has continuous light.
        ref=data.polygons[first+(rows-2)*(n-1)]
        base=Vector(colors[ref.loop_start].color[:3])/(.91*1.05 if wide else 1.05*1.04)
        cols=[points[start+i:start+size:n] for i in range(n)]
        phase=start*.377
        previous=[]
        for j in range(2*rows-1):
            a=start+(j//2)*n
            t=coords[a].y if j%2==0 else .5*(coords[a].y+coords[a+n].y)
            line=[col[j//2] if j%2==0 else midpoint(col,j//2) for col in cols]
            ids=[a+i if j%2==0 else None for i in range(n)]
            if wide:
                # Round the lip and form two shallow gutters beside the rib.
                # Original vertices remain the contact samples at every LOD.
                line=[line[i//2] if i%2==0 else midpoint(line,i//2) for i in range(9)]
                ids=[ids[i//2] if i%2==0 else None for i in range(9)]
                span=(line[-1]-line[0]).length
                normal=(line[4]-.5*(line[2]+line[6])).normalized()
                for k in (1,3,5,7):
                    line[k]+=normal*span*sin(pi*t)*(-.032+.012*sin(13*t+phase+k))
                if j%2:
                    for k in (0,8):
                        line[k]+=normal*span*.018*sin(phase+12*t+k)*sin(pi*t)
            current=[]
            for k,(pos,idx) in enumerate(zip(line,ids)):
                if idx is None:
                    idx=len(points)
                    points.append(pos)
                    u=coords[a+k//2].x if wide else coords[a+k].x
                    if wide and k%2:
                        u=(u+coords[a+k//2+1].x)*.5
                    coords[idx]=Vector((u,t))
                u=2*(coords[idx].x-(2.5 if wide else .5))
                assert abs(u)<=1.001 and 0<=t<=1
                s=abs(u)
                rib=(1-s)**8
                fleck=sin(phase+19*t-3*s)
                gain=(.31+.76*t)*(1-.17*s-.065*u+.25*rib+.046*fleck)
                rim=s**5*t*(.6+.4*sin(phase+7*t))
                pigment=tuple(min(1.,c*gain*g) for c,g in zip(base,(1+.28*rim,1+.04*rim,1-.2*rim)))
                current.append((idx,(*pigment,1.)))
                if k and previous:
                    corners=(current[k-1],current[k],previous[k],previous[k-1])
                    faces.append(tuple(v for v,c in corners))
                    dye.extend(c for v,c in corners)
                    slots.append(1)
            previous=current
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(points,[],faces)
    mesh.update()
    assert not mesh.validate(verbose=True)
    assert all(mesh.vertices[v.index].co==v.co for v in data.vertices)
    assert all(tri.area>0 for tri in mesh.loop_triangles)
    assert all(abs(x-1450*(1 if x>0 else -1))>200 and -718<z<-607 and
               (x-1720)**2+(y-1900)**2>140**2 for x,y,z in points)
    for mat in data.materials:
        mesh.materials.append(mat)
    mesh.polygons.foreach_set('use_smooth',[True]*len(faces))
    mesh.polygons.foreach_set('material_index',slots)
    mesh.set_sharp_from_angle(angle=.87)
    attr=mesh.color_attributes.new(name='Col',type='BYTE_COLOR',domain='CORNER')
    tex=mesh.uv_layers.new(name='Cloth')
    assert len(mesh.loops)==len(dye)
    for loop,c in zip(mesh.loops,dye):
        attr.data[loop.index].color=c
        tex.data[loop.index].uv=coords[loop.vertex_index]
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.scene.collection.objects.link(obj)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    assert bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,
        object_types={'MESH'},axis_forward='-Y',axis_up='Z',colors_type='LINEAR',
        mesh_smooth_type='FACE',use_triangles=True)=={'FINISHED'}
    anchors=sum(-706<=v.co.z<-677 for v in data.vertices)
    print('JC_SHUYE',name,len(mesh.loop_triangles),broad,grass,anchors)
    return anchors


out=root/'Saved/Shuye/mesh'
out.mkdir(parents=True,exist_ok=True)
master=root/'Art/JinCi_Shuye.blend' if '--publish' in sys.argv else out/'study.blend'
if '--publish' in sys.argv and master.exists():
    raise FileExistsError(master)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.scale_length=.01
names=[f'SM_Zesui{i}' for i in range(4)]
with bpy.data.libraries.load(str(root/'Art/JinCi_Zesui.blend'),link=False) as (src,dst):
    dst.objects=names.copy()
total=0
for i,src in enumerate(dst.objects):
    assert src.name==names[i] and src.matrix_world.is_identity
    total+=sculpt(src.data,i)
assert total==64604,total
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.shading.color_type='VERTEX'
        area.spaces.active.region_3d.view_location=(1450,1610,-680)
        area.spaces.active.region_3d.view_distance=721
bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True)

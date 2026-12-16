"""Artist LODs for the four Zesui patches. Keep the source .blend read-only."""
from pathlib import Path
from collections import Counter
import bpy

root=Path(__file__).resolve().parents[1]
out=root/'Saved/Suijing/mesh'
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.scale_length=.01
names=['SM_Zesui'+str(i) for i in range(4)]
with bpy.data.libraries.load(str(root/'Art/JinCi_Zesui.blend'),link=False) as (src,dst):
    assert set(names)<=set(src.objects)
    dst.objects=names


def pieces(mesh):
    # The authoring script emits one contiguous strip or ring set per organ.
    last=-1
    first=0
    for face in mesh.polygons:
        if min(face.vertices)>last:
            if last>=0: yield start,last+1-start,first,slot
            start=last+1
            first=face.index
            slot=face.material_index
        assert face.material_index==slot
        last=max(last,max(face.vertices))
    yield start,last+1-start,first,slot
    assert last+1==len(mesh.vertices)


def export(src,idx,lod):
    far=lod==2
    name=f'SM_Suijing{idx}_LOD{lod}'
    data=src.data
    assert src.matrix_world.is_identity and [m.name for m in data.materials]==['Stone','Leaf']
    pts=[tuple(v.co) for v in data.vertices]
    color=data.color_attributes['Col'].data
    uv=data.uv_layers['Cloth'].data
    # Each leaf vertex has a unique wind coordinate, even where adjacent
    # quads carry different vertex dyes. Preserve the per-face tint.
    coords={l.vertex_index:tuple(uv[l.index].uv) for l in data.loops}
    faces=[]
    sources=[]
    count=Counter()
    def face(v,f):
        faces.append(tuple(reversed(v)))
        sources.append(f)
    for start,size,f,slot in pieces(data):
        count[slot,size]+=1
        if slot==0:
            # Keep the contact ring, crest and cap. Drop the buried bottom.
            n=size//4
            assert n in (6,8)
            sides=list(range(n))
            if far: sides=[0,2,4,6] if n==8 else [0,1,3,4]
            rows=[0,1,3] if not far else [0,2]
            for a,b in zip(rows,rows[1:]):
                for i,j in zip(sides,sides[1:]+sides[:1]):
                    face([start+a*n+i,start+a*n+j,start+b*n+j,start+b*n+i],f+(b-1)*n+i)
            face([start+rows[-1]*n+i for i in sides],f+3*n+1)
            continue
        # Retain stalk bends and branch junctions. Thin only the circumference.
        tubular=size in (16,21,35) or (size==18 and coords[start][0]>4.1 and len(data.polygons[f].vertices)==4 and
                                     max(data.polygons[f].vertices)-start==7)
        if tubular:
            n={16:4,18:6,21:7,35:5}[size]
            sides=list(range(n)) if not far and n<=5 else [0,n//3,2*n//3]
            for a in range(size//n-1):
                for i,j in zip(sides,sides[1:]+sides[:1]):
                    u=start+a*n
                    face([u+i,u+j,u+j+n,u+i+n],f+a*n+i)
            continue
        # Selected rows preserve petiole, curl, shoulder and tip positions.
        # The three columns keep the centre crease at both viewing distances.
        rows={
            40:([0,1,3,4,6,7],[0,1,4,7]),
            36:([0,2,4,6,8,10,11],[0,3,6,9,11]),
            24:([0,2,4,6,7],[0,3,5,7]),
            18:([0,2,3,5],[0,3,5]),
            15:([0,2,4],[0,2,4]),
        }[size][far]
        n=5 if size==40 else 3
        cols=[0,n//2,n-1]
        for a,b in zip(rows,rows[1:]):
            for i,j in zip(cols,cols[1:]):
                u,v=start+a*n,start+b*n
                face([u+i,u+j,v+j,v+i],f+(b-1)*(n-1)+i)
    used=sorted({k for poly in faces for k in poly})
    remap={k:i for i,k in enumerate(used)}
    m=bpy.data.meshes.new(name)
    m.from_pydata([pts[i] for i in used],[],[[remap[k] for k in poly] for poly in faces])
    m.update()
    assert not m.validate(verbose=True)
    for mat in data.materials: m.materials.append(mat)
    m.polygons.foreach_set('use_smooth',[True]*len(faces))
    m.set_sharp_from_angle(angle=.87)
    dye=m.color_attributes.new(name='Col',type='BYTE_COLOR',domain='CORNER')
    tex=m.uv_layers.new(name='Cloth')
    for poly,indices,src_face in zip(m.polygons,faces,sources):
        p=data.polygons[src_face]
        poly.material_index=p.material_index
        c=color[p.loop_start].color
        for loop,original in zip(poly.loop_indices,indices):
            dye.data[loop].color=c
            tex.data[loop].uv=coords[original]
    obj=bpy.data.objects.new(name,m)
    bpy.context.scene.collection.objects.link(obj)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    assert bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,
        object_types={'MESH'},axis_forward='-Y',axis_up='Z',colors_type='LINEAR',
        mesh_smooth_type='FACE',use_triangles=True)=={'FINISHED'}
    print('JC_SUIJING',name,len(m.loop_triangles),len(used),count)
    return len(m.loop_triangles)


for i,obj in enumerate(dst.objects):
    near=len(obj.data.loop_triangles)
    mid,far=(export(obj,i,k) for k in (1,2))
    assert 0<far<mid<near

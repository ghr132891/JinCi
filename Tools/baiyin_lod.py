"""Build and read back both courtyard cypress LODs from the editable master.

Blender -b --factory-startup --python-exit-code 1 -P Tools/baiyin_lod.py
No writes to Art, UE content, the full-resolution FBX or its import manifest.
"""
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

root = Path(__file__).resolve().parents[1]
out = root/'Saved/Baiyin/mesh'
label = 'SM_BaiyinCypress'
count = 4704


def partition(src):
    """The master uses independent 3-ring triangular twigs and 3x3 sprays."""
    group = list(range(len(src.vertices)))

    def find(i):
        while group[i] != i:
            group[i] = group[group[i]]
            i = group[i]
        return i

    for edge in src.edges:
        a, b = map(find, edge.vertices)
        if a != b:
            group[max(a,b)] = min(a,b)
    islands = {}
    for i in range(len(group)):
        islands.setdefault(find(i), []).append(i)
    slots = {}
    corners = {}
    for f in src.polygons:
        key = find(f.vertices[0])
        slots[key] = f.material_index
        for i in f.loop_indices:
            corners[src.loops[i].vertex_index] = i
    sprays = [v for k,v in islands.items() if slots[k]==1]
    twigs = [v for k,v in islands.items() if slots[k]==0 and len(v)==9]
    assert len(sprays)==count and len(twigs)==1176
    assert all(len(v)==9 and v[-1]-v[0]==8 for v in sprays+twigs)
    other = {i for island in sprays+twigs for i in island}
    return sprays, twigs, corners, other


def scaffold(src, remove, ratio):
    # Collapse only the trunk, buttresses and larger limbs. The finer forks
    # cannot safely be decimated as a whole without moving their end points.
    bm = bmesh.new()
    bm.from_mesh(src)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in sorted(remove)], context='VERTS')
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    data = bpy.data.meshes.new('Scaffold')
    bm.to_mesh(data)
    bm.free()
    temp = bpy.data.objects.new('Scaffold', data)
    bpy.context.scene.collection.objects.link(temp)
    decimate = temp.modifiers.new('Limb reduction','DECIMATE')
    decimate.ratio = ratio
    decimate.use_collapse_triangulate = True
    evaluated = temp.evaluated_get(bpy.context.evaluated_depsgraph_get())
    reduced = bpy.data.meshes.new_from_object(evaluated)
    # The last collapse on a capped island may leave an opposite pair
    # sharing all three indices. Strip duplicates before copying loop data.
    reduced.validate()
    reduced.update()
    bpy.data.objects.remove(temp, do_unlink=True)
    bpy.data.meshes.remove(data)
    return reduced


def build(src, pieces, level):
    sprays, twigs, corner, remove = pieces
    body = scaffold(src, remove, .545 if level==1 else .175)
    pos = [v.co.copy() for v in body.vertices]
    for point in pos:
        point.z = max(0.,point.z)
    faces = [tuple(f.vertices) for f in body.polygons]
    frame = BVHTree.FromPolygons(pos,faces)
    uv = [tuple(l.uv) for l in body.uv_layers[0].data]
    colors = [tuple(l.color) for l in body.color_attributes['Col'].data]
    assert all(len(f)==3 for f in faces)
    print('JC_BAIYIN_SCAFFOLD',level,len(pos),len(faces))
    bpy.data.meshes.remove(body)
    tint = src.color_attributes['Col'].data
    tex = src.uv_layers[0].data
    points = src.vertices

    # Two joined triangular cones preserve each actual bend and both joints.
    # At distance use two opposite narrow strips on just the finest twigs.
    # A slight thickness at the knee separates their faces. The main forks
    # keep a three-sided section for a continuous silhouette from every angle.
    gaps = []
    for twig in twigs:
        a = len(pos)
        p = [points[i].co.copy() for i in twig]
        begin = (p[0]+p[1]+p[2])/3.
        end = (p[6]+p[7]+p[8])/3.
        dye = tuple(tint[corner[twig[4]]].color)
        knee = (p[3]+p[4]+p[5])/3.
        radius = (p[3]-knee).length
        fine = (p[0]-begin).length<1.4
        if not fine:
            # The coarser parent may stop fractionally short of its old cap.
            # Move only the buried root of this offshoot, leaving the elbow
            # and terminal bud fixed. Preserve points already inside the bole.
            hit, normal, _, gap = frame.find_nearest(begin)
            outside = (begin-hit).dot(normal)>0
            gaps.append(gap if outside else 0.)
            if outside:
                begin = hit-normal*.06
        if level==2 and fine:
            cross = (p[3]-knee)*1.33
            offset = cross.cross(end-begin).normalized()*(.13*radius)
            pos.extend([begin,end])
            for sign in (-1,1):
                b = len(pos)
                pos.extend([knee+(offset+cross)*sign,knee+(offset-cross)*sign])
                faces.extend(((a,b,b+1),(a+1,b+1,b)))
                uv.extend(((.02,0.),(0.,.22),(.04,.22),(.02,.43),(.04,.22),(0.,.22)))
                colors.extend([dye]*6)
            continue
        pos.extend([begin,*p[3:6],end])
        for j in range(3):
            b,c = a+1+j,a+1+(j+1)%3
            faces.extend(((a,b,c),(a+4,c,b)))
            x,y = j/32.,(j+1)/32.
            uv.extend((((x+y)*.5,0.),(x,.22),(y,.22),
                       ((x+y)*.5,.43),(y,.22),(x,.22)))
            colors.extend([dye]*6)

    assert len(gaps)==294
    print('JC_BAIYIN_FORK_ROOTS',len(gaps),'largest fit',max(gaps))
    wood = len(faces)
    anchors = []
    normals = [(0.,0.,0.)]*len(uv)
    # Keep each original UV orientation, including mirrored sprays. The
    # middle rib is retained at LOD1. At LOD2 the root pair is centred on
    # its original stem so removing the folded rib never detaches a spray.
    for spray in sprays:
        k = len(pos)
        anchors.append(points[spray[1]].co.copy())
        if level==1:
            idx = (0,1,2,6,7,8)
            tris = ((0,1,4),(0,4,3),(1,2,5),(1,5,4))
        else:
            idx = (0,2,6,8)
            tris = ((0,1,3),(0,3,2))
        pos.extend(points[spray[i]].co.copy() for i in idx)
        if level==2:
            offset = anchors[-1]-(pos[k]+pos[k+1])*.5
            pos[k] += offset
            pos[k+1] += offset
        for tri in tris:
            faces.append(tuple(k+i for i in tri))
            for j in tri:
                loop = corner[spray[idx[j]]]
                colors.append(tuple(tint[loop].color))
                uv.append(tuple(tex[loop].uv))
                normals.append(tuple(src.corner_normals[loop].vector))

    name = label+'_LOD'+str(level)
    data = bpy.data.meshes.new(name)
    data.from_pydata(pos, [], faces)
    data.update()
    assert not data.validate(verbose=True)
    for mat in src.materials:
        data.materials.append(mat)
    data.polygons.foreach_set('material_index',[0]*wood+[1]*(len(faces)-wood))
    data.polygons.foreach_set('use_smooth',[True]*len(faces))
    data.set_sharp_from_angle(angle=1.01)
    data.uv_layers.new(name='Cloth').data.foreach_set('uv',[a for pair in uv for a in pair])
    attr = data.color_attributes.new(name='Col',type='BYTE_COLOR',domain='CORNER')
    attr.data.foreach_set('color',[a for rgba in colors for a in rgba])
    data.normals_split_custom_set(normals)
    data.update()
    obj = bpy.data.objects.new(name,data)
    bpy.context.scene.collection.objects.link(obj)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    path = out/(name+'.fbx')
    bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},
        axis_forward='-Y',axis_up='Z',colors_type='LINEAR',
        mesh_smooth_type='FACE',use_triangles=False)
    return path, pos, wood, anchors, len(faces)


def check(path, pos, wood, anchors, total):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.scale_length=.01
    bpy.ops.import_scene.fbx(filepath=str(path),colors_type='LINEAR')
    obj = bpy.data.objects[path.stem]
    mesh = obj.data
    assert tuple(m.name for m in mesh.materials)==('Rind','Spray')
    assert mesh.has_custom_normals and len(mesh.color_attributes)==1 and len(mesh.uv_layers)==1
    assert len(mesh.vertices)==len(pos) and len(mesh.polygons)==total
    assert sum(p.material_index==0 for p in mesh.polygons)==wood
    assert min(p.area for p in mesh.polygons)>1e-7
    mesh.calc_tangents()
    assert all(c.tangent.length>.1 and c.bitangent.length>.1 for c in mesh.loops)
    coords = [obj.matrix_world@v.co for v in mesh.vertices]
    deviation = max((p-v).length for p,v in zip(coords,pos))
    assert deviation < .01
    tree = BVHTree.FromPolygons(coords,[tuple(p.vertices) for p in mesh.polygons if not p.material_index])
    largest = max(tree.find_nearest(v)[-1] for v in anchors)
    assert largest<3.
    stride = 4 if path.stem.endswith('1') else 2
    assert total-wood == len(anchors)*stride
    sprays = [p for p in mesh.polygons if p.material_index]
    layer = mesh.uv_layers[0].data
    for i, anchor in enumerate(anchors):
        sample = {}
        for p in sprays[i*stride:(i+1)*stride]:
            for j in p.loop_indices:
                sample[tuple(layer[j].uv)] = coords[mesh.loops[j].vertex_index]
        assert len(sample)==stride+2
        base = sample[(.5,0.)] if stride==4 else .5*(sample[(0.,0.)]+sample[(1.,0.)])
        assert (base-anchor).length<.01
        assert (1.,1.) in sample and (0.,1.) in sample
    print('JC_BAIYIN_LOD',path.stem,'tris',total,'Rind',wood,'Spray',total-wood,
          'vertices',len(pos),'Z',min(v.z for v in coords),max(v.z for v in coords),
          'max anchor depth',largest,'FBX deviation',deviation)


if __name__=='__main__':
    out.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.open_mainfile(filepath=str(root/'Art/JinCi_BaiyinCypress.blend'))
    src = bpy.data.objects[label].data
    assert sum(len(f.vertices)-2 for f in src.polygons)==69038
    pieces = partition(src)
    products = [build(src,pieces,lod) for lod in (1,2)]
    for product in products:
        check(*product)

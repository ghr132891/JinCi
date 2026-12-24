"""Split the two courtyard floor meshes in Blender without writing the original scene."""
from pathlib import Path
import json
import sys
import bpy
import numpy as np

root=Path(__file__).resolve().parents[1]
patch='--tairang' in sys.argv
north='--donggen' in sys.argv
east=north or patch or '--genzuo' in sys.argv
qiangyin='--qiangyin' in sys.argv
qinggen=qiangyin or '--qinggen' in sys.argv
bailuo=qinggen or '--bailuo' in sys.argv
zhiya=bailuo or '--zhiya' in sys.argv
xiye=zhiya or '--xiye' in sys.argv
genpan=xiye or '--genpan' in sys.argv
if genpan:
    sys.path.insert(0,str(root/'Tools'))
    from genpan import Bed,sites,finish_layers
    roots=sites(south=bailuo,wall=qiangyin)
    sectors=(5,) if bailuo else range(3)
    beds={i:Bed(wind=xiye) for i in sectors}
    if zhiya: wood={i:Bed() for i in sectors}
    if xiye: shrubs={i:Bed() for i in sectors}
if east:
    assert not genpan
    sys.path.insert(0,str(root/'Tools'))
    import genzuo
out=root/('Saved/Donggen/mesh' if north else 'Saved/Tairang/mesh' if patch else 'Saved/Genzuo/mesh' if east else 'Saved/Qiangyin/mesh' if qiangyin else 'Saved/Qinggen/mesh' if qinggen else 'Saved/Bailuo/mesh' if bailuo else 'Saved/Zhiya/mesh' if zhiya else 'Saved/Xiye/mesh' if xiye else 'Saved/Genpan/mesh' if genpan else 'Saved/Fenting')
out.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='DESELECT')


def read(seq, key, width=1, dtype=np.int32):
    data = np.empty(len(seq)*width,dtype=dtype)
    seq.foreach_get(key,data)
    return data.reshape((-1,width)) if width>1 else data


def components(mesh, points):
    # Repeatedly join edge endpoints to the lowest index of their component.
    # A blade, frond or rock touching a boundary always belongs to just one tile.
    edges=read(mesh.edges,'vertices',2)
    parent=np.arange(len(points),dtype=np.int32)
    while True:
        a,b=parent[edges].T
        if np.array_equal(a,b):
            break
        np.minimum.at(parent,np.maximum(a,b),np.minimum(a,b))
        parent=parent[parent]
    x,y=points[parent,:2].T
    return (np.searchsorted([-2400.,2400.],x)*3+np.searchsorted([-2400.,2400.],y))


def partition(name):
    obj=bpy.data.objects[name]
    assert obj.matrix_world.is_identity
    src=obj.data
    points=read(src.vertices,'co',3,np.float32)
    groups=components(src,points)
    loops=read(src.loops,'vertex_index')
    starts=read(src.polygons,'loop_start')
    size=read(src.polygons,'loop_total')
    materials=read(src.polygons,'material_index')
    colors=read(src.color_attributes['Col'].data,'color',4,np.float32)
    uv=read(src.uv_layers['Surface'].data,'uv',2,np.float32)
    normals=read(src.corner_normals,'vector',3,np.float32)
    tiles=groups[loops[starts]]
    assert np.array_equal(groups[loops],np.repeat(tiles,size))
    if xiye:
        assert uv[:,0].max()<39
    if genpan and name=='SM_Garden_Layers':
        keep=finish_layers(src,points,loops,starts,size,materials,colors,roots)
        if xiye:
            if zhiya:
                from zhiya import bend
                bend(wood,shrubs,src,points,loops,starts,size,materials,colors,tiles,keep,south=bailuo)
            from xiye import reshape
            reshape(shrubs,src,points,loops,starts,size,materials,colors,tiles,keep,south=bailuo)
        assert np.all(np.isin(tiles[~keep],sectors))
    if east:
        assert uv[:,0].max()<39
        if north:
            if name=='SM_Garden_Layers':
                import donggen
                keep,understory=donggen.replace(src,points,loops,starts,size,materials,colors,tiles)
        elif name=='SM_Undergrowth': keep=genzuo.select(tiles)
        elif patch:
            import tairang
            keep,understory=tairang.replace(src,points,loops,starts,size,materials,colors,tiles)
    for tile in np.unique(tiles):
        faces=tiles==tile
        if east:
            if north:
                if tile!=6: continue
                if name=='SM_Garden_Layers': faces &= keep
            elif tile!=8: continue
            elif name=='SM_Undergrowth' or patch: faces &= keep
        if genpan:
            if tile not in sectors: continue
            if name=='SM_Undergrowth':
                assert np.all(np.isin(tiles[np.isin(np.arange(len(tiles))//952,list(roots))],sectors))
                faces &= ~np.isin(np.arange(len(tiles))//952,list(roots))
            else:
                faces &= keep
        corners=np.repeat(faces,size)
        vertices,indices=np.unique(loops[corners],return_inverse=True)
        slots,mat=np.unique(materials[faces],return_inverse=True)
        yield int(tile),(points[vertices],indices.astype(np.int32),size[faces],
                         [src.materials[i] for i in slots],mat,colors[corners],uv[corners],normals[corners])


    if (north or patch) and name=='SM_Garden_Layers': yield (6 if north else 8),understory


parts={}
for source in ('SM_Undergrowth','SM_Garden_Layers'):
    for tile,part in partition(source):
        parts.setdefault(tile,[]).append(part)

if genpan:
    for i,(center,radius) in roots.items():
        tile=5 if bailuo else int(np.searchsorted([-2400.,2400.],center.y))
        beds[tile].grow(i,center,radius,fine=qinggen,wall=qiangyin and i>=34)
    for i,bed in beds.items():
        parts[i].append(bed.chunk(south=bailuo,wall=qiangyin))
        if zhiya: parts[i].append(wood[i].chunk(wood=True,south=bailuo))
        if xiye: parts[i].append(shrubs[i].chunk(shrub=True,south=bailuo))

if east and not north: parts[8].append(genzuo.build())
manifest={}
for tile,chunks in sorted(parts.items()):
    name=f'SM_Donggen_{tile}' if north else f'SM_Tairang_{tile}' if patch else f'SM_Genzuo_{tile}' if east else f'SM_Qiangyin_{tile}' if qiangyin else f'SM_Qinggen_{tile}' if qinggen else f'SM_Bailuo_{tile}' if bailuo else f'SM_Zhiya_{tile}' if zhiya else f'SM_Xiye_{tile}' if xiye else f'SM_Genpan_{tile}' if genpan else f'SM_Fenting_{tile}'
    mesh=bpy.data.meshes.new(name)
    indices=[]
    materials=[]
    base=0
    for xyz,idx,_,slots,mat,*_ in chunks:
        indices.append(idx+base)
        base+=len(xyz)
        for m in slots:
            if m.name not in mesh.materials:
                mesh.materials.append(m)
        lookup=np.array([mesh.materials.find(m.name) for m in slots],dtype=np.int32)
        materials.append(lookup[mat])
    def combine(i):
        return np.concatenate([c[i] for c in chunks])
    xyz,size,colors,uv=map(combine,(0,2,5,6))
    normals=np.concatenate([c[7] for c in chunks if c[7] is not None])
    indices=np.concatenate(indices)
    materials=np.concatenate(materials)
    mesh.vertices.add(len(xyz))
    mesh.vertices.foreach_set('co',xyz.ravel())
    mesh.loops.add(len(indices))
    mesh.loops.foreach_set('vertex_index',indices)
    mesh.polygons.add(len(size))
    mesh.polygons.foreach_set('loop_start',(size.cumsum()-size).astype(np.int32))
    mesh.polygons.foreach_set('material_index',materials)
    mesh.update(calc_edges=True)
    mesh.polygons.foreach_set('use_smooth',np.ones(len(size),dtype=bool))
    mesh.set_sharp_from_angle(angle=1.14)
    mesh.update()
    mesh.color_attributes.new(name='Col',type='BYTE_COLOR',domain='CORNER').data.foreach_set('color',colors.ravel())
    mesh.uv_layers.new(name='Surface').data.foreach_set('uv',uv.ravel())
    assert np.array_equal(read(mesh.vertices,'co',3,np.float32),xyz)
    assert np.array_equal(read(mesh.loops,'vertex_index'),indices)
    assert np.array_equal(read(mesh.polygons,'material_index'),materials)
    assert np.array_equal(read(mesh.uv_layers['Surface'].data,'uv',2,np.float32),uv)
    stored=read(mesh.color_attributes['Col'].data,'color',4,np.float32)
    assert np.array_equal(stored[:len(normals)],colors[:len(normals)])
    if genpan or east:
        # Only new corners undergo their first linear -> 8-bit sRGB conversion.
        assert np.allclose(stored[len(normals):],colors[len(normals):],atol=.0045)
    assert np.allclose(read(mesh.corner_normals,'vector',3,np.float32)[:len(normals)],normals,atol=1e-5)
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    assert bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH'},
        axis_forward='-Y',axis_up='Z',colors_type='LINEAR',mesh_smooth_type='FACE',use_triangles=True)=={'FINISHED'}
    obj.select_set(False)
    ue=xyz*np.array([1,-1,1])
    manifest[name]=dict(triangles=len(mesh.loop_triangles),slots=[m.name for m in mesh.materials],
                        bounds=[ue.min(0).tolist(),ue.max(0).tolist()])
    print('JC_DONGGEN' if north else 'JC_TAIRANG' if patch else 'JC_GENZUO' if east else 'JC_QIANGYIN' if qiangyin else 'JC_QINGGEN' if qinggen else 'JC_BAILUO' if bailuo else 'JC_ZHIYA' if zhiya else 'JC_XIYE' if xiye else 'JC_GENPAN' if genpan else 'JC_FENTING',name,len(mesh.loop_triangles),len(mesh.materials),flush=True)
total=sum(spec['triangles'] for spec in manifest.values())
if north:
    assert set(manifest)=={'SM_Donggen_6'} and total==53646,total
elif patch:
    assert set(manifest)=={'SM_Tairang_8'} and total==75690,total
elif east:
    assert set(manifest)=={'SM_Genzuo_8'} and total==59558,total
elif qiangyin:
    assert set(manifest)=={'SM_Qiangyin_5'} and total==106699,total
elif qinggen:
    assert set(manifest)=={'SM_Qinggen_5'} and total==77448,total
elif bailuo:
    assert set(manifest)=={'SM_Bailuo_5'} and total==56183,total
elif zhiya:
    assert len(manifest)==3 and total==143403+204*(104-26+3*8)+1020*(52-8),total
elif xiye:
    assert len(manifest)==3 and 104819+4*6120<=total<=104819+8*6120,total
elif genpan:
    assert len(manifest)==3 and total<=105897,total
else:
    assert total==277691
(out/('parts.json' if genpan or east else 'tiles.json')).write_text(json.dumps(manifest,indent=2)+'\n')

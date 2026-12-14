"""Read-only. blender -b --disable-autoexec Art/JinCi_Altar.blend --python-exit-code 1 -P Tools/altar_check.py

Alternatively pass the source as -- path/to/Altar.blend after this script.
Use --strict after -- to reject same-shell BVH intersections on publication.
All distances below are centimetres relative to Lotus::Center.
"""
from itertools import combinations
from math import radians, cos, sin
from pathlib import Path
import sys

import bpy
import bmesh
import numpy as np
from mathutils.bvhtree import BVHTree

flip = np.array([1., -1., 1.])
# Slot order is significant for mesh_io and the game's material overrides.
slots = dict(Bent=('Lacquer','Skin','Bronze'), Shrine=('Lacquer','Skin','Bronze','Silk'),
             Lattice=('Paper','Lacquer','Skin','Bronze'), Spill=('Cascade',))
# Allow small finishing changes while retaining the bearing/clearance envelope.
limits = dict(Bent=((-137,-45,-16),(137,228,200)), Shrine=((1353.5,-1089,82),(1484,1089,658.5)),
              Lattice=((-152.5,-11,-114),(152.5,13,114)), Spill=((-1550,-84,-4),(1550,4,51)))


def read(items, field, width, dtype=np.float32):
    a = np.empty(len(items)*width, dtype)
    items.foreach_get(field, a)
    return a.reshape(-1, width)


def solids(mesh, xyz, tri):
    """Test each disconnected timber, appliqué or droplet on its own."""
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        assert all(v.is_manifold for v in bm.verts), (mesh.name,'non-manifold vertex')
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges), (mesh.name,'open or reversed edge')
        ids = np.full(len(xyz), -1, np.int32)
        seeds = []
        for v in bm.verts:
            if ids[v.index] >= 0:
                continue
            stack = [v]
            ids[v.index] = len(seeds)
            while stack:
                p = stack.pop()
                for e in p.link_edges:
                    q = e.other_vert(p)
                    if ids[q.index] < 0:
                        ids[q.index] = len(seeds)
                        stack.append(q)
            seeds.append(v.index)
    finally:
        bm.free()
    group = ids[tri[:,0]]
    # Recenter before the determinant. Keep Blender winding until after
    # computing the signed volume, since conversion to UE reflects Y.
    a,b,c = (xyz[tri] - xyz[seeds][group,None]).transpose(1,0,2)
    area2 = np.linalg.norm(np.cross(b-a,c-a),axis=1)
    assert area2.min() > 1e-8, (mesh.name,'flat triangle',area2.argmin())
    vol = np.bincount(group, weights=np.einsum('ij,ij->i',a,np.cross(b,c)) / 6.)
    assert len(vol)==len(seeds) and vol.min()>1e-6, (mesh.name,'volume',vol.argmin(),vol.min())
    # Surface joins between separate solids are intentional. Report non-adjacent
    # triangle crossings within one solid separately from edge manifoldness.
    tree = BVHTree.FromPolygons(xyz,tri,all_triangles=True)
    pairs = [(i,j) for i,j in tree.overlap(tree)
             if i<j and group[i]==group[j] and not set(tri[i]).intersection(tri[j])]
    print('JC_ALTAR_SOLID', mesh.name, 'triangles',len(tri),'closed',len(vol),
          'min_cm3',round(vol.min(),5),'self_pairs',len(pairs), flush=True)
    if pairs:
        hit = xyz[tri[[i for i,j in pairs]]].mean(axis=1)*flip
        print('JC_ALTAR_RISK',mesh.name,'shells',sorted({int(group[i]) for i,j in pairs}),
              'min',hit.min(0).round(2),'max',hit.max(0).round(2),flush=True)
    return ids,len(pairs)


def part(name, mesh):
    xyz = read(mesh.vertices,'co',3).astype(np.float64)
    tri = read(mesh.loop_triangles,'vertices',3,np.int32)
    assert len(tri) and np.isfinite(xyz).all()
    assert tuple(m.name for m in mesh.materials)==slots[name], mesh.name
    assert set(p.material_index for p in mesh.polygons)==set(range(len(slots[name]))), mesh.name
    col = mesh.color_attributes['Col']
    assert col.domain=='CORNER' and col.data_type=='BYTE_COLOR'
    dye = read(col.data,'color',4)
    uv = read(mesh.uv_layers.active.data,'uv',2)
    assert len(dye)==len(uv)==len(mesh.loops)
    assert np.isfinite(uv).all() and np.ptp(uv,axis=0).min()>.1
    assert np.isfinite(dye).all() and (dye[:,3]==1).all() and np.ptp(dye[:,:3],axis=0).min()>.01
    ids,risks = solids(mesh,xyz,tri)
    xyz *= flip
    np.testing.assert_allclose([xyz.min(0),xyz.max(0)],limits[name],atol=2,rtol=0,err_msg=name)
    if name=='Spill':
        spill(xyz[ids==np.bincount(ids).argmax()])
    return xyz,tri,risks


def spill(sheet):
    # Isolate the connected sheet. Flecks and spray must not mask a missing
    # contact. Every X slice from end to end crosses both pool planes.
    x,count = np.unique(sheet[:,0],return_counts=True)
    np.testing.assert_allclose(x,np.arange(-1550,1551,5),atol=.001)
    assert np.all(count==15)
    sections = sheet[np.argsort(sheet[:,0],kind='stable')].reshape(len(x),15,3)
    y,z = sections[:,:,1],sections[:,:,2]
    crest = np.where(y>0,z,-np.inf).max(1)
    toe = z[np.arange(len(y)),y.argmin(1)]
    assert np.all((crest>=50) & (crest<51)) and np.all((toe<0) & (toe>=-5))
    assert np.all(y.min(1)<-35) and np.all(y.min(1)>-90)
    # Sanctum::WaterHeight and LotusStage::Refresh, phase two, both banks.
    # On the rise the 56 cm step may temporarily conceal the lower contact.
    for side in (-1,1):
        for high in (80.001,85,95,105,110):
            low = (high+10)*70/120-10
            sy,sz = .15+.85*((high-80)/30)**.5, (high-low)/50
            edge = side*(450+y*sy)
            level = low+z*sz
            assert np.all(((side*edge>450) & (level>=high)).any(1))
            assert np.all(((side*edge<450) & (level<low)).any(1))
            assert np.all((side*edge>350) & (side*edge<456))
            if high==110:
                assert (level.min(1)<low).all() and low>56
    print('JC_ALTAR_CONTACT sections=%d banks=2 levels=5 lip_min=%.2f toe_max=%.2f' %
          (len(x),crest.min(),toe.max()))


def layout():
    sides = (-1,1)
    return dict(Shrine=[(0,0,0,0)],
                Bent=[(340*i,s*1165,610,180 if s>0 else 0) for s in sides for i in range(-4,5)] +
                     [(s*1452,334*i,610,s*90) for s in sides for i in range(-3,4)],
                Lattice=[(340*i+170,1210*s,486,180 if s>0 else 0) for s in sides for i in range(-4,4)],
                Spill=[(0,450,60,0),(0,-450,60,180)])


def check(strict=False):
    scene = bpy.context.scene
    assert abs(scene.unit_settings.scale_length-.01)<1e-6
    objs = [o for o in scene.objects if o.type=='MESH']
    expected = layout()
    assert len(objs)==sum(map(len,expected.values()))
    boxes = []
    total = placed = risks = 0
    for key,sites in expected.items():
        mesh = bpy.data.meshes['SM_Altar'+key]
        xyz,tri,crossings = part(key,mesh)
        risks += crossings
        total += len(tri)
        refs = [o for o in objs if o.data==mesh]
        assert len(refs)==len(sites), (key,len(refs))
        placed += len(refs)*len(tri)
        for obj in refs:
            assert not obj.parent and not obj.modifiers
            assert tuple(s.material.name for s in obj.material_slots)==slots[key]
            m = np.array(obj.matrix_world)
            pos = m[:3,3]*flip
            site = next((p for p in sites if np.max(abs(pos-p[:3]))<.001),None)
            assert site, (obj.name,pos)
            sites.remove(site)
            a = radians(site[3])
            rot = m[:3,:3]*flip[:,None]*flip
            np.testing.assert_allclose(rot,[[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]],atol=1e-6)
            pts = xyz @ rot.T + pos
            low,high = pts.min(0),pts.max(0)
            assert (np.abs(pts)<=[1550.01,1250,815]).all(),obj.name
            # The shrine and windows sit behind the rear and lateral collision
            # slabs. Corbels can project into the aisle only above the lintels.
            if key=='Shrine':
                assert low[0]>1350 and high[0]<1487 and low[2]>80
            elif key=='Lattice':
                assert np.abs(pts[:,1]).min()>1104 and 367<low[2]<378 and high[2]<601
            elif key=='Bent':
                assert low[2]>=590 and high[2]>=790
            boxes.append((key,obj.name,low,high,pts,tri))
    # Narrow phase only where bounding boxes overlap. Corner arms and the
    # rear seat intentionally meet above the aisle. The full-width pool
    # also wets the bottom of the shrine behind the rear collision plane.
    trees = {}
    joins = {}
    for a,b in combinations(boxes,2):
        if np.any(a[3]<b[2]) or np.any(b[3]<a[2]):
            continue
        for key,name,lo,hi,pts,tri in (a,b):
            if name not in trees:
                trees[name] = BVHTree.FromPolygons(pts,tri,all_triangles=True)
        if trees[a[1]].overlap(trees[b[1]]):
            pair = tuple(sorted((a[0],b[0])))
            if pair==('Shrine','Spill'):
                assert max(a[2][0],b[2][0])>1350 and min(a[3][2],b[3][2])<112
            else:
                assert pair in (('Bent','Bent'),('Bent','Shrine')), (a[1],b[1])
            joins[pair] = joins.get(pair,0)+1
    print('JC_ALTAR_JOINS',joins)
    if strict:
        assert not risks, ('non-adjacent triangle intersections',risks)
    print('JC_ALTAR_GEOMETRY_OK meshes=4 instances=%d triangles=%d placed=%d self_pairs=%d' %
          (len(objs),total,placed,risks))


if __name__=='__main__':
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    files = [arg for arg in args if arg!='--strict']
    if files:
        assert len(files)==1
        path = Path(files[0]).resolve(strict=True)
        bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    check('--strict' in args)

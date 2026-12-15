"""Blender -b --factory-startup --python-exit-code 1 -P Tools/quanting_lily.py
Append -- --publish once to save the editable Art master. UE cm, surface at Z=0.
"""
from math import cos, sin, pi, tau, hypot
from pathlib import Path
from random import Random
import sys

import bpy
import bmesh
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from yuzhao import Stonework, geo
from tingying_lilies import _mix, _colour


PADS = ((-25,-17,13),(14,-29,16),(37,10,18),(-18,28,15))
BUD = (5,20)
OUT = geo.root/'Saved/Quanting/mesh'
UV = {}
PAD_NORMALS = {}


class Lily(Stonework):
    def leaf(self, verts, faces, colors, uv=None):
        dye = dict(zip(verts, colors))
        if uv:
            start = len(geo.faces)
            for i, face in enumerate(faces):
                UV[start+i] = [uv[v] for v in face]
        geo.add(verts, faces, lambda _: lambda x,y,z: dye[(x,y,z)], 'Leaf')


def bloom(g, rng, x, y, bud=False):
    # Each layer has its own cup, edge roll and orientation. The small bud has
    # green sepals curled around the pale inner petals. No coincident tip rows.
    foot = 5.6 if bud else 1.26
    g.tube([(x-1.14,y+.7,-3.4),(x-.32,y+.21,.15),(x,y,foot+.59)],
           [.66,.72,1.16], '5D7739', 'Leaf', n=7)
    g.ell((x,y,foot+.46),(1.73,1.73,1.18),'748441','Leaf',n=10,rings=4)
    if bud:
        # A pale core shows through between the green sepals.
        g.ell((x,y,foot+5.15),(2.04,2.04,4.32),'F9CDAC','Leaf',n=8,rings=4)
    rings = ((5,3.44,8.02,2.31),(5,2.28,9.27,1.74)) if bud else (
        (6,11.7,2.72,3.29),(10,13.9,5.54,3.56),(8,11.4,8.66,3.23),
        (7,8.39,10.87,2.84),(5,5.58,9.32,1.97))
    az = rng.random()*tau
    for i,(count,length,rise,half) in enumerate(rings):
        az += 2.39996
        sepals = i==0
        for j in range(count):
            a = az+tau*j/count+rng.uniform(-.062,.062)
            span = length*rng.uniform(.952,1.043)
            height = rise*rng.uniform(.935,1.048)
            bias, roll = rng.uniform(-.23,.24), rng.uniform(-.37,.37)
            verts, faces, colors, coords = [], [], [], []
            # A separate linear UV patch for each petal drives delicate ribs.
            # Root coordinates are 2..3 in U and 1 in V after FBX import.
            cols = (-1.,0.,1.) if sepals or bud else (-1.,-.57,0.,.57,1.)
            low, mid, tip = map(_colour, ('445C2D','799648','BAC378') if sepals else (
                'E9943A','FFF9EE',rng.choice(('FFA9B6','F28DA9','FFD4CD','FFC0C4'))))
            for k,(t,width) in enumerate(((0.,.222),(.18,.645),(.41,.95),(.59,1.),
                                          (.81,.72),(.94,.318),(1.,0.))):
                radial = (.67+span*sin(pi*.956*t)) if bud else 1.1+(span-1.1)*t
                lift = t if bud else t*(.143+.857*t)-.096*max(0.,(t-.75)/.25)**2
                hue = _mix(low,mid,min(1.,2.27*t))
                hue = _mix(hue,tip,max(0.,(t-.61)/.39)**1.45)
                for s in (cols if width else (0.,)):
                    lateral = s*half*width+roll*sin(pi*t)
                    r = radial-.34*s*s*width
                    h = foot+height*lift+.46*i+width*(.97*s*s+.11*(s==0))+bias*lateral
                    verts.append((x+r*cos(a)-lateral*sin(a),y+r*sin(a)+lateral*cos(a),h))
                    colors.append(tuple(v*(1.-.143*abs(s)) for v in hue))
                    coords.append((2.5+.5*s,t))
                if k:
                    n = len(cols)
                    for l in range(n-1):
                        v = (k-1)*n+l
                        faces.append((v,v+n,v+n+1,v+1) if width else (v,k*n,v+1))
            g.leaf(verts,faces,colors,coords)
    if bud:
        return
    g.ell((x,y,foot+3.25),(2.6,2.6,3.33),'F5A61E','Leaf',n=12,rings=5)
    for j in range(18):
        a = az+tau*j/18
        h = rng.uniform(7.31,8.89)
        path = [(x+r*cos(a),y+r*sin(a),foot+z)
                for r,z in ((1.52,3.),(2.85,h-1.23),(2.91,h-.72),(2.74,h))]
        g.tube(path,[.19,.15,.40,.17],'FFCB27' if j%2 else 'FFE790','Leaf',n=3)


def pad(g, index, x, y, radius):
    # Five arc samples per rib keep the lobes round and leave a narrow band
    # for their raised veins. The cleft stays open right down to the petiole.
    hue = ('8AAA4E','639847','75A555','659849')[index]
    edge, heart, midrib = map(_colour,(hue,'345833','B9BF71'))
    turn = (.73,-.63,2.91,-.92)[index]
    gap = (.108,.159,.094,.133)[index]
    ribs = (9,10,11,10)[index]
    verts, faces, colors = [(x,y,.33)], [], [heart]
    # Independent discs. UV follows the undistorted arc, so veins bend with
    # the geometry and stay continuous at the petiole and either lip.
    center = 4.5+2.*index
    coords = [(center,.5)]
    PAD_NORMALS[len(geo.verts)] = (0.,0.,1.)
    for k in range(ribs*5+1):
        t = (k//5+(0.,.064,.347,.653,.936)[k%5])/ribs
        a = gap+(tau-2.*gap)*t
        cleft = max(0.,1.-min(t,1.-t)*ribs*.96)**2
        outline = 1.-.34*cleft+.025*cos(5*a+index)+.017*sin(8*a+turn)
        for j,f in enumerate((.21,.68,.947,1.)):
            b = a+.081*sin(2*a+turn)*sin(pi*f)
            u = radius*f*(outline*cos(b)-.046)
            v = radius*f*outline*(.89+.09*sin(turn))*sin(b)
            rib = (1.-f**3) if not k%5 else 0.
            z = .33+.118*rib+f*(.134*sin(3.*b+turn)+.24*cos(b+index))
            if f>.68:
                z += (.44+.46*cos(4.*b+index)+.34*cleft)*(.55 if j==2 else 1.)
            verts.append((x+u*cos(turn)-v*sin(turn),y+u*sin(turn)+v*cos(turn),max(.12,z)))
            coords.append((center+.5*f*cos(a),.5+.5*f*sin(a)))
            # Fit a shallow bowl under the ridges. Only the rolled outside
            # edge bends the reflected sky appreciably. Blender mirrors Y.
            slope = .014*f+.126*f**7*(1.+.57*cos(4.*b+index)+.28*cleft)
            nx = -slope*cos(b+turn)+.017*f*sin(3.*b+turn)
            ny = slope*sin(b+turn)+.015*f*cos(2.*b+index)
            PAD_NORMALS[len(geo.verts)+len(verts)-1] = tuple(Vector((nx,ny,1.)).normalized())
            tone = _mix(heart,edge,.76*f+.19)
            tone = _mix(tone,midrib,rib*.055)
            shade = (.73 if j==3 else 1.)*(1.+.065*cos(7.*b+6.*f)+.074*sin(4.*b-8.*f))
            colors.append(tuple(c*shade for c in tone))
            if k:
                h = len(verts)-1
                faces.append((0,h-4,h) if not j else (h-5,h-4,h,h-1))
    g.leaf(verts,faces,colors,coords)
    g.tube([(x-1.44,y+.82,-4.),(x,y,.33)],[.41,.53],heart,'Leaf',n=4)


def build():
    OUT.mkdir(exist_ok=True,parents=True)
    master = geo.root/'Art/JinCi_QuantingLily.blend' if '--publish' in sys.argv else OUT/'Lily.blend'
    if '--publish' in sys.argv and (master.exists() or master.is_symlink()):
        raise FileExistsError(master)
    geo.slots['Leaf'] = geo.slots['Silk'].copy()
    geo.slots['Leaf'].name = 'Leaf'
    geo.joint('QuantingLily',(0,0,0))
    g = Lily()
    rng = Random(29887)
    for index, leaf in enumerate(PADS):
        pad(g,index,*leaf)
    mark = len(geo.verts)
    bloom(g,rng,0,0)
    head = geo.verts[mark:]
    bloom(g,rng,*BUD,bud=True)
    # FBX importer flips V into UE texture coordinates.
    manifest, objects = geo.export_meshes('SM_',OUT,sharp_angle=.85,
                                         corner_uv=lambda part,i:UV.get(i))
    obj = objects['QuantingLily']
    data = obj.data
    # Zero leaves Blender's existing split normal intact on flowers and stems.
    data.normals_split_custom_set([PAD_NORMALS.get(c.vertex_index,(0.,0.,0.))
                                   for c in data.loops])
    data.update()
    # FBX's automatic triangulator discards custom split normals. Prepare a
    # triangulated copy and reapply them, keeping the editable master in quads.
    tri = data.copy()
    bm = bmesh.new()
    bm.from_mesh(tri)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bm.to_mesh(tri)
    bm.free()
    tri.normals_split_custom_set([PAD_NORMALS.get(c.vertex_index,(0.,0.,0.))
                                  for c in tri.loops])
    tri.update()
    obj.data = tri
    obj.select_set(True)
    bpy.ops.export_scene.fbx(filepath=str(OUT/(obj.name+'.fbx')),use_selection=True,
        object_types={'MESH'},axis_forward='-Y',axis_up='Z',colors_type='LINEAR',
        mesh_smooth_type='FACE',use_triangles=False)
    obj.select_set(False)
    obj.data = data
    bpy.data.meshes.remove(tri)
    data.calc_loop_triangles()
    assert all(t.area>1.e-6 for t in data.loop_triangles)
    assert len(data.loop_triangles)==manifest['SM_QuantingLily']['triangles']<4000
    radius = max(hypot(x,y) for x,y,z in geo.verts)
    reach = max(hypot(x,y) for x,y,z in head)
    height = max(z for _,_,z in head)
    assert 55.<radius<66. and 13.<reach<15. and 11.7<height<14.5
    print('JC_LILY_BOUNDS radius=%.2f flower_radius=%.2f flower_height=%.2f'%(radius,reach,height))
    scene = geo.scene
    scene.render.resolution_x,scene.render.resolution_y = 1100,880
    scene.cycles.samples = 6
    scene.world = bpy.data.worlds.new('Open sky')
    scene.world.color = (.48,.56,.65)
    bpy.ops.object.light_add(type='SUN',rotation=(.58,-.76,-.17))
    sun = bpy.context.object.data
    sun.energy,sun.angle = 3.1,.24
    bpy.ops.object.camera_add(location=(-83.,-122.,169.))
    camera = scene.camera = bpy.context.object
    camera.data.type,camera.data.ortho_scale = 'ORTHO',126.
    camera.rotation_euler=(Vector((6.,0.,2.))-camera.location).to_track_quat('-Z','Y').to_euler()
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.overlay.show_overlays=False
            space.shading.color_type='VERTEX'
            space.region_3d.view_distance=125.
            space.region_3d.view_location=(6,0,3)
            space.region_3d.view_rotation=camera.rotation_euler.to_quaternion()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True)


if __name__=='__main__':
    build()

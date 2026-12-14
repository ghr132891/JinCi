"""Geometry, palettes and FBX export shared by pilgrim.py and ritual.py."""
import bpy as b
import json
from pathlib import Path
from mathutils import Vector as V
from math import sqrt,cos,sin,pi,tau,radians
from array import array
from random import Random
root=Path(__file__).resolve().parents[1]
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=.01
scene.render.engine='CYCLES'
scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
rng=Random(891)
parts={}
def colour(h):return tuple((int(h[k:k+2],16)/255)**2.2 for k in (0,2,4))
def value(c,v):return tuple(min(1.,max(0,x*v)) for x in c)
deep,indigo,denim,dusk,teal,jade,celadon,cream,copper,gilt,red,berry,orange,ink,hair,sheen,leather,hide,skin,blush,lip,eye=map(colour,
    '142435 1D3A59 295276 2B4556 126669 309086 90D5BD EFE3C0 AE7040 F3BF64 C93825 7C2025 F77B36 14191E 1A1B26 403244 542E2A 864629 EEB081 D67A5A A54C40 272432'.split())
def channels():
    global slots
    slots={}
    for name,rough,metal in [('Silk',.69,0.),('Bronze',.29,.72),('Skin',.55,0.),('Lacquer',.42,.08)]:
        mat=b.data.materials.new(name)
        mat.use_nodes=True
        nodes=mat.node_tree.nodes
        vc=nodes.new('ShaderNodeVertexColor')
        vc.layer_name='Col'
        vc.location=(-310,330)
        bs=nodes.get('Principled BSDF')
        mat.node_tree.links.new(vc.outputs['Color'],bs.inputs['Base Color'])
        bs.inputs['Roughness'].default_value=rough
        bs.inputs['Metallic'].default_value=metal
        slots[name]=mat
channels()
def joint(name,origin,parent=None):
    global verts,faces,paints
    verts,faces,paints=[],[],[]
    parts[name]=(origin,parent,verts,faces,paints)
def add(p,fs,c,m):
    base=len(verts)
    verts.extend([tuple(pt) for pt in p])
    for i,face in enumerate(fs):
        faces.append(tuple(base+k for k in face))
        paints.append((c(i) if callable(c) else c,m))
def solid(rings,c,m,close=True):
    n=len(rings[0])
    points=[v for ring in rings for v in ring]
    quads=[]
    for k in range(0,len(points)-n,n):
        quads.extend((k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i) for i in range(n))
    if close:quads += [tuple(reversed(range(n))),tuple(range(len(points)-n,len(points)))]
    add(points,quads,c,m)
def loom(profiles,c,m='Silk',n=36,flutes=0.,wave=0.):
    # Ascending z, x y radii, optional x y offsets. Vary the folds along the hem.
    rings=[]
    for k,row in enumerate(profiles):
        z,rx,ry,x,y=(list(row)+[0,0])[:5]
        loop=[]
        for i in range(n):
            a=tau*i/n
            f=1+flutes*(sin(9*a+.028*z)+.32*cos(13*a-.1*z))
            loop.append((x+rx*f*cos(a),y+ry*f*sin(a),z+wave*cos(2*a+.6*k/len(profiles))))
        rings.append(loop)
    solid(rings,c,m)
def ell(p,r,c,m='Silk',n=20,stacks=10):
    x,y,z=p
    a,d,h=r
    rings=[]
    for k in range(stacks+1):
        t=-1.55+3.1*k/stacks
        rings.append([(x+a*cos(t)*cos(i*tau/n),y+d*cos(t)*sin(i*tau/n),z+h*sin(t)) for i in range(n)])
    solid(rings,c,m)
def band(x,y,z,rx,ry,h,c,m='Silk',dr=0,n=32):
    loft=[(z-h*.5,rx,ry,x,y),(z,rx+.18,ry+.18,x,y),(z+h*.5,rx+dr,ry+dr,x,y)]
    loom(loft,c,m,n)
def tube(path,w,c,m='Silk',n=8,closed=False):
    path=list(map(V,path))
    prev=None
    rings=[]
    for i,p in enumerate(path):
        if closed and i==len(path)-1:
            rings.append(rings[0])
            continue
        t=(path[min(i+1,len(path)-1)]-path[i-1 if i else -2 if closed else 0]).normalized()
        if prev is None:prev=t.orthogonal().normalized()
        a=prev.cross(t).normalized()
        prev=t.cross(a)
        r=w[i] if isinstance(w,list) else w
        rings.append([p+(a*cos(k*tau/n)+prev*sin(k*tau/n))*r for k in range(n)])
    solid(rings,c,m,not closed)
def braid(x,y,z,rx,ry,r,c,m='Silk',dz=0,n=40):
    tube([(x+rx*cos(i*tau/n),y+ry*sin(i*tau/n),z+dz*sin(i*tau/n)) for i in range(n+1)],r,c,m,6,True)
def circ(x,y,z,a,d,r,c,m='Bronze',n=36):
    tube([(x,y+a*cos(i*tau/n),z+d*sin(i*tau/n)) for i in range(n+1)],r,c,m,7,True)
def smooth(path,r,c,m='Silk',n=8,steps=4):
    knots=[V((*pt,r[i] if isinstance(r,list) else r)) for i,pt in enumerate(path)]
    output=[]
    for i in range(len(knots)-1):
        a,b0,d,e=knots[max(0,i-1)],knots[i],knots[i+1],knots[min(i+2,len(knots)-1)]
        for j in range(steps):
            t=j/steps
            output.append((2*b0+(d-a)*t+(2*a-5*b0+4*d-e)*t*t+(-a+3*b0-3*d+e)*t**3)*.5)
    output.append(knots[-1])
    tube([v.xyz for v in output],[max(.025,v.w) for v in output],c,m,n)
def plaque(x,y,z,r,sign):
    # Transparent negative space around a small enamel droplet, two crests and a brass frame.
    def point(y0,z0,lift=0):return x+sign*lift,y+y0*r,z+z0*r
    circ(x,y,z,r,r,.11*r,copper)
    circ(x+sign*.08*r,y,z,.96*r,.96*r,.045*r,gilt)
    circ(x,y,z,.79*r,.79*r,.026*r,gilt)
    for a in [0,pi*.5,pi,pi*1.5]:
        ell(point(cos(a),sin(a),.057*r),(.087*r,.145*r,.145*r),gilt,'Bronze',10,6)
    for a in [-.13,-.32,-.51]:
        tube([point(i/10,a+.078*sin(i*.63),.02*r) for i in range(-7,8)],.046*r,celadon,'Lacquer',6)
    loom([(z+.04*r,.056*r,.075*r,x,y),(z+.115*r,.143*r,.19*r,x,y),(z+.23*r,.168*r,.21*r,x,y),(z+.68*r,.015*r,.015*r,x,y)],jade,'Lacquer',16)
    circ(x,y,z+.24*r,.185*r,.21*r,.037*r,gilt)
    tube([point(.05,.24,.155*r),point(.046,.31,.147*r),point(.026,.39,.115*r)],.025*r,cream,'Lacquer',5)


def export_meshes(prefix,out,*,sharp_angle=1.11,corner_uv=None):
    manifest={}
    objects={}
    for part,(origin,parent,vs,fs,paint) in parts.items():
        name=prefix+part
        ox,oy,oz=origin
        local=[(x-ox,y-oy,z-oz) for x,y,z in vs]
        data=b.data.meshes.new(name)
        data.from_pydata([(x,-y,z) for x,y,z in local],[],[f[::-1] for f in fs])
        data.update()
        assert not data.validate(verbose=True), name
        data.polygons.foreach_set('use_smooth',[True]*len(fs))
        data.set_sharp_from_angle(angle=sharp_angle)
        attr=data.color_attributes.new(name='Col',type='BYTE_COLOR',domain='CORNER')
        pigments=array('f')
        uv=array('f')
        index=array('i')
        names=[]
        for poly,f,(c,m) in zip(data.polygons,fs,paint):
            if m not in names:names.append(m)
            index.append(names.index(m))
            k=max(range(3),key=lambda idx:abs(poly.normal[idx]))
            a,d=((1,2),(0,2),(0,1))[k]
            coords=corner_uv(part,poly.index) if corner_uv else None
            for corner,vi in enumerate(reversed(f)):
                x,y,z=vs[vi]
                gain=1
                if m=='Silk':
                    gain+=.073*sin(z*.64+.35*y)+.051*cos(x*.43-.15*z)
                pigments.extend((*value(c(x,y,z) if callable(c) else c,gain),1))
                uv.extend(coords[-1-corner] if coords else (vs[vi][a]/38.,vs[vi][d]/38.))
        for m in names:data.materials.append(slots[m])
        data.polygons.foreach_set('material_index',index)
        attr.data.foreach_set('color',pigments)
        data.uv_layers.new(name='Cloth').data.foreach_set('uv',uv)
        data.update()
        obj=b.data.objects.new(name,data)
        scene.collection.objects.link(obj)
        objects[part]=obj
        obj.select_set(True)
        b.context.view_layer.objects.active=obj
        b.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH'},
            axis_forward='-Y',axis_up='Z',colors_type='LINEAR',mesh_smooth_type='FACE',use_triangles=True)
        obj.select_set(False)
        if parent:
            obj.parent=objects[parent]
            a,d,h=parts[parent][0]
            obj.location=(ox-a,d-oy,oz-h)
        else:obj.location=(ox,-oy,oz)
        tris=sum(len(f)-2 for f in fs)
        print('PILGRIM_PART',part,len(vs),names,tris,flush=True)
        manifest[name]=dict(parent=parent,origin=origin,slots=names,triangles=tris,
            bounds=[[bound(col) for col in zip(*local)] for bound in (min,max)])
    (out/'parts.json').write_text(json.dumps(manifest,indent=2))
    return manifest,objects

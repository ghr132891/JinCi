"""Blender source for the court's flooded and exposed Fish Pond.
Run blender -b --factory-startup --python-exit-code 1 -P Tools/yuzhao.py
Add -- --publish to save the editable master once. Coordinates in UE cm.
"""
from math import cos, sin, pi, tau
from pathlib import Path
from random import Random
import sys
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import pilgrim_shapes as geo
import yuzhao_piers as piers
import yuzhao_shore as shore
import yuzhao_lilies as lilies


def pigment(c):
    if callable(c):
        return lambda i: pigment(c(i))
    return geo.colour(c) if isinstance(c,str) else c


class Stonework:
    def add(self,verts,faces,c,m):
        geo.add(verts,faces,pigment(c),m)

    def box(self,center,size,c,m,bevel=0):
        x,y,z=center
        w,d,h=[a*.5 for a in size]
        a=min(bevel,min(w,d,h)*.83)
        if not a:
            loops=[[(x-w,y-d,z+k),(x+w,y-d,z+k),(x+w,y+d,z+k),(x-w,y+d,z+k)] for k in (-h,h)]
        else:
            def ring(k,t):
                u,v=w-t,d-t
                b=a-.62*t
                return [(x+i,y+j,z+k) for i,j in
                        [(-u+b,-v),(u-b,-v),(u,-v+b),(u,v-b),(u-b,v),(-u+b,v),(-u,v-b),(-u,-v+b)]]
            loops=[ring(-h,a),ring(-h+a,0),ring(h-a,0),ring(h,a)]
        geo.solid(loops,pigment(c),m)

    def col(self,x,y,z0,z1,r,c,m,n=8,phase=0):
        r0,r1=r if isinstance(r,(tuple,list)) else (r,r)
        geo.solid([[(x+d*cos(phase+tau*j/n),y+d*sin(phase+tau*j/n),z) for j in range(n)]
                   for d,z in [(r0,z0),(r1,z1)]],pigment(c),m)

    def beam(self,a,b,width,height,c,m):
        t=(Vector(b)-Vector(a)).normalized()
        u=Vector((0,0,1)).cross(t).normalized()
        if u.length<.9:
            u=Vector((0,1,0))
        v=t.cross(u)
        geo.solid([[Vector(pt)+i*width*.5*u+j*height*.5*v for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
                   for pt in (a,b)],pigment(c),m)

    def tube(self,points,radii,c,m,n=7):
        geo.tube(points,list(radii) if isinstance(radii,tuple) else radii,pigment(c),m,n)

    def ell(self,center,radii,c,m,n=10,rings=5):
        geo.ell(center,radii,pigment(c),m,n,rings)


def rails(g):
    """Open bays follow the old parapet runs exactly. Keep all four landings."""
    def rail(x,y,length,sw=False):
        count=round(length/189)
        span=length/count
        def at(u,v,z):
            return (x-v,y+u,z) if sw else (x+u,y+v,z)
        def bar(u,z,w,d,h,c,m='Wood',b=0):
            g.box(at(u,0,z),(d,w,h) if sw else (w,d,h),c,m,b)
        bar(0,10,length,33,18,'746F61','Stone',1.5)
        bar(0,21,length,36,6,'ABA898','Stone',1.3)
        bar(0,30,length,11,10,'703429','Wood',1.1)
        bar(0,79,length,12,9,'913724','Wood',1.1)
        bar(0,85,length,14,3,'BC8B52','Paint',.6)
        bar(0,91,length+10,17,10,'9F3D2B','Wood',1.8)
        for i in range(count+1):
            t=span*i-length/2
            side=i in (0,count)
            bar(t,15,37,37,26,'888678','Stone',2)
            bar(t,30,28,28,9,'B6AF95','Stone',1.4)
            bar(t,67,20,20,69,'9B3929' if not side else '732A21','Wood',1.6)
            for z in (38,78,98):
                bar(t,z,22,22,4,'285653','Paint',.6)
                bar(t,z+2.6,22.4,22.4,1.3,'BA935D','Metal')
            ax,ay,_=at(t,0,0)
            for a,b,r,c,m in [(99,104,(15,17),'62281C','Wood'),(104,107,(17,12),'BD8D52','Metal'),
                              (107,112,(12,8),'39625A','Paint'),(112,115,(8,9),'C49555','Metal'),
                              (115,121,(9,3),'9B6441','Metal')]:
                g.col(ax,ay,a,b,r,c,m,8,pi/8)
            if i==count:
                continue
            # A pair of crossed braces behind the diamond and two short stiles.
            mid=t+span/2
            for s in (-1,1):
                e=mid+s*span*.347
                bar(e,55,6,9,43,'8B3324','Wood')
                for h in (34,76):
                    g.beam(at(e,0,h),at(mid,0,55),7,7,'943A26','Wood')
                bar(mid+s*span*.426,55,4,6,43,'345A52','Paint')
            for s in (-1,1):
                for k in (-1,1):
                    g.beam(at(mid,s*4,55+18*k),at(mid+22,s*4,55),4,4.4,'C09760','Metal')
                    g.beam(at(mid,s*4,55+18*k),at(mid-22,s*4,55),4,4.4,'C09760','Metal')
            bar(mid,55,13,13,14,'3D7266','Paint',1.5)
            g.ell(at(mid,0,55),(9,5,5) if sw else (5,9,5),'D6A762','Metal',8,4)
    for i in (-1,1):
        for j in (-1,1):
            rail(i*812,j*292,748)
            rail(i*2344,j*292,1220)
        rail(i*292,1488,2080,True)
        rail(i*292,-701,545,True)


def deck(g):
    rng=Random(411)
    def pave(x,y,n,m):
        for i in range(n):
            for j in range(m):
                # A slight worn crown above the solid, walkable slab.
                c=rng.choice(('A49D8D','ACA999','A8A496','98978C','ABA798','999C93'))
                g.box((x+150*i,y+100*j,-2.6+rng.uniform(-.27,.27)),(149.1,99.2,10),c,'Stone',1.04)
    pave(-2925,-250,40,6)
    pave(-225,355,4,26)
    pave(-225,-945,4,7)
    for s in (-1,1):
        for i in range(14):
            g.box((s*(495+184*i),0,3),(182,6,2.2),'686852','Stone')
        for i in range(8):
            y=-1115-i*244
            g.box((s*329,y,14),(64,242,25),'8A887F','Stone',1.8)
            g.box((s*329,y,62),(29,237,71),'777870','Stone',2.1)
            g.box((s*329,y,95),(43,240,18),'ADAA98','Stone',2.2)
    # Bronze-and-stone lotus rosette. Inset pairs of veins mark the cardinal paths.
    for h,r,c,m in [(4,424,'68695E','Stone'),(6,413,'B0AA97','Stone'),
                    (7,383,'796648','Metal'),(8,375,'52615B','Stone'),
                    (9,343,'AE8D59','Metal'),(10,338,'767C70','Stone'),
                    (11,308,'56645F','Stone')]:
        g.col(0,0,2,h,r,c,m,96)
    for i in range(16):
        a=i*pi/8
        def pt(d,w,z):
            return (cos(a)*d-sin(a)*w,sin(a)*d+cos(a)*w,z)
        for layer in (0,1):
            length=295-i%2*39-10*layer
            width=40-i%2*8-6*layer
            z=11.4+.62*layer
            verts=[pt(d,w,z) for d,w in [(59,0),(119,-width*.56),(199,-width),
                        (length-32,-width*.46),(length,0),(length-32,width*.46),(199,width),(119,width*.56)]]
            verts.append(pt(183,0,z+.35))
            g.add(verts,[(j,(j+1)%8,8) for j in range(8)],
                  ('889686' if i%2 else '46756D') if layer else 'C89D62','Stone' if layer else 'Metal')
        g.beam(pt(82,0,12.6),pt(length-23,0,12.6),2.5,.68,'C2A573','Metal')
        for j in (-1,1):
            g.beam(pt(344,0,9),pt(359,23*j,9),3,1,'BA9B64','Metal')
            g.beam(pt(359,23*j,9),pt(377,0,9),3,1,'BA9B64','Metal')
        g.beam(pt(383,0,6.1),pt(422,0,6.1),2.7,.9,'625846','Stone')
    for r,h,c in [(91,13,'82603D'),(84,13.6,'C2A264'),(79,14,'36655E'),(48,14.5,'AA814C'),(36,15,'D6AD6D')]:
        g.col(0,0,10,h,r,c,'Metal',48)


def main():
    out=geo.root/'Saved/Yuzhao/mesh'
    out.mkdir(exist_ok=True,parents=True)
    master=geo.root/'Art/JinCi_YuZhao.blend' if '--publish' in sys.argv else out/'study.blend'
    if '--publish' in sys.argv and master.exists():
        raise FileExistsError(master)
    for label,source in [('Stone','Silk'),('Leaf','Silk'),('Wood','Silk'),('Paint','Lacquer'),('Metal','Bronze')]:
        mat=geo.slots[source].copy()
        mat.name=label
        geo.slots[label]=mat
    g=Stonework()
    for part,build in [('Piers',piers.build),('Rails',rails),('Deck',deck),('Bank',shore.build),('Lilies',lilies.build)]:
        geo.joint('YuZhao'+part,(0,0,0))
        build(g)
    manifest,objects=geo.export_meshes('SM_',out,sharp_angle=.70)
    objects['YuZhaoLilies'].location.z=125
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.overlay.show_floor=False
            area.spaces.active.shading.color_type='VERTEX'
            area.spaces.active.region_3d.view_distance=7900
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True)
    print('YUZHAO',sum(m['triangles'] for m in manifest.values()),master)


if __name__=='__main__':
    main()

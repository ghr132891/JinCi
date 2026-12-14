"""Fabrication, smoothing and local ambient visibility for the detailed assemblies."""
from math import sin,cos,pi,sqrt
import jinci_art as j
from mathutils.bvhtree import BVHTree
from array import array

plain_box=j.box
def moulding(x,y,z,a,d,h,c):
    # Short bevels keep the sun-facing edges of the main woodwork legible.
    sides=[a,d,h]
    k=max(range(3),key=sides.__getitem__)
    if min(sides)<9 or sides[k]<72 or min(sides)>155 or c not in (j.red,j.wood,j.tea,j.rust,j.ochre):
        return plain_box(x,y,z,a,d,h,c)
    i,l=(k+1)%3,(k+2)%3
    r=sides[i]*.5
    w=sides[l]*.5
    e=min(1.42,r*.13,w*.13)
    verts=[]
    for t in (-.5,.5):
        for u,v in ((-r,-w+e),(-r+e,-w),(r-e,-w),(r,-w+e),(r,w-e),(r-e,w),(-r+e,w),(-r,w-e)):
            q=[x,y,z]
            q[i]+=u
            q[l]+=v
            q[k]+=t*sides[k]
            verts.append(q)
    j.add(verts,[tuple(range(7,-1,-1)),tuple(range(8,16))]+[(a,(a+1)%8,(a+1)%8+8,a+8) for a in range(8)],c)
def install():
    import detail_dragon,detail_joinery
    j.roof=detail_joinery.roof
    j.bracket=detail_joinery.bracket
    def pillar(x,y,z,Z,r,dragon=False):
        if dragon:j.group('SM_Wood_Dragons',(3220,0,150))
        detail_dragon.pillar(x,y,z,Z,r,dragon)
        if dragon:j.group('SM_ShengMu_Frame',(4510,0,150))
    j.pillar=pillar
    j.box=moulding
    j.main(simple_lamps=False)
    import detail_lantern
    detail_lantern.fittings()
# Use a small stratified hemisphere and short rays per vertex. Visibility is stored in Col.A.
directions=[]
for i in range(12):
    t=(i+.5)/12.
    directions.append((cos(i*2.39996)*sqrt(t),sin(i*2.39996)*sqrt(t),sqrt(1-t)))
def corner_colours(name,mesh,colors):
    if name not in ('SM_ShengMu_Frame','SM_ShengMu_Gallery','SM_Shades','SM_Wood_Dragons','SM_XianDian_Screen','SM_ShengMu_Doors'):
        return None
    tree=BVHTree.FromPolygons([v.co for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons])
    occ=[]
    for v in mesh.vertices:
        n=v.normal
        a=n.orthogonal().normalized()
        b=n.cross(a)
        org=v.co+n*.52
        shade=0
        for x,y,z in directions:
            d=tree.ray_cast(org,a*x+b*y+n*z,56)[3]
            if d is not None:shade+=max(0.,1-d/56)
        occ.append(max(.28,1-.82*shade/len(directions)))
    print('JC_SKY',name,len(occ),round(sum(occ)/len(occ),3),flush=True)
    out=array('f')
    for p,c in zip(mesh.polygons,colors):
        for v in p.vertices:
            q=occ[v]
            out.extend((c[0],c[1],c[2],q))
    return out
def smooth(data,name):
    import numpy as np
    # Preserve hard shoulders, smooth curved castings, turned shafts and ridge caps.
    data.polygons.foreach_set('use_smooth',np.ones(len(data.polygons),dtype=bool))
    data.set_sharp_from_angle(angle=(1.27 if name in ('SM_Wood_Dragons','SM_Shades') else 1.14))
    data.update()

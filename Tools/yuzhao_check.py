"""Read-only geometry checks. Open Art/JinCi_YuZhao.blend with Blender -b."""
import bpy
from mathutils.bvhtree import BVHTree


def mesh(suffix):
    return bpy.data.objects['SM_YuZhao'+suffix]


def bvh(obj):
    return BVHTree.FromPolygons([v.co for v in obj.data.vertices],
                                [p.vertices[:] for p in obj.data.polygons])


def down(tree,x,y,z=140,distance=850):
    # The FBX export flips Blender's Y axis into court space.
    return tree.ray_cast((x,-y,z),(0,0,-1),distance)[0]


def check():
    meshes=[mesh(name) for name in ('Piers','Rails','Deck','Bank','Lilies')]
    for obj in meshes:
        data=obj.data
        assert data.color_attributes.get('Col') and data.uv_layers.active, obj.name
        assert 1<=len(data.materials)<=4
        assert all(0<=f.material_index<len(data.materials) for f in data.polygons)
    # Count and placement use the collision proxies in the detail map.
    piers=bvh(mesh('Piers'))
    points=[(s*d,y) for d in (255,743,1160,1800,2280,2740)
            for s in (-1,1) for y in (-218,218)]
    points.extend((x,y) for y in (570,1040,1560,2040,2510) for x in (-212,212))
    assert len(set(points))==34
    for x,y in points:
        top=down(piers,x,y)
        foot=piers.ray_cast((x,-y,-730),(0,0,1),50)[0]
        assert top and abs(top.z+129)<.1 and foot and abs(foot.z+700)<.1,(x,y)
        # A horizontal section through the shaft must hit within its original radius.
        side=piers.ray_cast((x+65,-y,-411),(-1,0,0),65)[0]
        assert side and 24<side.x-x<42,(x,y)
    rail=bvh(mesh('Rails'))
    for sx in (-1,1):
        for sy in (-1,1):
            for x in range(1230,1691,10):
                assert down(rail,x*sx,292*sy) is None,(x,sx,sy)
            for x in (830,2130):
                assert down(rail,x*sx,292*sy).z>90
    for obj in meshes[:3]:
        assert max(p[2] for p in obj.bound_box)<125
    flowers=mesh('Lilies')
    assert abs(flowers.location.z-125)<.01
    assert max(p[2] for p in flowers.bound_box)-830<-700
    for obj in (flowers,mesh('Bank')):
        assert min(min(abs(v.co.x),abs(v.co.y)) for v in obj.data.vertices)>700,obj.name
    triangles=sum(len(o.data.loop_triangles) for o in meshes)
    print('YUZHAO_CHECK meshes=5 piers=34 stair_openings=4 triangles='+str(triangles))


if __name__=='__main__':
    check()

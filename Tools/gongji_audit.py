"""Read-only mesh checks. Run in a factory-startup Blender background session."""
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree

art=Path(__file__).resolve().parents[1]/"Art"


def source(name):
    key="SM_"+name+"Flight"
    with bpy.data.libraries.load(str(art/("JinCi_"+name+".blend")),link=False) as (src,dst):
        assert key in src.objects,key
        dst.objects=[key]
    obj=dst.objects[0]
    assert obj.matrix_world.is_identity
    mesh=obj.data
    # Convert the Blender Y axis back to increasing stair run.
    return BVHTree.FromPolygons(
        [(v.co.x,-v.co.y,v.co.z) for v in mesh.vertices],
        [tuple(p.vertices) for p in mesh.polygons])


old,new=source("Baijie"),source("Gongji")
count=0
for i in range(25):
    for x in (-232,-218,-195,-150,-76,-20,0,20,76,150,195,218,232):
        for d in (4,14,22,32,46,54):
            origin=(x,60*i+d,-640+28*i)
            a,b=(tree.ray_cast(origin,(0,0,-1),48)[3] for tree in (old,new))
            assert a is not None and b is not None and abs(a-b)<.01,(i,x,d,a,b)
            count+=1

# Verify that the opening is a tunnel, with stone at each side and above.
def through(y,z):
    return new.ray_cast((-250,y,z),(1,0,0),500)[3] is None


openings=0
for y in range(290,371,4):
    for z in range(-698,-639,4):
        if (y-330)**2+max(0,z+684)**2<41**2:
            assert through(y,z),(y,z)
            openings+=1
for y,z in [(270,-690),(391,-690),(330,-630),(290,-648),(370,-648)]:
    assert not through(y,z),(y,z)

# The eighth riser (index 7) has only 154 cm beneath it. At index 8 the
# existing map offers 182 cm. No arch stone should narrow this walkable area.
paths=0
for y in range(481,1500,5):
    for z in range(-699,-519,5):
        assert through(y,z),(y,z)
        paths+=1
print(f"JC_GONGJI_AUDIT surface={count} aperture={openings} clearance={paths}")

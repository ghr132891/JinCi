"""Blender, read-only. Ray tests on the saved master, in UE world centimetres."""
import bpy
from mathutils.bvhtree import BVHTree


def check():
    trees={}
    triangles=0
    for suffix in ('Panels','Pulls','Sill','Lotus','Screen','Treads'):
        obj=bpy.data.objects['SM_Portico'+suffix]
        data=obj.data
        assert data.color_attributes.get('Col') and data.uv_layers.active
        assert all(0<=f.material_index<len(data.materials)<=4 for f in data.polygons)
        tris=len(data.loop_triangles)
        assert tris>0
        triangles+=tris
        coords=[obj.matrix_world @ v.co for v in data.vertices]
        trees[suffix]=BVHTree.FromPolygons([(p.x,-p.y,p.z) for p in coords],
                                          [f.vertices[:] for f in data.polygons])
    def east(suffix,y,z):
        return trees[suffix].ray_cast((3320,y,z),(1,0,0),1800)[0]
    def top(suffix,x,y):
        return trees[suffix].ray_cast((x,y,900),(0,0,-1),980)[0].z
    for s in (-1,1):
        for bay in (582,1057,1532):
            for offset in (-118.56,118.56):
                y=bay*s+offset
                assert abs(east('Panels',y,287).x-3559)<1.2
                assert abs(east('Panels',y,160).x-3557)<.15
                assert east('Panels',y,555) is None
        assert east('Pulls',68*s,427).x<3470
        assert abs(top('Lotus',4681,218*s)-319)<.2
    for y in range(-300,301,20):
        for z in range(178,540,25):
            assert all(east(key,y,z) is None for key in ('Panels','Sill'))
    assert abs(top('Lotus',4750,0)-544)<.2
    assert east('Lotus',0,430).x<east('Screen',0,430).x
    for x,y,z in [(3025,0,6.32),(3075,0,36.32),(3115,0,66.32),(3138,50,149),
                  (3250,0,158.88),(3100,610,155.37),(4020,0,159.8)]:
        actual=top('Treads',x,y)
        assert abs(z-actual)<.15,(x,y,z,actual)
    print('PORTICO_CHECK bays=6 treads=7 clearance=600cm lotus=544 triangles='+str(triangles))


if __name__=='__main__':
    check()

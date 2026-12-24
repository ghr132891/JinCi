"""Shorten the chipped facets of the south-east coping in the Chuiman master."""
import bpy
import numpy as np


def roll(mesh,read,corner=False,*,north=False,west=False):
    # Each original cap has five triangles between the two rear corners
    # and the five stations of its worn lip. Keep all seven boundary points.
    pos=read(mesh.vertices,'co',3).tolist()
    faces=[]
    slots=[]
    rgba=[]
    tex=[]
    colour=read(mesh.color_attributes['Col'].data,'color',4)
    uv=read(mesh.uv_layers['Cloth'].data,'uv',2)
    tops={}
    surface=set()
    for a,(x,y,z) in enumerate([] if north or west else pos[:-6]):
        if y!=3005. or abs(z-150.39)>.001 or pos[a+1][1]!=3005.: continue
        if not 90.<pos[a+1][0]-x<400.: continue
        assert all(2940.<pos[k][1]<2980. for k in range(a+2,a+7))
        for i,j,k in ((0,1,4),(1,2,3),(1,3,4),(0,4,5),(0,5,6)):
            surface.add(tuple(sorted((a+i,a+j,a+k))))
    for f in mesh.polygons:
        ids=tuple(f.vertices)
        loops=list(f.loop_indices)
        if tuple(sorted(ids)) in surface:
            assert f.material_index==0 and f.normal.z>0.
            for v,k in zip(ids,loops):
                assert np.allclose(uv[k],np.array(pos[v][:2])*[1/38,-1/38],atol=.001)
                tops[v]=colour[k]
            continue
        faces.append(ids)
        slots.append(f.material_index)
        rgba.extend(colour[loops])
        tex.extend(uv[loops])
    assert (north or west or len(tops)>0) and len(tops)%7==0 and len(surface)*7==len(tops)*5,(len(tops),len(surface))
    blocks=len(tops)//7
    assert len(mesh.polygons)-len(faces)==blocks*5
    first=len(faces)
    for row in np.array(sorted(tops)).reshape(-1,7):
        a,b,*lip=map(int,row)
        assert np.all(np.diff(row)==1) and pos[a][1]==pos[b][1]==3005.
        assert all(np.array_equal(tops[a],tops[k]) for k in row)
        inner=[]
        # The deepest chip is below the crown. Limit its slope to the
        # front 10-16 cm, retaining the slight crossfall of each block.
        back=max(pos[v][1] for v in lip)+10.
        for k,v in enumerate(lip):
            x,y,z=pos[v]
            inner.append(len(pos))
            # The old concealed retaining wall reaches Z=150. Keep the
            # inset above it even when the chip is deeper than three cm.
            height=pos[a][2]+.19+.08*max(-1.,min(1.,z-pos[a][2]))
            assert 150.45<height<150.75
            pos.append([x+(-3. if k==0 else 3. if k==4 else 0.),back,height])
        def tri(i,j,k):
            pts=np.array([pos[i],pos[j],pos[k]])
            n=np.cross(pts[1]-pts[0],pts[2]-pts[0])
            assert n[2]>.85*np.linalg.norm(n),(a,i,j,k,n)
            faces.append((i,j,k))
            slots.append(0)
            tex.extend(pts[:,:2]*[1/38,-1/38])
            for v in (i,j,k):
                # Keep the wet lip's original dye and darken the interior.
                tone=tops[a].copy()
                if v in inner:
                    tone[:3]*=.68+.055*np.cos(.084*pos[v][0])
                rgba.append(tone)
        for k in range(4):
            tri(lip[k+1],lip[k],inner[k])
            tri(lip[k+1],inner[k],inner[k+1])
        tri(inner[0],lip[0],b)
        tri(lip[4],inner[4],a)
        for i,j,k in ((0,1,4),(1,2,3),(1,3,4),(0,4,5),(0,5,6)):
            v=[a,b]+inner
            tri(v[k],v[j],v[i])
    end=len(faces)
    extra=0
    if corner:
        from jiaodun import return_stones
        extra=return_stones(pos,faces,slots,rgba,tex,north=north,west=west)
    result=bpy.data.meshes.new('YananCoping')
    result.from_pydata(pos,[],faces)
    result.update()
    assert not result.validate() and len(result.loop_triangles)==len(mesh.loop_triangles)+10*blocks+extra
    for mat in mesh.materials:
        result.materials.append(mat)
    result.polygons.foreach_set('use_smooth',[True]*len(faces))
    result.set_sharp_from_angle(angle=.70)
    result.polygons.foreach_set('material_index',slots)
    result.color_attributes.new(name='Col',type='BYTE_COLOR',domain='CORNER').data.foreach_set(
        'color',np.asarray(rgba,dtype=np.float32).ravel())
    result.uv_layers.new(name='Cloth').data.foreach_set('uv',np.asarray(tex,dtype=np.float32).ravel())
    result.update()
    assert np.array_equal(read(result.vertices,'co',3)[:len(mesh.vertices)],read(mesh.vertices,'co',3))
    assert all(f.normal.z>.85 for f in list(result.polygons)[first:end])
    if north or west:
        assert blocks==0 and extra==606
        assert np.array_equal(read(result.uv_layers['Cloth'].data,'uv',2)[:len(uv)],uv)
        assert np.array_equal(read(result.color_attributes['Col'].data,'color',4)[:len(uv)],colour)
        assert np.allclose(read(result.corner_normals,'vector',3)[:len(uv)],read(mesh.corner_normals,'vector',3),atol=.0001)
    print('JC_YANAN blocks',blocks,'extra',blocks*10,'boundary unchanged',flush=True)
    return result

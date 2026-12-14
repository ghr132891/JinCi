"""Export portable, coloured landmark meshes with pivots at ground or bridge centre."""
import bpy as b
from pathlib import Path
from mathutils import Vector
import json,struct
out=Path(b.data.filepath).parent/'Landmarks'
out.mkdir(exist_ok=True)
# Supply a deck / plinth for viewers without the UE level.
def base_mesh(prefix,parts):
    data=b.data.meshes.new(prefix+'_Plinth')
    v,f=[],[]
    for x,y,z,w,d,h in parts:
        start=len(v)
        v.extend([(x+i*w/2,y+j*d/2,z+k*h/2) for k in [-1,1] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        f.extend([tuple(start+i for i in q) for q in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]])
    data.from_pydata(v,[],f)
    data.update()
    data.materials.append(b.data.materials['Jinci | mineral washes'])
    attr=data.color_attributes.new(name='Col',type='BYTE_COLOR',domain='CORNER')
    for el in attr.data:el.color=(.39,.343,.257,1)
    obj=b.data.objects.new(prefix+'_Footing',data)
    b.context.scene.collection.objects.link(obj)
    return obj

for prefix,center in [('ShengMu',(4470,0,150)),('XianDian',(-4770,0,410)),('YuZhao',(0,0,0))]:
    b.ops.object.select_all(action='DESELECT')
    objects=[o for o in b.context.scene.objects if o.name.startswith('SM_'+prefix+'_')]
    assert len(objects) in (2,3,5)
    if prefix=='YuZhao':
        parts=[(0,0,-56,6000,618,108),(0,-1650,-56,610,2682,108),(0,655,-56,612,690,108)]
        parts.extend((0,1040+j*80,-28*j-37,620,80,74) for j in range(25))
        parts.extend([(320,2000,-345,40,2000,700),(-320,2000,-345,40,2000,700)])
    elif prefix=='XianDian':
        parts=[(-4770,0,279,2000,1740,262)]+[(-3750+40*j,0,360-30*j,40,855,60) for j in range(9)]
    else:
        parts=[(4470,0,78,2650,3790,144)]+[(3000+25*j,0,25*j-15,25,810,30) for j in range(7)]
    objects.append(base_mesh(prefix,parts))
    for obj in objects:
        obj.select_set(True)
        obj.location=(obj.location-Vector(center))*.01
        obj.data.transform(__import__('mathutils').Matrix.Scale(.01,4))
    path=out/(prefix+'.glb')
    b.context.view_layer.update()
    b.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,
                            export_yup=True,export_animations=False,export_vertex_color='ACTIVE')

    with path.open('rb') as f:
        magic,version,size,length,typ=struct.unpack('<4s4I',f.read(20))
        assert magic==b'glTF' and version==2 and size==path.stat().st_size
        info=json.loads(f.read(length))
        assert len(info['meshes'])==len(objects)
        assert all('COLOR_0' in p['attributes'] for m in info['meshes'] for p in m['primitives'])
        print('JC_GLB',prefix,size,len(objects))

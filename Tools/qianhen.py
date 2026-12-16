"""Bake the static terms of the 60 m bed and contact from actual Zesui meshes."""
from pathlib import Path
import struct

import bpy
import numpy as np

root=Path(__file__).resolve().parents[1]
out=root/'Saved/Qianhen'
out.mkdir(parents=True,exist_ok=True)
n=1024
pitch=6000/n
axis=(np.arange(n)+.5)*pitch-3000
x,y=axis[None,:],axis[:,None]
# Keep both channels in world cm. Clip only beyond the wet bank, leaving
# room for the full grain and silt offsets before the shader smoothsteps.
a=y-.76*x-87*np.sin(.0052*x+.31)-26*np.sin(.014*x+.003*y)
b=y+.86*x-72*np.sin(.0064*x-.72)-26*np.sin(.012*x+.003*y)
rim=.78*np.minimum(abs(a),abs(b))-75-27*np.sin(.012*y+.0041*x)-21*np.cos(x*.0075-y*.013)
pocket=np.sin(.008*x+.006*y)
delay=np.sin(.0061*x-.0047*y)
contact=np.zeros((n,n))
names=[f'SM_Zesui{i}' for i in range(4)]
with bpy.data.libraries.load(str(root/'Art/JinCi_Zesui.blend'),link=False) as (src,dst):
    assert set(names)<=set(src.objects)
    dst.objects=names.copy()
for i,obj in enumerate(dst.objects):
    assert obj.matrix_world.is_identity and obj.name==names[i]
    verts=np.array([tuple(v.co) for v in obj.data.vertices])
    verts[:,1]*=-1  # Blender local Y to the UE court.
    assert (verts[:,0].mean()>0)==(i>=2) and (verts[:,1].mean()>0)==bool(i%2)
    # Ground contact is compact under gravel, softer under low leaves.
    # Never project the moving flower heads or high blades onto the floor.
    pts=verts[(verts[:,2]>=-706)&(verts[:,2]<-677)]
    for px,py,z in pts:
        h=max(0,z+700)
        s=5.4+h*.47
        radius=int(3*s/pitch)+1
        u,v=np.floor((np.array([px,py])+3000)/pitch).astype(int)
        roi=np.s_[v-radius:v+radius+1,u-radius:u+radius+1]
        d2=(x[:,roi[1]]-px)**2+(y[roi[0],:]-py)**2
        contact[roi]+=.094*np.exp(-d2/(2*s*s)-h*.145)
    print('JC_QIANHEN patch',i,len(pts),'points')
contact=1-np.exp(-contact)
assert .0002<(contact>.2).mean()<.02 and contact.max()>.9
# Top-left TGA, BGRA8, straight alpha. No PNG alpha colour dilation on import.
packed=np.stack([delay*.5+.5,pocket*.5+.5,(rim+192)/512,contact],axis=-1)
pixels=np.rint(np.clip(packed,0,1)*255).astype('u1')
header=struct.pack('<BBB9xHHBB',0,0,2,n,n,32,40)
(out/'T_Qianhen.tga').write_bytes(header+pixels.tobytes())
print('JC_QIANHEN baked',pixels.shape,int((contact>.2).sum()))

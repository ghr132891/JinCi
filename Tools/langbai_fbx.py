"""Run in background Blender after the original Baixi, Xibai and Langbai exports."""
from pathlib import Path

import sys
import bpy
import numpy as np

root=Path(__file__).resolve().parents[1]/'Saved'


def sample(file):
    assert bpy.ops.import_scene.fbx(filepath=str(root/file),colors_type='LINEAR')=={'FINISHED'}
    obj,=[o for o in bpy.context.selected_objects if o.type=='MESH']
    src=obj.data

    def read(seq,key,d=1,t=np.float32):
        a=np.empty(len(seq)*d,t)
        seq.foreach_get(key,a)
        return a.reshape(-1,d) if d>1 else a

    polys=read(src.polygons,'material_index',1,np.int32)
    loops=read(src.loops,'vertex_index',1,np.int32)
    points=read(src.vertices,'co',3)
    colors=read(src.color_attributes[0].data,'color',4)
    uv=read(src.uv_layers[0].data,'uv',2)
    assert len(polys)*3==len(loops)==len(uv)==len(colors)
    assert all(np.isfinite(x).all() for x in (uv,colors,points))
    wood=np.repeat(polys==0,3)
    assert len(np.unique(polys))==2 and np.min(colors[~wood,3])==0 and np.max(colors[~wood,3])>.95
    # Distinct fans can grow from one position. Count vertex indices, not locations.
    pinned=(~wood)&(colors[:,3]==0)&(np.abs(uv[:,0]-.5)<.001)
    roots=points[np.unique(loops[pinned])]
    return np.column_stack([points[loops],uv,colors])[wood],roots


north='--zhongbai' in sys.argv
terrace='--taibai' in sys.argv
pairs=[('Linglan/mesh/SM_Linglan.fbx','Taibai/mesh/SM_Taibai.fbx',10)] if terrace else [('Baixi/SM_Baixi_1_1.fbx','Zhongbai/mesh/SM_Zhongbai_1_1.fbx',7)] if north else [
    ('Xibai/mesh/SM_Xibai_0_0_2.fbx','Langbai/mesh/SM_Langbai_0_0.fbx',4),
    ('Baixi/SM_Baixi_1_0.fbx','Langbai/mesh/SM_Langbai_1_0.fbx',8)]
shoots='--shushao' in sys.argv
if shoots:
    pairs=[('Zhongbai/mesh/SM_Zhongbai_1_1.fbx','Shushao/mesh/SM_Shushao_1_1.fbx',7)]
xizhen='--xizhen' in sys.argv
if xizhen:
    pairs=[('Langbai/mesh/SM_Langbai_0_0.fbx','Xizhen/mesh/SM_Xizhen_0_0.fbx',4)]
ridge='--lingcui' in sys.argv
if ridge:
    pairs=[('Cengbai/mesh/SM_Cengbai_Ridge_E1.fbx','Lingcui/mesh/SM_Lingcui_Ridge_E1.fbx',31)]
per_tree=153 if ridge else 384
for i,(old,new,count) in enumerate(pairs):
    a,r=sample(old)
    b,t=sample(new)
    assert len(r)==len(t)==per_tree*count
    assert a.shape==b.shape and np.allclose(a,b,rtol=0,atol=1e-4) and np.allclose(r,t,rtol=0,atol=1e-4)
    print('JC_XIZHEN_FBX' if xizhen else 'JC_SHUSHAO_FBX' if shoots else 'JC_LINGCUI_FBX' if ridge else 'JC_TAIBAI_FBX' if terrace else 'JC_ZHONGBAI_FBX' if north else 'JC_LANGBAI_FBX',i,len(r),'anchors, max bark delta',np.max(abs(a-b)),'root delta',np.max(abs(r-t)))
print('PASS',sum(n*per_tree for _,_,n in pairs),'anchors, bark, UV and vertex dye')

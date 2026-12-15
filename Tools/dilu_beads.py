"""Ten centimetre-scale beads. Shared UV height, one mesh and one draw."""
from pathlib import Path
import sys
root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
import pilgrim_shapes as g
from dilu import impacts

out = root/'Saved/Dilu'
out.mkdir(parents=True,exist_ok=True)
g.joint('Dilu',(0,0,0))
for x,y,*_ in impacts():
    g.ell((x,y,0),(1.,1.,1.),g.colour('D4ECEB'),n=10,stacks=6)


def mapped(part,index):
    return [(.5+.5*g.verts[k][2],.5+.5*(g.verts[k][0]%2.)) for k in g.faces[index]]


manifest,_ = g.export_meshes('SM_',out,corner_uv=mapped)
print('JC_DILU_SOURCE',manifest)

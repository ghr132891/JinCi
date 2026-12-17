"""Mountain gate water gauge. All dimensions are in local centimetres."""
from math import sin, cos, tau
from pathlib import Path
import sys
import bpy

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
import pilgrim_shapes as g

out=root/'Saved/Quming/mesh'
out.mkdir(parents=True,exist_ok=True)
master=root/'Art/JinCi_Quming.blend' if '--publish' in sys.argv else out/'study.blend'
if '--publish' in sys.argv and master.exists():
    raise FileExistsError(master)
g.slots['Stone']=g.slots['Lacquer'].copy()
g.slots['Stone'].name='Stone'
pale,sand,slate,dark,rust,gold,green,ink=map(g.colour,
    'B6A98E 938872 56605B 343F3E 745232 DAA858 416960 171F23'.split())
g.joint('Quming',(0,0,0))

def corners(x,y,d):
    return [(x,y-d),(x-d,y),(-x+d,y),(-x,y-d),(-x,d-y),(d-x,-y),(x-d,-y),(x,d-y)]

def course(rows,c,m='Stone'):
    g.solid([[(x,y,z) for x,y in corners(a,b,d)] for z,a,b,d in rows],c,m)

# Recessed foot, sloping shoulder and narrow drip mouldings.
course([(-1,22,36,4),(1,23,37,4),(5,23,37,4),(6,22,36,4),(7,21,35,4)],slate)
course([(6.8,20,34,4),(9,20,34,4),(11,22.8,36,5),(13,22,35,5),(16,20,33,4)],sand)
course([(7,20,34,4),(7.5,21,35,4),(8.5,21,35,4),(9,20,34,4)],green,'Bronze')

# Paint the two strokes into the stone vertices. The same edge samples
# continue over the bevel and onto the lectern side without a second shell.
levels=[21+13*i for i in range(13)]
assert levels[5:7]==[86,99]
outline=corners(20,33,4)
def stain(x,y,z):
    a=x+y*1.13
    wav=.23*sin(a*.45+z)+.15*cos(a*.93-z)
    run=sum(d*max(0,1-abs(a-k)*.52) for k,d in ((-31,2.8),(-8,4.1),(19,2.2),(33,3.5)))
    return z+wav,run*(.7+.27*sin(a+z))

def pigment(x,y,z):
    gain=.98+.052*sin(x*.44+y*.39)+.035*cos(z*.24-y*.52)
    fibre=g.value(pale,gain*min(1,.57+z*.009))
    f=min(1,max(0,(y+27)*.24))*min(1,max(0,(14-x)*.23))
    for h in levels[5:7]:
        mid,run=stain(x,y,h)
        delta=z-mid
        if -2.5-run<delta<2.5:
            alpha=f*(.95 if abs(delta)<1.1 else .73 if abs(delta)<1.6 else .48)
            return tuple(a*(1-alpha)+b*alpha for a,b in zip(fibre,ink))
    return fibre

for i,(x0,y0) in enumerate(outline):
    x1,y1=outline[(i+1)%8]
    steps={1:32,2:5,3:58}.get(i,1)
    rows=[]
    for j in range(steps+1):
        x=x0+(x1-x0)*j/steps
        y=y0+(y1-y0)*j/steps
        cuts=[15,30,54,76]
        for h in levels[5:7]:
            mid,run=stain(x,y,h)
            cuts.extend(mid+r for r in (-2.6-run,-1.86-run,-1.3,-.54,.83,1.45,2.65))
        cuts.extend((119,154,186))
        assert all(b>a for a,b in zip(cuts,cuts[1:]))
        rows.append([(x,y,z) for z in cuts])
    # increasing perimeter crossed with up points outward
    n=len(cuts)
    g.add([v for row in rows for v in row],
          [(k,k+n,k+n+1,k+1) for k in range(steps*n) if k%n!=n-1],lambda _:pigment,'Stone')

# The two inked divisions replace the corresponding brass. Pin heads
# remain at the same offsets for the player reading distance between them.
for j,h in enumerate(levels):
    major=j%3==0
    w=21 if major else 10
    if j not in (5,6):
        def tick(x,r,t):
            return [(x,y,h+z) for y,z in [(-r,0),(2-r,t),(r-2,t),(r,0),(r-2,-t),(2-r,-t)]]
        g.solid([tick(-19.85,w+1,1.67),tick(-20.27,w+.53,1.45),tick(-20.58,w,1.02)],gold,'Bronze')
    for sign in (-1,1):
        size=1.24 if major else .78
        g.solid([[(x,sign*25+size*r*cos(tau*i/7),h-size*r*sin(tau*i/7))
                  for i in range(7)] for x,r in [(-19.86,1.),(-20.25,.97),(-20.48,.68),(-20.56,.32)]],
                gold if major else rust,'Bronze')
for s in (-1,1):
    g.tube([(-20,27.6*s,z) for z in (18,72,79)], [.22,.29,.09],rust,'Bronze',6)
    g.tube([(-20,27.6*s,z) for z in (105,114,181)], [.07,.28,.22],rust,'Bronze',6)

course([(184,20,33,4),(186,21,34,4),(189,23,36,4),(190,24,37,4)],sand)
course([(189,24,37,4),(190,25,38,4),(191,24,37,4)],gold,'Bronze')
course([(191,24,37,4),(194,25,40,4),(197,27,44,5),(198,28.5,47.5,5),
        (201,28.5,47.5,5),(202,27,46,5),(206,24,41,5),(212,18,34,5)],slate)
course([(193,25,40,4),(194,26,41,4),(195,25,40,4)],dark)
course([(211,18,34,4),(212,19,35,4),(214,19,35,4),(215,16,32,4)],green,'Bronze')
course([(214.8,16,32,4),(216,16,32,4),(220,10,26,4),(221.5,5,21,4)],rust,'Bronze')
course([(215.6,16,32,4),(216,16.5,32.5,4),(216.6,16,32,4)],gold,'Bronze')

# Cast drop above three diminishing wave crests on both side faces.
for s in (-1,1):
    def line(curve,r,c,loop=False):
        g.tube([(x,s*33,z) for x,z in curve],r,c,'Bronze',6,loop)
    for k in range(3):
        line([(x,130-4*k+1.34*cos(x*.43+k*.47)) for x in range(-14+k*3,15-k*3,2)],
             .87-k*.14,green if k==1 else rust)
    shape=[(0,159),(2,152),(6,146),(7,142),(6,138),(3,135),(0,134)]
    line(shape+[(-x,z) for x,z in shape[-2::-1]],.84,green,True)
    line([(-3,144),(-3.4,141),(-2,139),(0,138)],.72,gold)
    for z in (27,175):
        line([(10*cos(tau*i/20),z+3*sin(tau*i/20)) for i in range(21)],.54,rust,True)

spec,objects=g.export_meshes('SM_',out,sharp_angle=.66)
mesh=objects['Quming'].data
mesh.calc_loop_triangles()
assert min(t.area for t in mesh.loop_triangles)>1e-6
assert len(mesh.loop_triangles)<10000
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True)
print('JC_QUMING_SOURCE',spec)

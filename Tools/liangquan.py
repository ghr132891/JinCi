"""Build the two open measuring cups and their gravity outlet, cm in game space."""
from pathlib import Path
from math import pi,tau,sin,cos
import sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
from pilgrim_shapes import joint,colour,tube,ell,braid,circ,loom,export_meshes

out=root/'Saved/Liangquan'
out.mkdir(parents=True,exist_ok=True)
patina,dark,sea,lip,brass,ochre,mint,ink=map(colour,
    '25635D 183E41 327769 D9A363 C48244 926039 86C1A5 182E31'.split())
joint('Liangquan',(0,0,0))
def turn(x,z,s,points,paint,mat='Lacquer'):
    loom([(z+s*h,s*r,s*r,x,0) for h,r in points],paint,mat,80)
def rim(x,z,r,w,c,mat='Bronze'):
    braid(x,0,z,r,r,w,c,mat,n=72)

# A fluted cast foot raises the source above the receiver. The original
# stone table carries both bowls. Do not seal their mouths with a painted cap.
turn(-97,0,1,[(0,56),(4,56),(8,50),(12,50),(17,40),(42,40),(50,47),(57,47)],dark)
for h,r,w in [(4,55,1.6),(12,49,1.4),(18,40,1),(40,40,1),(49,46,2),(56,46,1.5)]:
    rim(-97,h,r,w,brass)
for i in range(32):
    a=tau*i/32
    tube([(-97+40*cos(a),40*sin(a),z) for z in [18,40]],1.15,sea,'Lacquer',6)
for x,z,s,count in [(-97,57,1.447,5),(97,0,1.22,3)]:
    # Inner conical bands match the volume profile in SpringLesson.h.
    turn(x,z,s,[(0,27),(4,27),(7,25),(12,19),(22,14),(26,19),(28,23),
                (31,26),(40,33),(56,41),(66,43),(69,45),(73,45),(73,41),
                (69,40),(53,36),(29,16)],patina)
    for h,r,w,c in [(3,27,1.1,lip),(8,24,1,ochre),(20,15,1.3,brass),(26,20,1,lip),
                    (32,27,.9,ochre),(38,32,.95,brass),(63,43,1,lip),
                    (68,45,1.3,brass),(71,45,1,lip),(73,41,.7,lip),(29,16,.65,brass)]:
        rim(x,z+h*s,r*s,w*s,c)
    for i in range(20):
        a=tau*i/20
        def petal(r,h,k=0): return (x+r*s*cos(a+k),r*s*sin(a+k),z+h*s)
        tube([petal(r,h,k) for r,h,k in [(33,39,0),(37,46,-.092),(41,54,-.077),
             (43,61,0),(41,54,.077),(37,46,.092),(33,39,0)]],.65*s,brass,'Bronze',7,True)
        ell(petal(39.4,50),(1.7*s,1.7*s,2.35*s),sea if i%2 else mint,'Lacquer',10,6)
    for i in range(count):
        a=pi/2+(i-(count-1)*.5)*.133
        ell((x+43*s*cos(a),43*s*sin(a),z+65.5*s),(1.75*s,1.75*s,1.75*s),lip,'Bronze',10,6)
    # Paired cast handles with a raised centre bead.
    for sy in [-1,1]:
        path=[(x+s*12*cos(a),sy*s*(40+10*sin(a)),z+s*(57+5*sin(a))) for a in [pi*i/18 for i in range(19)]]
        tube(path,s*1.85,brass,'Bronze',9)
        ell(path[9],(s*3.5,s*2.6,s*3.2),mint,'Lacquer',12,7)
# Outlet centre at z=99, projecting over the near edge of the second bowl.
tube([(-65,0,103),(-39,0,103),(2,0,101),(26,0,99)],[13,10,8,7],dark,'Lacquer',32)
for x,z,r in [(-49,103,13),(-40,103,10),(-34,103,10),(-7,101,9),(7,100,8),(22,99,9),(26,99,8)]:
    circ(x,0,z,r,r,1.5,brass,'Bronze',34)
tube([(26,0,99),(26.6,0,99)],6,ink,'Lacquer',32)
for sign in [-1,1]:
    tube([(-48,10*sign,106),(-30,8*sign,107),(-5,7*sign,105),(22,6*sign,101)],.85,lip,'Bronze',7)
    tube([(-44,8*sign,100),(-53,13*sign,89),(-63,10*sign,76),(-73,7*sign,73)],2.8,brass,'Bronze',7)
manifest,_=export_meshes('SM_',out)
print('JC_LIANGQUAN_SOURCE',manifest)

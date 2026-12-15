"""Outdoor stone lamps. Dimensions in centimetres, local Z=0 on the paving."""
from pathlib import Path
from math import sin,cos,pi,tau
import sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
import pilgrim_shapes as g

out=root/'Saved/Quandeng'
out.mkdir(parents=True,exist_ok=True)
for name,source in [('Stone','Lacquer'),('Paper','Silk')]:
    material=g.slots[source].copy()
    material.name=name
    g.slots[name]=material
slate,ash,edge,coal,tile,ridge,teal,rust,gold,pale,paper=map(g.colour,
    '625F55 888174 A4987F 242E2B 37474A 536060 315553 825535 C99652 C6AF78 FFC574'.split())

def point(k,d,u,z):
    return ((d,u,z),(-u,d,z),(-d,-u,z),(u,-d,z))[k%4]

def square(rows,c,m='Stone',cut=.115):
    # Clipped corners, horizontal drip edges and stepped weathering.
    rings=[]
    for z,r in rows:
        a=r*(1.-cut)
        rings.append([point(k,r,t,z) for k in range(4) for t in (-a,a)])
    g.solid(rings,c,m)

def rail(k,points,w,c=gold,n=6,mat='Bronze'):
    g.tube([point(k,*v) for v in points],w,c,mat,n)

def rosette(k,d,z,r,c):
    g.tube([point(k,d,r*cos(a*tau/22),z+r*sin(a*tau/22)) for a in range(23)],.57,c,'Bronze',5,True)

g.joint('Quandeng',(0,0,0))
square([(-.9,31.7),(1.7,32),(6.8,31.8),(8,30.4),(9,29),(10,29)],slate)
square([(9.4,29.3),(10.2,30),(12.4,30),(14,27.9),(16,27.5),(20.3,23.8)],ash)
square([(19.7,24.1),(21.5,25),(23.2,24.9),(24,22.6)],edge)
square([(23.9,22.4),(25,21.9),(27.7,20.4),(29.3,18.5)],teal,'Bronze')
square([(29,20),(31,20.2),(33,17.8),(35,17.4),(37,16.4),
        (78,16.4),(81,17.4),(82.9,19.6),(85,19.6)],ash,cut=.19)
square([(84.7,19),(85.6,20.5),(88,21.4),(90,25.6),(91.6,25.4)],slate)
square([(91.4,25.3),(93,27.9),(93.8,29.8),(94.7,29.8)],rust,'Bronze')
square([(94.5,29.8),(95.2,31.8),(98.4,31.8),(99.4,30.2)],edge)
square([(99.3,28),(100.3,28),(101.7,26.2)],teal,'Bronze')

# The relief repeats the spring and returning wave motif of the rubbing table.
for k in range(4):
    for sign in (-1,1):
        rail(k,[(16.4,sign*12.1,37),(16.4,sign*12.1,78)],.79,edge,7,'Stone')
        rail(k,[(16.9,0,71),(16.9,4.4*sign,64),(16.9,5.5*sign,60),
                (16.9,4.5*sign,57),(16.9,2.6*sign,55),(16.9,0,54)],.85,teal)
        rail(k,[(16.55,sign*x,z) for x,z in [(1,44),(6,47),(9,50),(9.9,53),(8.5,55),(7,54),(7,52)]],
             [.96,.93,1.,.92,.76,.65,.32],pale,6,'Stone')
        rail(k,[(16.55,sign*x,z) for x,z in [(0,42),(4,43),(8,46),(11,46)]],.66,edge,6,'Stone')
    rosette(k,16.82,60,2.47,gold)
    for z in (38.,77.):
        rail(k,[(16.5,-12,z),(16.5,12,z)],.66,edge,6,'Stone')

# Recessed mulberry-paper panes. Assign UVs across each single pane even
# on the rear faces so the hot spot and the dark edges meet the frame.
paper_uv={}
for k in range(4):
    paper_uv[len(g.faces)]=[(0,0),(1,0),(1,1),(0,1)]
    g.add([point(k,22.4,y,z) for y,z in [(-22.4,101),(22.4,101),(22.4,136),(-22.4,136)]],
          [(0,1,2,3)],paper,'Paper')
    x,y,_=point(k,23.7,23.7,0)
    g.loom([(z,r,r,x,y) for z,r in [(101,3.59),(104,3.59),(105,2.79),(131,2.79),(133,3.58),(136,3.58)]],
           teal,'Bronze',10)
    for z in (104.5,131.7):
        g.band(x,y,z,3.27,3.27,1.26,gold,'Bronze',n=10)
    for z in (104.3,132.2):
        rail(k,[(24,-24,z),(24,24,z)],1.48,rust,8)
    for sign in (-1,1):
        for y in (10.9,19.6):
            rail(k,[(23.7,y*sign,104),(23.7,y*sign,132)],.90,teal,6)
        for side in (-1,1):
            rail(k,[(23.7,sign*u,118+side*z) for u,z in [(0,14),(0,10.8),(10.9,4.7),(19.6,4.7),
                 (19.6,9.4),(15.3,9.4),(15.3,14)]],.76,rust,6)
    rosette(k,24.,118,6.7,teal)
    for sign in (-1,1):
        rail(k,[(24,sign*6.6,118),(24,sign*10.9,118)],.82,teal)
square([(135,27),(136.4,29.6),(138.3,29.6),(139.3,28.6)],teal,'Bronze')

# Four curved faces with individual tile rolls, dripping eaves and corner bells.
def roof(k,t,u,raise_by=0):
    r=35.5-30.5*t
    return point(k,r,r*u,139.45+6.8*t+12.8*t*t+5.45*(1.-t)**1.35*u*u+raise_by)
def ring(t,h):
    return [roof(k,t,u/6,h) for k in range(4) for u in range(-6,6)]
g.solid([ring(.032,-2.1),ring(0,-1.35),ring(0,0)]+[ring(j/6,0) for j in range(1,7)],tile,'Stone')
for k in range(4):
    g.tube([roof(k,j/8,1,1.05) for j in range(9)],1.92,teal,'Bronze',8)
    g.tube([roof(k,0,j/8,-1.25) for j in range(-8,9)],.79,ridge,'Stone',6)
    for i in range(-4,5):
        u=i/5.
        g.tube([roof(k,t/6,u,.38) for t in range(7)],
               [1.13,1.04,.97,.84,.68,.54,.38],ridge if i%3 else slate,'Stone',6)
        rail(k,[(34.7,u*35.5,139.76+u*u*5.45),(36.2,u*35.5,139.76+u*u*5.45)],1.31,teal,8)
    rail(k,[(v,v,z) for v,z in [(27,145),(32,145.6),(36,146.7),(39,149.2),(40,152.6)]],
         [2.4,2.1,1.8,1.4,.4],gold,9)
    x,y,_=point(k,34.2,34.2,0)
    g.loom([(z,r,r,x,y) for z,r in [(132,.54),(134,.53),(134.9,2.26),(135.6,2.26),
             (136.1,1.8),(138,1.46),(138.8,.46),(143,.46)]],rust,'Bronze',9)
    g.band(x,y,135,2.32,2.32,.57,gold,'Bronze',n=9)
g.loom([(z,r,r) for z,r in [(158,6.7),(160,6.7),(161,5.9),(162.5,4.8),(164.2,3.3),
    (165.3,4.2),(167.2,3.8),(169.2,2.4),(171.3,.43)]],gold,'Bronze',16)

# One closed low-detail shadow silhouette per lamp, with no separate ornament shadows.
g.joint('QuandengShade',(0,0,0))
for rows in [[(0,31.5),(11,29.5),(28,19),(34,16.4),(80,16.4),(94,31),(99,31)],
             [(99,24),(137,24),(140,35),(146,25),(159,6)]]:
    g.solid([[point(k,r,-r,z) for k in range(4)] for z,r in rows],slate,'Stone')

def mapped(part,index):
    return paper_uv.get(index) if part=='Quandeng' else None

manifest,_=g.export_meshes('SM_',out,sharp_angle=.97,corner_uv=mapped)
print('JC_QUANDENG_SOURCE',manifest)

"""Create the two approach boards. Coordinates in cm. The audience looks east."""
from math import cos, sin, pi, hypot
from pathlib import Path
import sys
import bpy

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
import pilgrim_shapes as g

hall='--xianbian' in sys.argv
label='Xianbian' if hall else 'Yunbian'
out=root/'Saved'/label/'mesh'
out.mkdir(parents=True,exist_ok=True)
master=root/f'Art/JinCi_{label}.blend' if '--publish' in sys.argv else out/'study.blend'
if '--publish' in sys.argv and master.exists():
    raise FileExistsError(master)
g.slots['Wood']=g.slots['Lacquer'].copy()
g.slots['Wood'].name='Wood'
ink,edge,oxblood,dark,patina,brass,honey,leaf,light=map(g.colour,
    '182B2B 263F3C 703221 391F17 38625A 996333 C69140 FFC661 FFE09B'.split())


def frame():
    # Clockwise from the audience's right. Two stepped returns keep the
    # mouldings continuous around mitres, including the small corner bevels.
    def rim(depth,w,h,chamfer):
        k=chamfer
        return [(-depth,y,z) for y,z in ((w,k-h),(w-k,-h),(k-w,-h),(-w,k-h),
                                          (-w,h-k),(k-w,h),(w-k,h),(w,h-k))]
    g.solid([rim(-19.5,270,77,3),rim(-16,274,81,5),rim(15,274,81,5),
             rim(18,270,77,4)],lambda i: dark if i<24 else ink,'Wood')
    profile=[(12,275,81,5),(16,279,84,6),(19,279,84,6),(21,277,82,6),
             (21,274,79,6),(23,272,77,5),(23,266,71,5),(20,264,69,5),
             (20,261,66,4),(17,259,64,3)]
    g.solid([rim(*row) for row in profile],
            lambda i:[dark,oxblood,oxblood,dark,oxblood,patina,edge,dark,edge][i//8],
            'Wood',False)
    for d,w,h,r,c in [(21,276,81,1.45,honey),(23,271,76,.8,brass),
                       (23,267,72,.7,honey),(20,262,67,1.15,leaf)]:
        g.solid([rim(d+r*cos(i*pi/6),w+r*sin(i*pi/6),h+r*sin(i*pi/6),5)
                 for i in range(3,-4,-1)],c,'Bronze',False)


def brush(u,path,stage,scale=1.16):
    """Nib centre and full stroke width in a 100 unit writing square."""
    knots=[g.V(p) for p in path]
    samples=[]
    for j in range(len(knots)-1):
        a,b,c,d=knots[max(0,j-1)],knots[j],knots[j+1],knots[min(j+2,len(knots)-1)]
        for i in range(3):
            t=i/3
            samples.append(b+.5*t*((c-a)+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a))))
    samples.append(knots[-1])
    rings=[]
    for i,(x,y,width) in enumerate(samples):
        dx,dy,_=samples[min(i+1,len(samples)-1)]-samples[max(0,i-1)]
        r=max(.26,width*.5)*scale
        k=r/hypot(dx,dy)
        # Low bevel and a broad burnished face. Slightly uneven heights keep
        # crossing strokes from sharing a plane while both cut into the wood.
        h=.25+min(1.,r*.39)*2.3+.24*sin(.11*x+.087*y+.37*knots[0].x)
        rings.append([(-18-h*f,u+(x-50)*scale-dy*k*s,(50-y)*scale-dx*k*s)
                      for s,f in ((-1,-.36),(1,-.36),(.98,.45),(.72,.91),
                                  (-.09,1.04),(-.75,.89),(-1,.4))])
    # The theatre inscription has an ivory face above a warmer bevel.
    face=g.colour('F6F2DF') if stage else leaf
    crest=g.colour('FFFDF7') if stage else light
    g.solid(rings,lambda i:[brass,honey,face,crest,face,honey,brass][i%7],'Bronze')


def inscription(u,strokes,stage):
    for path in strokes:
        brush(u,path,stage)


def bar(x,y,end,rise=3,w=5.6):
    length=end-x
    return [(x,y-1,1),(x+4,y+1,w),(x+length*.55,y-rise*.48,w*.78),
            (end-6,y-rise-1,w*1.36),(end,y-rise+1,1.2)]


def down(x,y,h,w=8):
    return [(x-3,y,1),(x+1,y+4,w),(x,y+h*.7,w*.86),(x-.3,y+h-3,w*.87),(x,y+h,2)]


def mouth(x,y,w,h):
    return [down(x,y,h,7),bar(x,y+3,x+w,3),
            [(x+w-3,y-1,5),(x+w,y+3,9),(x+w-3,y+h-5,7),(x+w-5,y+h,2)],
            bar(x,y+h-3,x+w-2,2)]


# Original pen paths, kept independent of installed typefaces and font atlases.
jin=[bar(12,14,87,5),down(37,12,34),down(61,10,34),
     [(16,23,1),(22,27,7),(28,36,8),(28,39,1)],
     [(82,18,1),(82,23,10),(72,35,5),(66,39,.6)],
     bar(2,47,98,5,6.7),*mouth(24,54,52,42),bar(25,76,70,3,5)]
ci=[[(14,4,1),(21,9,8),(25,17,8),(25,19,1)],bar(4,29,36,5),
    [(32,22,4),(33,27,8),(18,46,5),(1,59,.7)],
    down(21,43,53,8.5),[(25,44,1),(34,50,7),(38,57,5),(39,60,.6)],
    bar(40,16,91,4),
    [(87,10,4),(91,15,10),(89,51,7),(88,82,9),(84,91,10),(69,81,.5)],
    bar(44,34,78),*mouth(48,45,26,27)]
shui=[[(46,4,2),(51,9,10),(50,41,7),(51,82,9),(48,92,10),(31,80,.6)],
      bar(6,39,37,6,6.4),[(34,31,6),(36,36,9),(22,60,7),(2,78,.6)],
      [(83,19,.7),(83,25,10),(71,37,6),(58,46,.6)],
      [(52,27,1),(60,46,5),(74,63,8),(90,73,13),(99,74,.5)]]
jing=[[(26,5,1),(26,11,9),(15,27,6),(2,40,.6)],bar(19,26,37,3),
      bar(11,44,36),bar(5,61,38,4),
      [(23,44,4),(24,52,7),(22,82,8),(25,84,7),(41,69,.6)],
      [(58,3,.6),(65,7,8),(68,14,3)],bar(43,20,91,4),
      [(49,23,.7),(54,27,7),(57,34,3)],
      [(80,20,1),(80,23,9),(70,35,1)],bar(37,37,98,4),
      *mouth(47,42,38,28),bar(49,56,82,2,4),
      [(59,66,5),(60,71,9),(50,85,6),(32,96,.5)],
      [(73,65,4),(72,79,7),(74,89,8),(91,89,8),(96,85,8),(94,72,1)]]
tai=[[(46,3,1),(47,9,12),(34,25,8),(15,39,5),(13,42,8),(42,38,6),(79,32,3)],
     [(62,16,1),(73,22,6),(85,34,11),(87,43,1)],*mouth(23,52,54,44)]

def ends(stage):
    for sign in (-1,1):
        # One curling cloud above and below the central water drop.
        for z in (-1,1):
            def scroll(path,radii,color):
                g.smooth([(-18.25,sign*(248-y*(.50 if stage else 1)),z*h)
                          for y,h in path],radii,color,'Bronze',7,3)
            scroll([(0,7),(2,24),(12,35),(22,36),(30,50),(47,53),
                    (65,46),(70,35),(64,26),(54,25),(50,31),(54,36),(60,34)],
                   [.22,1.5,2,1.8,2.4,2.7,2.1,2,1.9,1.7,1.5,1.2,.38],honey)
            scroll([(12,15),(16,24),(28,26),(36,38),(44,42),(53,41)],
                   [.3,1.7,1.6,1.8,1.3,.18],brass)
            scroll([(30,15),(43,12),(60,15),(78,28),(81,42),(90,52),(99,53)],
                   [.25,1.6,2,1.4,1.3,1,.17],patina)
            # Folded brass guard and two nail heads at each corner.
            for y,h in ((269,57),(250,74)):
                g.ell((-23.2,y*sign,h*z),(1.8,1.9,1.9),honey,'Bronze',9,5)
            corner=[(-d,y*sign,h*z) for y,h,d in
                    ((258,74,23.2),(269,74,23.2),(269,63,23.2),(264,63,21),
                     (258,63,18.4),(258,55,18.4),(250,55,18.4),(250,47,18.4))]
            g.tube(corner,1.43,honey,'Bronze',7)
        y=(218 if stage else 196)*sign
        for size,c in ((1.,brass),(.62,patina)):
            contour=[(-18.25,y+a*size,b*size) for a,b in
                     ((-17,0),(-6,4),(0,9),(6,4),(17,0),(6,-4),(0,-9),(-6,-4),(-17,0))]
            g.tube(contour,1.05,c,'Bronze',7,True)
        g.ell((-18.3,y,0),(2.8,4,3),leaf,'Bronze',12,6)


# The game entrance to the offering hall. Keep the two strokes of the
# inner horns apart at the top and leave a gap under the roof of 殿.
xian=[bar(5,18,46,3,5),down(26,3,28,7),down(7,30,63,6.4),bar(7,33,47,3,5),
      [(44,29,4),(47,33,7),(46,62,6),(46,88,8),(42,94,7),(35,86,.5)],
      [(15,39,1),(20,43,6),(23,51,3)],[(36,37,1),(35,42,7),(29,51,.5)],
      bar(13,55,40,2,4),bar(11,68,41,2,4.6),down(26,54,32,6),
      bar(51,39,95,5,6),
      [(65,4,1),(70,10,8),(69,36,7),(65,63,8),(56,82,5),(44,97,.5)],
      [(70,40,1),(75,61,6),(85,79,9),(95,89,11),(100,91,.5)],
      [(80,11,.6),(88,16,9),(91,24,4)]]
dian=[bar(12,12,49,3,5),[(46,8,4),(49,11,7),(47,25,6),(47,29,2)],bar(14,28,48,2,4.5),
      [(10,9,1),(14,14,7),(13,44,7),(10,71,7),(1,92,.6)],
      bar(16,46,50,3,5),down(24,32,32,6),down(40,31,32,6),bar(13,67,52,3,5.6),
      [(26,71,1),(26,76,8),(18,86,6),(9,93,.6)],
      [(36,73,.6),(43,78,7),(48,86,4)],
      [(60,10,1),(64,14,7),(62,28,6),(52,42,.6)],bar(62,13,81,3,5),
      [(78,9,3),(81,13,7),(80,30,7),(83,35,7),(96,34,7),(95,24,.5)],
      bar(53,50,88,4,5.6),[(86,45,4),(88,49,8),(77,70,7),(60,86,6),(42,97,.5)],
      [(58,53,.5),(65,66,6),(79,81,8),(93,89,11),(100,90,.5)]]

boards=[('Xianbian',[(-83,xian),(83,dian)])] if hall else [
    ('YunbianGate',[(-85,jin),(85,ci)]),('YunbianStage',[(-139,shui),(0,jing),(139,tai)])]
for name,row in boards:
    g.joint(name,(0,0,0))
    frame()
    ends(len(row)==3)
    for centre,strokes in row:
        inscription(centre,strokes,len(row)==3)

spec,objects=g.export_meshes('SM_',out,sharp_angle=.84)
for i,obj in enumerate(objects.values()):
    obj.location.z=200*i
    mesh=obj.data
    mesh.calc_loop_triangles()
    assert min(t.area for t in mesh.loop_triangles)>1e-6
    assert len(mesh.loop_triangles)<18000
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True)
print(f"JC_{label.upper()}_SOURCE",spec)

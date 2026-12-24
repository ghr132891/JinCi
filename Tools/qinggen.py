"""Ground detail for the three south cypress beds. Blender coordinates in cm."""
from math import sin, cos, tau
from random import Random
from genpan import radial, Z


def blade(bed,p,f,w,h,arch,end,half,rim,dye,tip):
    # Cubic profile with an upright sheath, a rolled rib and a drooping tip.
    a=p+Z*h*.63
    b=p+Z*h*(1.09-.14*arch)+f*h*arch*.56
    width=half*(.49 if h>28 else .58)
    twist=rim.z/half
    verts,faces,light,uv=[],[],[],[]
    for j,t in enumerate((0.,.18,.37,.56,.73,.87,.96)):
        u=1.-t
        c=p*u**3+a*(3*u*u*t)+b*(3*u*t*t)+end*t**3
        tangent=((a-p)*u*u+(b-a)*(2*t*u)+(end-b)*t*t).normalized()
        normal=tangent.cross(w).normalized()
        edge=(w+normal*twist*(2.*t-.6)).normalized()
        rise=tangent.cross(edge)
        r=width*(.64+.72*sin(t*3.2))*(1.-t**3)
        for k in range(3):
            verts.append(c+edge*((k-1)*r)+(rise*.36*r if k==1 else Z*0))
            light.append(((.44+1.04*t)*(.91,1.22,1.)[k],t*t))
            uv.append((44.+k*.5,t))
            if j and k:
                n=j*3+k
                faces.append((n-4,n-3,n,n-1))
    n=len(verts)
    bed.add(2,verts+[end],faces+[(n-3,n-2,n),(n-2,n-1,n)],dye,light+[(tip,1.)],uv+[(44.5,1.)])


def edge(bed,base,index,roots,*,distant=False):
    # Break each root's contact with the paving into a bank and scattered scree.
    rng=Random(919*index+331)
    r=rng.uniform
    def mound(o,f,w,rx,ry,h,colour):
        pts=[o+Z*h]
        faces=[]
        light=[(1.21,.98)]
        for k in range(9):
            a=tau*k/9
            ray=(f*(rx*cos(a))+w*(ry*sin(a)))*r(.88,1.13)
            pts.extend((o+ray*r(.54,.81)+Z*h*r(.52,.88),o+ray-Z*.64))
            light.extend(((r(.74,1.19),.84),(.51,.66)))
            j,l=1+2*k,1+2*((k+1)%9)
            faces.extend(((0,j,l),(j,j+1,l+1,l)))
        bed.add(0,pts,faces,colour,light)

    for tip,axis,side,reach in roots:
        centre=base.lerp(tip,.82)
        mound(centre,axis,side,reach*.32,r(15,25),r(2.6,4.8),(.162,.121,.068))
        for i in range(3 if distant else 8):
            pos=centre+axis*r(-13,22)+side*r(-19,19)
            length=r(5,14)
            mound(pos,axis,side,length,r(3,8),r(1.65,3.5),
                  rng.choice(((.135,.152,.052),(.079,.108,.042),(.18,.168,.075))))
        for i in range(5 if distant else 19):
            pos=centre+axis*r(-16,33)+side*r(-28,28)
            chip=r(.73,3.6)
            f,w=axis*chip,side*(chip*r(.4,.86))
            pts=[pos-f-Z*.38,pos-w-Z*.26,pos+f-Z*.46,pos+w-Z*.29,
                 pos-f*.34+Z*.52*chip,pos+f*.45+Z*.41*chip]
            bed.add(0,pts,[(0,1,4),(4,1,2,5),(2,3,5),(3,0,4,5)],
                    rng.choice(((.35,.31,.225),(.149,.16,.113),(.212,.19,.155))),
                    [(.59,.61)]*4+[(1.12,.98),(.89,.84)])
        # Small rosettes in crevices, pinned to the soil with no wind weight.
        for i in range(1 if distant else 6):
            p=centre+side*r(-22,22)+axis*r(-14,16)+Z*.36
            for j in range(5):
                a=j*2.4+r(-.25,.25)
                f,w=radial(a),radial(a+tau/4)
                size=r(3,9)
                mid=p+(f*.55+Z*r(.48,.82))*size
                w*=size*r(.115,.207)
                end=p+f*size+Z*size*r(.38,.98)
                pts=[p,mid-w,mid+Z*.37,mid+w,end]
                bed.add(2,pts,[(0,1,2),(0,2,3),(1,4,2),(2,4,3)],
                        rng.choice(((.115,.191,.054),(.183,.225,.063),(.084,.172,.066))),
                        [(.32,0),(.83,0),(1.3,0),(1.03,0),(1.47,0)],
                        [(40.5,0),(40.,.58),(40.5,.58),(41.,.58),(40.5,1)])

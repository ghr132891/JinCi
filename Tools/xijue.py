"""North-west bank. Refine rooted fern fronds and neighbouring rushes in Blender."""
from math import sin, cos, pi
from pathlib import Path
from random import Random
import sys

sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
from mathutils import Vector
from puxian import WestRush, curve
from chuiman import Vine, mix
import yihe


def joint(point):
    # Local wall coordinates may be interpolated before or after rotation.
    return tuple(round(x,4) for x in point)


class WestFern(WestRush):
    def __init__(self,target,part):
        super().__init__(target,part)
        self.fronds=self.pinnae=0
        self.joints={}
        self.fern_rng=Random(192351)

    @staticmethod
    def selected(p):
        return p[0]<-2650 and p[1]>2600

    def stalk(self,points,radii,c,m,n=7):
        # yihe_shore._trail attaches each leaflet at .27 or .82 of a
        # segment. Keep those stations as actual rings on the curved rachis.
        if c=='556532' and m=='Leaf' and self.selected(points[0]):
            assert n==4 and len(points)==8
            self.fronds+=1
            axis=list(map(Vector,points))
            path,width=[],[]
            for j,(a,b) in enumerate(zip(points,points[1:])):
                for f in (0.,.27,.55,.82):
                    t=(j+f)/7.
                    p=curve(axis,t)
                    p.z-=4.2*t**3
                    path.append(tuple(p))
                    width.append((radii[j]*(1.-f)+radii[j+1]*f)*1.08)
                    if f in (.27,.82):
                        key=joint(x*(1.-f)+y*f for x,y in zip(a,b))
                        assert key not in self.joints
                        self.joints[key]=(p,t)
            path.append(tuple(axis[-1]-Vector((0,0,4.2))))
            width.append(radii[-1])
            return self.target.tube(path,width,c,m,6)
        super().stalk(points,radii,c,m,n)

    def leaf_uv(self,v,faces,dye,uv):
        if len(v)!=10 or uv[3][1]!=.36 or joint(v[1]) not in self.joints:
            return super().leaf_uv(v,faces,dye,uv)
        # Preserve the legacy random stream for all untouched leaf islands.
        for _ in range(4): self.rng.random()
        self.pinnae+=1
        self.count[1]+=1
        base,rank=self.joints.pop(joint(v[1]))
        axis=Vector(v[-1])-Vector(v[1])
        length=axis.length
        axis.normalize()
        wing=Vector(v[5])-Vector(v[3])
        wing=(wing-axis*wing.dot(axis)).normalized()
        normal=axis.cross(wing)
        if normal.x*base.x+normal.y*base.y>0: normal.negate()
        draw=self.fern_rng.uniform
        phase,turn=draw(-pi,pi),draw(-.62,.62)
        arch,sag=draw(.055,.14),draw(.09,.28)
        lean,width=draw(-.12,.12),draw(.82,1.16)
        gold=draw(.74,1.13)
        # Short petiolule, vaulted asymmetric shoulders, paired shallow
        # teeth, a narrow raised midrib and a tip curving back to the water.
        verts,fs,colours,cloth=[],[],[],[]
        lanes=(-1.,-.34,0.,.34,1.)
        rows=((0.,.014),(.083,.018),(.16,.098),(.25,.134),(.34,.126),
              (.42,.163),(.51,.129),(.59,.142),(.69,.093),(.77,.103),(.89,.049),(.96,.021))
        def centre(t):
            return base+length*(t*axis+wing*(lean*t*t)+normal*arch*sin(pi*t)-
                                Vector((0,0,sag*t**3)))
        for i,(t,span) in enumerate(rows):
            roll=turn*(t-.17)+.16*sin(phase+5*t)
            chord=wing*cos(roll)+normal*sin(roll)
            ridge=normal*cos(roll)-wing*sin(roll)
            colour=mix(dye[1],dye[-1],.8*sin(2.2*t)**.7+.17*t)
            for j,s in enumerate(lanes):
                edge=abs(s)
                w=width*span*s*(1.+.12*sin(phase+7*t)*s)
                fold=.02*edge+.33*edge**2+.065*sin(phase+15*t+2*s)
                p=centre(t)+length*(w*chord-abs(w)*fold*ridge+
                                   axis*(.015*s*sin(phase+13*t)*sin(pi*t)))
                verts.append(tuple(p))
                light=(.75,.94,1.17,.97,.83)[j]*(.86+.16*rank+.075*sin(phase+9*t))
                colours.append(tuple(a*b*light for a,b in zip(colour,(gold,.88+.08*gold,1.1))))
                cloth.append((4.5+.5*s,t))
                if i and j:
                    k=len(verts)-1
                    fs.append((k-6,k-1,k,k-5))
        end=len(verts)
        verts.append(tuple(centre(1.)))
        fs.extend((k,end,k+1) for k in range(end-5,end-1))
        colours.append(tuple(c*.84 for c in dye[-1]))
        cloth.append((4.5,1.))
        assert all((Vector(verts[b])-Vector(verts[a])).cross(Vector(verts[c])-Vector(verts[a])).length>1.e-6
                   for a,b,c,*_ in fs)
        self.target.leaf_uv(verts,fs,colours,cloth)

    def finish_bank(self):
        Vine.finish_bank(self)
        print('JC_XIJUE_SOURCE',self.fronds,self.pinnae,self.blades,self.sheaths,self.heads,flush=True)
        assert not self.joints and self.fronds>0 and self.pinnae==self.fronds*14
        assert (self.fronds,self.blades,self.sheaths,self.heads)==(6,71,24,4) and self.westmost>-3170.


if __name__=='__main__':
    target=root/'Saved/Xijue/source'
    target.mkdir(parents=True,exist_ok=False)
    yihe.generate('Xijue',target,WestFern,bank_only=True)

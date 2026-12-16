"""Build the hanging ivy on the original petioles. Run with Blender."""
from pathlib import Path
from math import sin,cos,pi,tau
from random import Random
import shutil
import sys

sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
from taiting import Margin,mix

out=root/'Saved/Chuiman/source'
master=root/'Art/JinCi_Chuiman.blend'


def outline(kind):
    # Cordate, lobed and narrow blades, from the sinus to the drip tip.
    return (
        ((0,.022),(.07,.199),(.16,.339),(.26,.404),(.37,.390),
         (.52,.314),(.65,.244),(.77,.154),(.89,.066),(.95,.035)),
        ((0,.025),(.08,.228),(.205,.403),(.30,.343),(.414,.454),
         (.525,.287),(.59,.201),(.705,.182),(.86,.072),(.95,.028)),
        ((0,.022),(.103,.142),(.225,.204),(.35,.259),(.48,.261),
         (.63,.214),(.75,.153),(.895,.068),(.954,.027))
    )[kind]


class Vine(Margin):
    def __init__(self,target,part):
        super().__init__(target,part)
        self.random=Random(134207)
        self.forms=[0,0,0]

    def leaf_uv(self,v,faces,dye,uv):
        from mathutils import Vector
        if len(v)!=16 or uv[3][1]!=.22:
            return super().leaf_uv(v,faces,dye,uv)
        # Keep the original RNG sequence for ferns growing between trails.
        for _ in range(4): self.rng.random()
        draw=self.random.uniform
        self.count[2]+=1
        rank=(self.count[2]-1)%10
        if not rank: self.family=self.random.choice((0,0,1,1,2))
        kind=2 if rank>7 else self.family if draw(0,1)<.76 else self.random.randrange(3)
        self.forms[kind]+=1
        base=Vector(v[1])
        axis=Vector(v[-1])-base
        size=axis.length
        axis.normalize()
        wing=Vector(v[8])-Vector(v[6])
        wing=(wing-axis*wing.dot(axis)).normalized()
        normal=axis.cross(wing)
        if normal.x*base.x+normal.y*base.y>0: normal.negate()
        young=rank>=8
        old=rank<5 and draw(0,1)<.20
        colour=(1.33,1.11,.72) if young else (1.28,.75,.54) if old else (.69,.87,.83)
        width=draw(.81,1.11)
        length=draw(.85,1.06)
        lean=draw(-.19,.19)
        arch=draw(.062,.176)
        curl=draw(.32,.59) if young or old else draw(.15,.41)
        swivel=draw(-.75,.75)
        phase=draw(0,tau)
        tint=draw(.76,1.12)
        lanes=(-1,-.52,0,.52,1) if size>11 else (-1,0,1)
        stride=len(lanes)
        verts,faces,colours,coords=[],[],[],[]
        for i,(t,w) in enumerate(outline(kind)):
            first=len(verts)
            rib=sin(pi*t)
            mid=base+size*(axis*(length*t)+wing*(lean*t*t)+
                normal*(arch*rib+.07*t-.12*t**5))
            tone=mix(dye[1],dye[-1],rib**.65*.74+.24*t)
            for s in lanes:
                edge=abs(s)
                roll=swivel*(t-.26)+.21*sin(phase+3*t)
                span=w*s*width*(1.+.13*s*sin(phase+4*t)+.073*edge*sin(21*t+phase+1.7*s))
                notch=(.17,.085,.028)[kind]*sin(pi*min(1.,t/.34))*edge
                lift=span*sin(roll)-abs(span)*(.105+curl*edge)+edge**2*.039*rib*sin(phase+14*t+2*s)
                p=mid+size*(wing*span*cos(roll)+normal*lift-axis*notch)
                verts.append(tuple(p))
                light=tint*(1.08-.27*edge+.11*s+.067*edge*sin(phase+15*t))
                colours.append(tuple(a*b*light for a,b in zip(tone,colour)))
                coords.append((2.5+.5*s,t))
            if i:
                for k in range(first,first+stride-1):
                    faces.append((k-stride,k,k+1,k+1-stride))
        tip=len(verts)
        verts.append(tuple(base+size*(length*axis+lean*wing-.05*normal)))
        colours.append(tuple(a*b*tint*.82 for a,b in zip(dye[-1],colour)))
        coords.append((2.5,1.))
        faces.extend((j,tip,j+1) for j in range(tip-stride,tip-1))
        self.target.leaf_uv(verts,faces,colours,coords)

    def finish_bank(self):
        super().finish_bank()
        print('JC_CHUIMAN_FORMS',self.forms)
        assert min(self.forms)>180 and sum(self.forms)==1050


if __name__=='__main__':
    if '--publish' in sys.argv or '--check' in sys.argv:
        from tingying_check import check
        study=out/'study.blend'
        check(study,directory=out,expected={'SM_ChuimanBank':['Stone','Leaf','Wood']})
        if '--publish' in sys.argv:
            with study.open('rb') as src,master.open('xb') as dst:
                shutil.copyfileobj(src,dst)
            assert master.read_bytes()==study.read_bytes()
    else:
        import yihe
        yihe.generate('Chuiman',out,Vine,bank_only=True)

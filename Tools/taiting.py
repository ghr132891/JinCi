"""Taiting. Curled bank leaves and moss growing from the actual coping.

Blender -b --factory-startup --python-exit-code 1 -P Tools/taiting.py
Repeat with -- --check to bake the reflection elevation and verify the mesh.
"""
from math import sin, cos, pi, tau
from pathlib import Path
from random import Random
import shutil
import sys

sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
out=root/'Saved/Taiting/mesh'


def mix(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))


class Margin:
    def __init__(self,target,part):
        assert part=='Bank'
        self.target=target
        self.tube=target.tube
        self.sockets=[]
        self.caps=[]
        self.count=[0,0,0]
        self.rng=Random(804701)

    def add(self,verts,faces,tint,slot):
        # The cap cross-section in tingying_shore has six rows of seven
        # vertices. Keep its actual return, lip and chip, not a nominal Z.
        if slot=='Stone' and len(verts)==42 and 144 < verts[-1][2] < 154:
            self.caps.append(verts)
        self.target.add(verts,faces,tint,slot)

    def ell(self,centre,radii,tint,slot,n,rings):
        # The old plant sockets were four overlapping ellipsoids. Record
        # their centres but anchor the moss to the actual stone instead.
        assert slot=='Leaf' and n==9 and rings==4
        self.sockets.append((centre,radii,tint))

    def root_moss(self):
        from mathutils import Vector
        rng=Random(34017)
        assert len(self.sockets)==60
        # Interpolate the two highest courses of cap facets near each root.
        for centre,radii,tint in self.sockets:
            wall_axis=0 if abs(centre[0])>abs(centre[1]) else 1
            along=1-wall_axis
            caps=[c for c in self.caps if c[2][wall_axis]*centre[wall_axis]>0
                  and abs(c[2][wall_axis])>2952 and abs(c[6][wall_axis])>2952]
            colour=tuple((int(tint[i:i+2],16)/255.)**2.2 for i in (0,2,4))
            for i in range(5):
                x=centre[along]+(i-2)*min(4.,radii[along]*.18)+rng.uniform(-.9,.9)
                def gap(edge):
                    c,k=edge
                    low,high=sorted((c[k][along],c[k+1][along]))
                    return abs(x-max(low,min(x,high)))

                a,b=min(((c,k) for c in caps for k in range(30,34)),key=gap)
                frac=max(.04,min(.96,(x-a[b][along])/(a[b+1][along]-a[b][along])))
                row=4 if rng.random()<.68 else 3
                k=b-(4-row)*7
                low,high=(Vector(mix(a[k+h],a[k+h+1],frac)) for h in (0,7))
                centre3=low.lerp(high,rng.uniform(.29,.62) if row==4 else rng.uniform(.71,.97))
                w=(Vector(a[b+1])-Vector(a[b])).normalized()
                h=high-low
                h=(h-w*w.dot(h)).normalized()
                normal=w.cross(h)
                if normal.dot(centre3)>0:
                    w.negate()
                    normal.negate()
                verts,fs,dye,uv=[],[],[],[]
                r=rng.uniform(1.48,3.46)
                for layer,(size,z,light) in enumerate(((1.,-.45,.43),(.71,.19,.84))):
                    for m in range(7):
                        angle=tau*m/7.+layer*.13
                        tangent=w*1.46*cos(angle)+h*.8*sin(angle)
                        verts.append(tuple(centre3+r*(tangent*size*rng.uniform(.75,1.17)+z*normal)))
                        dye.append(tuple(c*light for c in colour))
                        uv.append((6.5+size*.46*cos(angle),.5+size*.46*sin(angle)))
                        if layer:
                            q=(m+1)%7
                            fs.extend(((m,q,q+7,m+7),(m+7,q+7,14)))
                verts.append(tuple(centre3+normal*r*.45))
                uv.append((6.5,.5))
                dye.append(tuple(c*1.25 for c in colour))
                self.target.leaf_uv(verts,fs,dye,uv)

    def leaf_uv(self,v,faces,dye,uv):
        from mathutils import Vector
        # Only the fern and ivy profiles use these shoulder stations.
        fern=len(v)==10 and uv[3][1]==.36
        ivy=len(v)==16 and uv[3][1]==.22
        if not fern and not ivy:
            self.count[0]+=1
            self.target.leaf_uv(v,faces,dye,uv)
            return
        self.count[1 if fern else 2]+=1
        rootp,tip=Vector(v[1]),Vector(v[-1])
        axis=tip-rootp
        length=axis.length
        axis.normalize()
        k=4 if fern else 7
        chord=Vector(v[k+1])-Vector(v[k-1])
        wing=(chord-axis*axis.dot(chord)).normalized()
        n=axis.cross(wing).normalized()
        if n.x*rootp.x+n.y*rootp.y>0: n.negate()
        # A shaded central crease, asymmetric shoulders and a pendant tip.
        phase=self.rng.uniform(0.,tau)
        bow=self.rng.uniform(.065,.148)
        twist=self.rng.uniform(-.38,.38)
        gain=self.rng.uniform(.81,1.12)
        stations=((0.,.043),(.19,.132),(.44,.161),(.68,.123),(.86,.068)) if fern else (
            (0.,.034),(.105,.227),(.214,.328),(.33,.376),(.451,.371),
            (.57,.318),(.685,.241),(.81,.132),(.923,.055))
        verts,fs,colors,tex=[],[],[],[]
        lanes=(-1.,-.54,0.,.54,1.) if ivy and length>13 else (-1.,0.,1.)
        stride=len(lanes)
        for i,(t,width) in enumerate(stations):
            base=len(verts)
            mid=rootp+length*(axis*t+sin(pi*t)*(bow*n+.059*cos(phase)*wing))
            tone=mix(dye[1],dye[-1],sin(t*pi*.65)**.72)
            for sign in lanes:
                spread=width*sign*(1.+.115*sin(phase+3.2*t)*sign+.07*cos(phase+16.*t+sign))
                roll=spread*twist*(t-.33)-abs(spread)*(.14+.21*abs(sign)+.14*sin(phase+4.*t))
                fold=0. if fern else (.089*sin(min(1.,t/.33)*pi)*abs(sign))
                point=mid+length*(wing*spread+n*roll-axis*fold)
                verts.append(tuple(point))
                light=gain*(.91+.083*sign if sign else 1.16)
                colors.append(tuple(c*light for c in tone))
                tex.append(((4.5 if fern else 2.5)+.5*sign,t))
            if i:
                for k in range(base,base+stride-1):
                    fs.append((k-stride,k,k+1,k+1-stride))
        k=len(verts)
        verts.append(v[-1])
        colors.append(dye[-1])
        tex.append((4.5 if fern else 2.5,1.))
        fs.extend((j,k,j+1) for j in range(k-stride,k-1))
        self.target.leaf_uv(verts,fs,colors,tex)

    def finish_bank(self):
        from mathutils import Vector
        self.root_moss()
        rng=Random(7811)
        flecks=Random(24174)
        mats=0
        for cap in self.caps:
            if rng.random()<.27:
                continue
            # Facets 3 and 4 of the front share the rolled seam. Interpolate
            # the actual front edge along one end of the stone.
            j=rng.choice((2,5))
            lo,hi=[Vector(cap[i*7+j]) for i in (3,4)]
            left,right=[Vector(cap[i*7+j+1]) for i in (3,4)]
            along=(right-hi).normalized()
            wall=(hi-lo).normalized()
            normal=wall.cross(along).normalized()
            if normal.dot(hi)>0: normal.negate()
            # Sparse scalloped mounds, embedded at the base. Each small
            # cushion has an irregular shoulder and a brighter growing tip.
            size=rng.uniform(1.2,2.6)
            seam_length=(right-hi).length
            last=-1.
            for step in range(rng.randint(5,11)):
                t=.5+.13*sin(step*.93)+rng.uniform(-.115,.115)
                along_edge=(step+.45)*size*.72/seam_length
                # Keep a monotone walk along the lip even for short stones.
                along_edge=.94*(1.-1./(1.+along_edge))
                assert last < along_edge < 1.
                last=along_edge
                u=along_edge if j==2 else 1.-along_edge
                origin=lo.lerp(hi,t).lerp(left.lerp(right,t),u)
                r=size*rng.uniform(.67,1.27)*(1.-.044*step)
                shade=rng.choice(('60723C','788246','637345','738241','52673B'))
                rgb=tuple((int(shade[k:k+2],16)/255.)**2.2 for k in (0,2,4))
                verts,fs,dye,uv=[],[],[],[]
                for row,(span,d,light) in enumerate(((1.,-.31,.52),(.82,.12,.91),(.39,.27,1.13))):
                    for k in range(6):
                        a=tau*k/6+.18*row
                        w=span*rng.uniform(.83,1.19)
                        p=origin+r*(w*(1.49*cos(a)*along+1.07*sin(a)*wall)+normal*d)
                        verts.append(tuple(p))
                        dye.append(tuple(c*light for c in rgb))
                        uv.append((6.+k/6.,.12+.35*row))
                        if row:
                            n=row*6+k
                            m=row*6+(k+1)%6
                            fs.append((n-6,m-6,m,n))
                fs.append(tuple(range(12,18)))
                if along.cross(wall).dot(normal)<0:
                    fs=[tuple(reversed(f)) for f in fs]
                self.target.leaf_uv(verts,fs,dye,uv)
                # Peripheral cushions share a buried skirt with the larger
                # colonies. Jitter them independently of the planting seed.
                for _ in range(2):
                    a=flecks.uniform(0.,tau)
                    centre=origin+(.89*cos(a)*along+.96*sin(a)*wall)*r
                    radius=r*flecks.uniform(.24,.58)
                    base=[]
                    for k in range(6):
                        phi=tau*k/6
                        base.append(tuple(centre+radius*(cos(phi)*along+sin(phi)*wall-normal*.24)))
                    base.append(tuple(centre+normal*r*.16))
                    triangles=[(j,(j+1)%6,6) for j in range(6)]
                    if along.cross(wall).dot(normal)<0:
                        triangles=[tuple(reversed(f)) for f in triangles]
                    self.target.leaf_uv(base,triangles,[tuple(.63*v for v in rgb)]*6+
                                        [tuple(1.33*v for v in rgb)],
                                        [(6.5+.36*cos(tau*j/6),.5+.36*sin(tau*j/6))
                                         for j in range(6)]+[(6.5,.5)])
                mats+=1
        print('TAITING_PROFILE blades fern ivy',self.count,'caps',len(self.caps),'moss',mats,flush=True)
        assert self.count==[2065,1204,1050] and len(self.caps)==91 and mats==507


if __name__=='__main__':
    import yihe
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if not args:
        yihe.generate('Taiting',out,Margin,bank_only=True)
    else:
        from tingying_check import check
        assert args in (['--check'],['--publish'])
        study=out/'study.blend'
        check(study,directory=out,expected={'SM_TaitingBank':['Stone','Leaf','Wood']},
              on_fbx=lambda obj:yihe.atlas(obj,out/'T_TaitingShore.png',bank_lanes=(0,2,4,6)))
        if '--publish' in args:
            master=root/'Art/JinCi_Taiting.blend'
            with study.open('rb') as src, master.open('xb') as dst:
                shutil.copyfileobj(src,dst)
            assert master.read_bytes()==study.read_bytes()

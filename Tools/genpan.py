"""Replace selected west court plant rings. Blender axes, centimetres."""
from math import cos, sin, tau
from random import Random
import bpy
import numpy as np
from mathutils import Vector as V
import grove_source as grove

Z=V((0,0,1))


def radial(angle):
    return V((cos(angle),sin(angle),0))


def sites(*, south=False, wall=False):
    # Both source generators traverse the original dense trees in order.
    # Cross-check each association against the four existing stone centres.
    stems=sorted((part.start for key,items in grove.groups.items() if key.startswith('Court_')
                  for part,_,_ in items))
    src=bpy.data.objects['SM_Undergrowth'].data
    assert len(stems)==71 and len(src.polygons)==952*len(stems)
    rings=grove.read(src.vertices,'co',3,np.float32).reshape(len(stems),4,566,3)
    found={}
    for i,start in enumerate(stems):
        trunk=grove.points[start:start+9]
        center=trunk.mean(axis=0)
        radius=float(np.linalg.norm(trunk[0]-center))
        stones=rings[i,:,0,:2].mean(axis=0)
        assert np.linalg.norm(center[:2]-stones)<115,(i,center,stones)
        x,y,z=center
        if south:
            # Index 41 shares a ring with tile 8. Keep it intact.
            if wall and 34<=i<=40:
                assert abs(x)<2100 and 5500<y<5810 and abs(z-145)<1 and 45<radius<84
                found[i]=(V((x,y,150)),radius)
            elif abs(x)<2300 and 4000<y<4800:
                assert 149<z<151 and 38<radius<52
                found[i]=(V((x,y,150)),radius)
        elif x < -3700 and 2000<abs(y)<4900:
            assert 147<=z<=151 and 18<radius<90
            found[i]=(V((x,y,150)),radius)  # Bank and OuterCourt gameplay surfaces
    expected={11,12,13}
    if wall: expected.update(range(34,41))
    assert (set(found)==expected if south else len(found)==16)
    return found


def finish_layers(src,points,loops,starts,size,materials,colors,roots):
    # In the authored garden, a 17-triangle green fan lies under each
    # group of rocks. Remove only the fans centred in our replacement beds.
    # Keep the existing stones but shade their moss with mineral detail.
    keep=np.ones(len(size),np.bool_)
    centers=np.array([list(v)[:2] for v,r in roots.values()])
    def near(point,d):
        return np.linalg.norm(centers-point[:2],axis=1).min()<d
    leaf=src.materials.find('Leaf')
    stone=src.materials.find('Limestone')
    assert min(leaf,stone)>=0
    last=loops[starts+size-1]
    candidates=np.flatnonzero((size==3)&(materials==leaf)&(abs(points[last,2]-161)<.01))
    for i in candidates:
        if not keep[i] or not near(points[last[i]],100): continue
        if i+17<=len(size) and np.all(last[i:i+17]==last[i]) and np.all(size[i:i+17]==3):
            keep[i:i+17]=False
    assert (~keep).sum()>0 and (~keep).sum()%17==0
    caps=0
    for i in np.flatnonzero((size==9)&(materials==leaf)):
        if not near(points[last[i]],280): continue
        assert i>=27 and np.all(size[i-27:i]==4)
        assert np.all(np.isin(materials[i-27:i+1],[stone,leaf]))
        # Share pigment across each chipped edge, retaining each corner's
        # ambient visibility. The upper ring blends into exposed mineral.
        corners=slice(starts[i-27],starts[i]+9)
        ids=loops[corners]
        moss=colors[starts[i]:starts[i]+9,:3].copy()
        mineral=colors[starts[i-18]:starts[i-9],:3].copy()
        top=ids[-9:]
        ring=set(top-9)
        for v in np.unique(ids):
            if v in top or (v in ring and sin(float(v)*1.85)>.22):
                colors[corners,:3][ids==v]=moss[v%len(moss)]
            elif v in ring:
                colors[corners,:3][ids==v]=mineral[v%len(mineral)]
        materials[i-27:i+1]=stone
        caps+=1
    assert caps>0
    print('JC_GENPAN_LAYER removed_beds',int((~keep).sum()//17),'stone_caps',caps)
    return keep


class Bed:
    def __init__(self,wind=False):
        self.wind=wind
        self.xyz,self.faces,self.slots,self.colors,self.uv=[],[],[],[],[]
        self.materials=[bpy.data.materials[n] for n in ('Limestone','Bark','Leaf')]

    def add(self,slot,verts,faces,dye,light,uv=None):
        base=len(self.xyz)
        self.xyz.extend(verts)
        if uv is None:
            uv=[(p.x/157,p.y/157) for p in verts]
        for f in faces:
            self.faces.append(tuple(base+i for i in f))
            self.slots.append(slot)
            for i in f:
                gain,ao=light[i]
                self.colors.append((*[min(1,c*gain) for c in dye],ao))
                self.uv.append(uv[i])

    def chunk(self,shrub=False,wood=False,*,south=False,wall=False,east=False,pocket=False):
        a=lambda x:np.array(x,np.float32)
        xyz=a(self.xyz)
        if pocket:
            assert xyz[:,0].min()>3100 and set(self.slots)=={0,1,2}
        elif east:
            assert xyz[:,0].min()>3400 and xyz[:,1].min()>2250 and set(self.slots)=={0,1,2}
        elif south:
            assert np.all(np.isfinite(xyz)) and abs(xyz[:,0]).max()<2370
            assert 3840<xyz[:,1].min() and xyz[:,1].max()<(6100 if wall else 4970)
            assert 110<xyz[:,2].min() and xyz[:,2].max()<365
            assert set(self.slots)==({1} if wood else {2} if shrub else {0,1,2})
        elif wood:
            assert set(self.slots)=={1} and xyz[:,0].max()<-2350
            assert 141<xyz[:,2].min()<150 and xyz[:,2].max()<365
        elif shrub:
            assert set(self.slots)=={2} and xyz[:,0].max()<-2350
            assert xyz[:,2].min()>150 and xyz[:,2].max()<365
        else:
            assert xyz[:,0].max()<-3430 and abs(xyz[:,1]).min()>1800
            assert xyz[:,2].min()>100 and xyz[:,2].max()<310
        indices=np.array([i for f in self.faces for i in f],np.int32)
        sizes=np.array([len(f) for f in self.faces],np.int32)
        assert len(indices)==len(self.uv)==len(self.colors)
        return (xyz,indices,sizes,self.materials,np.array(self.slots,np.int32),
                a(self.colors),a(self.uv),None)

    def grow(self,index,base,radius,*,fine=False,wall=False,sparse=False):
        if fine:
            from qinggen import blade,edge as ground
            tips=[]
        rng=Random(117081+index*181)
        r=rng.uniform
        bias=r(0,tau)
        broad=r(108,145)+.43*radius
        def limit(a):
            return broad*(.91+.17*cos(a-bias)+.095*sin(3*a+bias)+.052*sin(7*a))
        # A dark irregular loam bank with its rim buried in the paving.
        count=21
        pts=[base+Z*13]
        faces=[]
        shades=[(.43,.43)]
        for i in range(count):
            a=tau*i/count
            d=radial(a)*limit(a)*r(.91,1.09)
            pts.extend([base+d*.69+Z*r(2,7),base+d-Z*r(1.2,3.6)])
            shades.extend([(r(.62,1.19),.86),(.9,.71)])
            j,k=1+i*2,1+(i+1)%count*2
            faces.extend([(0,j,k),(j,j+1,k+1,k)])
        self.add(0,pts,faces,(.128,.103,.055),shades)

        # Open-bottom buttresses flare out of the measured trunk ring.
        # Continuous UVs run around and along each crest, including the bend.
        def root(anchor,a,run,width,high):
            f,w=radial(a),radial(a+tau/4)
            bend=r(-.26,.26)
            pts,uv,shades,faces=[],[],[],[]
            for j,(t,scale,h) in enumerate(((0,1.,1.),(.20,1.07,.58),(.45,.80,.34),
                                              (.72,.54,.21),(.9,.34,.13),(1.,.18,0.))):
                p=anchor+f*(run*t)+w*(run*bend*sin(t*4.8)*t)
                if fine and t>=.72:
                    scale*=1.-.52*(t-.72)/.28
                    h*=1.-.5*(t-.72)/.28
                    if t==1.: tips.append((p,f,w,run))
                for k,(side,crown) in enumerate(((-1,0),(-.62,.72),(-.11,1),(.53,.75),(1,0))):
                    v=p+w*(width*scale*side)+Z*(-3+high*h*crown*r(.88,1.13))
                    pts.append(v)
                    uv.append((k*width/185,t*run/112))
                    shades.append((.67+.54*crown,.46+.48*crown))
                    if j and k:
                        n=j*5+k
                        faces.append((n-6,n-1,n,n-5))
            self.add(1,pts,faces,(.142,.078,.049),shades,uv)
        n=rng.randint(5,7)
        for i in range(n):
            a=bias+tau*(i+r(-.22,.22))/n
            start=base+radial(a)*radius*.58
            run=max(56,limit(a)*r(.94,1.27)-radius*.58)
            root(start,a,run,radius*r(.35,.61),radius*r(1.16,1.79))

        if fine: ground(self,base,index,tips,distant=wall or sparse)

        # Group low stones into one or two broken arcs. Tilted top surfaces,
        # smaller chips and tufts spread past the main pocket on one side.
        for i in range(14):
            a=bias+(0 if i%3 else 3.6)+r(-1.15,1.15)
            d=limit(a)*r(.56,1.21)
            pivot=base+radial(a)*d
            size=r(16,38) if i<5 else r(5,15)
            height=size*r(.39,.86)
            pts=[pivot+Z*height]
            shades=[(1.17,.99)]
            faces=[]
            for j in range(6):
                ray=radial(tau*j/6)*r(.82,1.17)*size
                ray.y*=.76
                pts.extend([pivot+ray-Z*4,pivot+ray*r(.39,.84)+Z*height*r(.41,.91)])
                shades.extend([(.64,.62),(r(.91,1.13),.89)])
                q,u=1+j*2,1+(j+1)%6*2
                faces.extend([(q,u,u+1,q+1),(q+1,u+1,0)])
            self.add(0,pts,faces,rng.choice([(.30,.31,.29),(.19,.21,.16),(.21,.185,.17)]),shades)

        if wall:
            from qiangyin import colony
            colony(self,index,base,radius)

        # Bend taller leaves through a third section. Vary pitch and width
        # within a tussock; sunward tips are lighter than the lower sheath.
        for i in range(rng.randint(6,9) if wall or sparse else rng.randint(15,19)):
            a=bias+(1.8 if i%3 else -.8)+r(-1.26,1.26)
            distance=limit(a)*r(.58,1.16)
            site=base+radial(a)*distance
            height=r(26,48) if wall or sparse else r(18,42) if i%3 else r(42,71)
            dye=rng.choice([(.118,.196,.052),(.092,.137,.035),(.19,.224,.068),(.086,.16,.058)])
            for k in range(rng.randint(10,14)):
                angle=a+2.4*k+r(-.32,.32)
                f,w=radial(angle),radial(angle+tau/4)
                p=site+f*r(0,13)-Z*2
                h=height*r(.54,1.18)
                arch=r(.39,1.16)
                mid=p+Z*h*.74+f*h*arch*.35
                end=p+Z*h*(1.31-.55*arch)+f*h*arch+w*r(-8,8)
                half=r(.64,1.85)
                rim=(w+Z*r(-.58,.58))*half
                if fine:
                    blade(self,p,f,w,h,arch,end,half,rim,dye,r(1.34,1.97))
                    continue
                points=[p-w*half*.48,p+w*half*.48,mid-rim,mid+rim]
                light=[(.35,1),(.39,1),(.94,1),(1.10,1)]
                uv=[(0,0),(1,0),(0,.55),(1,.55)]
                faces=[(0,1,3,2)]
                if h>38:
                    curl=mid.lerp(end,.5)+Z*h*.075-f*h*.05
                    edge=(rim*.41+w*half*.21)
                    points.extend([curl-edge,curl+edge])
                    light.extend([(1.13,1),(1.27,1)])
                    uv.extend([(0,.78),(1,.78)])
                    faces.append((2,3,5,4))
                n=len(points)
                if self.wind:
                    uv=[(44.+u,v) for u,v in uv]
                    light=[(gain,v*v) for (gain,_),(_,v) in zip(light,uv)]
                self.add(2,points+[end],faces+[(n-2,n-1,n)],dye,
                         light+[(r(1.34,1.97),1)],uv+[(44.5 if self.wind else .5,1)])

        # Fold small asymmetrical fallen scales along a low central vein.
        for i in range(25):
            a=bias+1.7+r(-1.25,1.25) if i%2 else r(0,tau)
            p=base+radial(a)*limit(a)*r(.81,1.41)+Z*r(.24,.49)
            f=radial(a+r(-2,2))*r(4,10)
            w=V((-f.y,f.x,0))*r(.09,.19)
            ridge=p+f*.48+Z*r(.13,.67)
            pts=[p-Z*.61,p+f*.27-w*.63,p+f*.66-w,p+f+w*.36-Z*.54,
                 p+f*.77+w*.84,p+f*.35+w,ridge]
            self.add(2,pts,[(j,(j+1)%6,6) for j in range(6)],
                     rng.choice([(.24,.139,.037),(.107,.087,.029),(.17,.149,.062)]),
                     [(.61,1),(.72,1),(.85,1),(.99,1),(.83,1),(.78,1),(1.32,1)])

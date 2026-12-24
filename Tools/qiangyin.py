"""Broken fern colonies in the shade of the seven south wall cypresses."""
from math import sin, pi, tau
from random import Random
from genpan import Z,radial


# Tuft bearing, spread, reach and colour vary across the wall. Positive Y
# points into the wall, so larger fronds open into the courtyard.
POCKETS={
    34:((-1.8,.59,68),(-.38,.38,36)),
    35:((-2.53,.44,52),),
    36:((-.6,.58,71),(-2.22,.27,32)),
    37:((-2.12,.35,41),),
    38:((-2.53,.46,46),(-1.,.65,58)),
    39:((-.33,.44,42),),
    40:((-2.75,.33,66),(-1.9,.22,29)),
}


def colony(bed,index,base,radius,*,pockets=POCKETS):
    rng=Random(37319+index*109)
    r=rng.uniform
    for bearing,spread,length in pockets[index]:
        for i in range(3):
            o=base+radial(bearing+spread*(i-1))*max(108.,radius*1.72)*r(.91,1.22)-Z*1.4
            for j in range(6):
                a=bearing+tau*j/6+r(-.44,.44)
                f,w=radial(a),radial(a+tau/4)
                size=length*r(.94,1.46)
                lean=r(.50,1.06)
                crest=r(.79,1.02)
                tint=rng.choice(((.136,.241,.076),(.087,.177,.059),(.201,.279,.074),
                                 (.081,.194,.099),(.171,.205,.047)))
                stem,faces,uv,gain=[],[],[],[]
                def point(t):
                    return o+f*(size*lean*t**1.59)+Z*size*t*(1.75*crest-.95*lean*t)
                for k in range(8):
                    t=k/7
                    c=point(t)
                    half=.86-.52*t
                    stem.extend((c-w*half,c+w*half))
                    uv.extend(((40.47,.08+.84*t),(40.53,.08+.84*t)))
                    gain.extend([(.51+.65*t,t*t)]*2)
                    n=k*2
                    if k: faces.append((n-2,n-1,n+1,n))
                    if k<2: continue
                    # Staggered, keeled pinnae along the arch. The base and
                    # midrib use the same wind weights as their parent stem.
                    for sign in (-1,1):
                        u=t-(.046 if sign<0 else 0)
                        v=(t-u)*7
                        p=c.lerp(point(t-1/7),v)
                        weight=(1.-v)*t*t+v*(t-1/7)**2
                        m=size*(.066+.228*sin(pi*u)) * r(.82,1.06)
                        tip=p+(w*sign+f*.71+Z*r(.13,.52))*m
                        rib=p.lerp(tip,.46)+Z*m*.18
                        edge=(f-w*sign*.48)*m*.325
                        bed.add(2,[p,rib-edge,rib,rib+edge,tip],
                                [(0,1,2),(0,2,3),(1,4,2),(2,4,3)],tint,
                                [(g*(.93+.85*u),weight) for g in (.57,.82,1.21,.96,1.27)],
                                [(40.5,0),(40.,.46),(40.5,.46),(41.,.46),(40.5,1)])
                bed.add(2,stem,faces,(.178,.221,.071),gain,uv)

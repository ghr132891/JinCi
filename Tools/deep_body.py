"""The guardian's loose lateral skin in bind centimetres.

Follow the poster's continuous shoulder slope. The pockets of folded hide,
wet crests, and individual tassels are an interpretation for close shots.
"""
from math import cos, sin, pi, exp
from random import Random
from mathutils import Vector as V
import abyss_body


def folds(x, t, sy):
    # Stagger the grooves either side of the spine. Quieter ridges across
    # the forehead let the cave light describe the shape of the entire skull.
    phase = .254*x + 1.2*sin(.093*x + sy*3.2) - 4.2*sy*sy + .53*sy
    neck = exp(-((x-91.)/62.)**2)*max(0., t)**.71
    return neck*(.81*sin(phase)-1.57*(.5+.5*cos(phase*1.62))**6)


def profile(g,part,index,x,y,z):
    x,y,z = abyss_body.profile(g,part,index,x,y,z)
    if part == 'NewtTail' or (part == 'NewtDetail' and
            (index >= g.rig.bronze_start or any(a<=index<b for a,b in g.rig.limbs.values()))):
        return x,y,z
    # Broaden upper lip and mandible together. Leave the hinge and tip height.
    cheek = g.ease(x,118.,188.)
    y *= 1.+.084*cheek
    z -= 3.75*g.ease(z,44.,81.)*g.ease(x,95.,166.)*g.ease(x,234.,188.)
    return x,y,z


def shoals(g):
    # Each pleat has a rolled outer lip and a thin return into the flank.
    # Shape and colour the same closed cross section so crevices stay dark
    # under chest breathing. All points follow the existing weight field.
    rng=Random(5389)
    loam, tar, clay, reed = map(g.colour, '402E2B 1B191D 614439 464632'.split())
    for side in (-1,1):
        def at(q,a,lift=0.):
            p=V(g.position(g.curve(g.trunk,q),a if side>0 else pi-a))
            return p+V((0.,side*cos(a),sin(a)))*lift
        for i,(start,end,mid,wide,height) in enumerate((
                (2.66,8.93,-.264,.095,4.35),(3.24,9.47,-.053,.126,6.14),
                (4.13,10.12,.154,.119,5.42),(6.69,11.60,.32,.109,4.25),
                (7.2,12.75,.622,.176,4.6),(8.4,13.67,.85,.13,3.1))):
            rows=[]; tones=[]
            for j in range(62):
                u=j/61
                q=start+(end-start)*u
                x=g.curve(g.trunk,q)[0]
                lobes=.78+.166*sin(q*4.23+side+i*1.71)+.09*sin(x*.23-i)
                spread=(.032+.968*sin(pi*u)**.64)*lobes
                v=mid+.077*cos(.072*x+side*.53+i*.31)+.029*sin(x*.16+i*1.25)
                v+=.083*sin(q*1.91+i*1.53)*sin(pi*u)**2
                if i>=3: v+=.23-.46*u
                row=[]; dye=[]
                for k in range(12):
                    a=k*pi/6.
                    angle=v+spread*wide*(cos(a)-.43*sin(a))
                    ripple=g.fbm(x,angle*44.,4.3*side,.19)
                    lift=spread*height*(.55+sin(a)*.88+.29*ripple)-1.48
                    p=at(q,angle,lift)
                    row.append(p)
                    c=g.mix(g.skin(p,sin(angle)),loam,.16)
                    c=g.mix(c,tar,.64*g.ease(cos(a),-.1,-.93))
                    dye.append(g.mix(c,clay,.17*g.ease(sin(a),.36,1.)))
                if side>0:
                    row.reverse(); dye.reverse()
                rows.append(row); tones.append(dye)
            g.flesh(rows,tones)
        # Trailing detritus collects against the front of the casting.
        # Ends separate in groups, leaving areas of unobstructed skin.
        for i in range(16):
            q0=rng.uniform(4.1,10.6)
            a0=rng.uniform(.84,1.49)
            drop=rng.uniform(.48,1.03)
            phase=rng.uniform(0.,6.)
            size=rng.uniform(.48,1.78)
            drift=rng.uniform(-.53,.62)
            c=g.mix(tar,loam,rng.uniform(.08,1.))
            def root(t):
                q=q0+drift*t+.086*sin(13*t+phase)
                a=a0-drop*t+.039*cos(17*t+.34*phase)
                return at(q,a,1.5+1.64*sin(t*6+phase))
            cord=[root(j/23) for j in range(24)]
            g.sweep(cord,[.18+size*sin(pi*j/23)**.67 for j in range(24)],c,g.wet,6)
            for part in (.35,.68):
                start=root(part)
                d=rng.uniform(8.,24.)
                w=rng.uniform(-6.,7.)
                path=[start,start+V((1.6,side*3.,-2.4)),start+V((w,side*6.,-d*.76)),
                      start+V((w-.84,side*5.,-d))]
                g.ridge(path,[.51,size*.79,size*.45,.046],reed if i%3==2 else c,g.wet,5,3)
            for j in (5,9,12,17):
                h=rng.uniform(.5,2.27)
                g.oval(cord[j],(.08,side*.78,.57),(h,h*1.4,h*.83),
                       g.mix(c,clay,rng.uniform(.04,.68)),g.wet,7,4)

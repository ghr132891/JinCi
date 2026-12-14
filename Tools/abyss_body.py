"""Sculpt the nape, back and side membranes of the drowned spring keeper.

The artwork has a single taper from the vessel to the nose. Apply the
same continuous field to the skin, the whisker roots and the moving jaw
before computing the final weights. All dimensions in rig centimetres.
"""
from math import cos, sin, pi, exp
from random import Random
from mathutils import Vector


def folds(x, t, sy):
    shoulder = exp(-((x-88.) / 82.)**2)
    phase = .386*x - 3.73*sy*sy + .76*sin(.184*x+2.8*sy)
    trough = (.5+.5*cos(phase))**7
    high = max(0., t)**.77
    top = shoulder*(.931*sin(phase)-1.18*trough)*high
    ribs = .58*cos(phase*1.91+.79*t) + .37*sin(phase*2.7)
    return top + shoulder*exp(-((t-.48)/.42)**2)*ribs


def barbels(g, s):
    # Broken pairs on the cheeks, short inner ones below the nostrils.
    # A stiffer root gives way to a pendulous curve near the waterline.
    for j,(q,a,reach,drop) in enumerate(((15.13,.16,17.,22.),
                                         (16.82,.145,29.,31.),
                                         (18.22,.15,26.,29.),
                                         (19.46,.086,14.,18.))):
        q += .096*s*cos(j*1.35)
        p = Vector(g.position(g.curve(g.trunk,q),a if s>0 else pi-a))
        direction = Vector((g.ease(q,13.,19.1),s*g.ease(q,20.41,17.2),.06)).normalized()
        root = 1.56+.34*sin(1.3*j)
        k = reach*(1.+.133*s*sin(3.4*j+1))
        bend = Vector((-2.8+j*.52,s*1.73,-drop+.91*s*j))
        path = [p-direction*1.86,p+direction*3.1,p+direction*k*.49+bend*.117,
                p+direction*k*.88+bend*.43,p+direction*k+bend*.746,
                p+direction*k*.971+bend]
        start = len(g.points)
        g.ridge(path,[root,root*.962,root*.754,root*.52,.42,.035],g.reef,g.wet,7,4)
        for i in range(start,len(g.points)):
            u = ((i-start)//7)/20.
            band = (max(0.,cos(u*34.+j*.63))**6)*.44
            g.pigments[i] = g.mix(g.colour('443937'),g.colour('B59E7C'),band+.21*u)


def shoals(g):
    # Sparse mats of parasitic weed are concentrated along the broken
    # vessel and lateral folds. Avoid uniform tubercles on the nose.
    rng = Random(8031)
    red,amber,tar,cold = map(g.colour,'693F30 987653 30252A 344238'.split())
    for s in (-1,1):
        def at(u,a,lift=0.):
            x,y,z = g.position(g.curve(g.trunk,u),a if s>0 else pi-a)
            return Vector((x,y+s*lift*cos(a),z+lift*sin(a)))
        for i in range(13):
            u0 = 3.65+.538*i+rng.uniform(-.19,.11)
            depth = rng.uniform(.72,1.24)
            seed = rng.uniform(0.,pi)
            scale = rng.uniform(.76,1.73)
            def branch(t,diverge=0.):
                u = u0+.294*sin(t*4.1+seed)*t+.163*sin(t*8.34+i)+diverge
                a = 1.24-t*depth+.052*cos(t*13.+seed)
                return at(u,a,.66+1.14*sin(t*7.+i))
            dye = g.mix(tar,red,rng.uniform(.22,.86))
            cord = [branch(j/21) for j in range(22)]
            g.sweep(cord,[.091+scale*sin(pi*j/21)**.47 for j in range(22)],dye,g.wet,6)
            for f in (1,-1):
                root = rng.choice((4,6,8,10,12))
                path = [branch((root+j)/21,f*.371*(j/8)**1.22) for j in range(9)]
                g.sweep(path,[.079+.776*scale*(1.-(j/8)**3) for j in range(9)],cold if i%3 else red,g.wet,5)
                for k in (2,4,7):
                    v = path[k]
                    radius = rng.uniform(.69,2.47)
                    n = (.13,s*.856,.66)
                    c = g.mix(dye,amber,rng.uniform(.044,.53))
                    g.oval(v,n,(radius*1.23,radius*.971,radius*.954),c,g.wet,7,4)
            if i%3==1:
                # A drip curls free under its own weight at the edge of a fold.
                p = cord[15]
                fall = rng.uniform(13.,27.)
                g.ridge([p,p+Vector((1.3,4.*s,-4.)),p+Vector((4.2,5.*s,-fall*.67)),
                         p+Vector((2.16,6.31*s,-fall))],[1.25,1.54,.87,.052],tar,g.wet,6,4)
        for i in range(4):
            path = g.curve_on(g.trunk,'body',3.25+.72*i,11.39-.229*i,
                              lambda x,t:-.43+.169*i+.061*sin(.119*x+i*.724)+.21*t**4,s,52,.31)
            g.sweep(path,g.taper(len(path),1.66-.16*i),g.mix(g.reef,g.kelp,.52),g.wet,7)
        # Scattered collars sit across the neck, partially nested in the hide.
        for i in range(7):
            q = 8.31+.611*i
            path = [at(q+.423*cos(pi*j/36)+.19*sin(i*.8),.36+1.15*j/36,.076) for j in range(37)]
            g.sweep(path,g.taper(len(path),1.15+.27*sin(i)),g.mix(g.deep,g.reef,.58),g.wet,7)


def profile(g,part,index,x,y,z):
    if part=='NewtTail':
        return x,y,z
    if part=='NewtDetail':
        if index>=g.rig.bronze_start:
            # Keep the landing mark at the centre. The broken feet lean
            # backward just above the rim. Their highest tips clear the ring.
            return x-8.3*g.ease(z,127,171),y,z+31.8*g.ease(z,40,94)
        if any(a<=index<b for a,b in g.rig.limbs.values()):
            return x,y,z
    # Maintain the original sole and hinge. The neck is arched well above
    # the forelimbs and flares out where the upper arms meet the body.
    hump = g.ease(x,-133,-23)*g.ease(x,198,38)
    z += 38.7*g.ease(z,29.,95.)*hump
    z -= 6.48*g.ease(x,165.,238.)*g.ease(z,7.,25.)
    y *= 1.+.16*hump-.076*g.ease(x,127.,168.)-.176*g.ease(x,161.,227.)
    return x,y,z

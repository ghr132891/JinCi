"""Openwork dragon masks for the lower eaves of Shengmu Hall.

Local X follows the muzzle. The mouth, side folds, antlers and cut-away
locks are separate carvings on the same piece of timber. Units are cm.
"""
from math import cos, sin, pi, tau, exp, tanh
from random import Random
from mathutils import Vector as V


def build(g, origin, side, rank, seed):
    rng = Random(seed)
    center = V(origin)
    # The two inner dragons face the approach, with different amounts of
    # undercut. Farther out, turn inwards to show the brow in profile.
    yaw = pi + side*((.25, .45, .33, .57)[rank] + rng.uniform(-.058, .058))
    pitch = (-.158, -.067, -.213, -.106)[rank] + .038*side
    bank = (.032, -.123, .102, -.066)[rank]*side
    raised = rank == 2 and side == 1
    if raised:
        yaw += .29
        pitch = .415
    nose = V((cos(yaw)*cos(pitch), sin(yaw)*cos(pitch), sin(pitch)))
    ear = V((-sin(yaw), cos(yaw), 0))
    ear = ear*cos(bank) + nose.cross(ear)*sin(bank)
    crown = nose.cross(ear)
    width = (1.02, .95, .97, 1.045)[rank]
    gape = (0., 2.3, -2.6, 3.1)[rank] + 1.4*side
    if raised:
        gape = -10
    timber, bark, deep = '8C5938', '674127', '462A1E'
    rim, worn, light = 'A26D44', 'B98555', 'C39363'
    hollow, coal, teeth = '2D1A13', '1C1411', 'CEAA77'
    slot = 'Carving'

    def p(x, y, z):
        # Lift the tip away from the throat without raising the jaw.
        arch = max(0.,min(1.,(x-48)/30))
        z += 5.8*arch**2*(3-2*arch)*max(0.,min(1.,(z+21)/11))
        # Leave a sightline past the nostrils to the deep-set eyes.
        # Narrow the nasal bridge, keep the jaw and whisker tips broad.
        y *= 1-.201*exp(-((x-68)/22)**2)*exp(-(y/39)**4)*exp(-((z-6)/21)**4)
        q = center + nose*x + ear*(y*width) + crown*z
        # The backs of the antlers and the far cheek are carved away to
        # fit against the column. Keep the full round on the outward side.
        if q.x > 3152:
            q.x = 3152 + 17*tanh((q.x-3152)/17)
        return q

    def stitch(loops, shade):
        n = len(loops[0])
        fs = [(i+j, i+(j+1)%n, i+n+(j+1)%n, i+n+j)
              for i in range(0, (len(loops)-1)*n, n) for j in range(n)]
        end = (len(loops)-1)*n
        fs.extend([tuple(reversed(range(n))), tuple(range(end,end+n))])
        g.add([a for ring in loops for a in ring], fs, shade, slot)

    def head(profile, shade, n=20):
        # Wide brow, pinched bridge, flared nasal saddle and squared lower lip.
        loops = []
        for x, z, a, h, square in profile:
            ring = []
            for i in range(n):
                u = tau*i/n
                k = 1-square*cos(4*u)
                ring.append(p(x, a*cos(u)*k, z+h*sin(u)*k))
            loops.append(ring)
        stitch(loops, shade)

    def rail(points, radii, shade, n=7, steps=3):
        knots = list(map(V, points))
        arc, sizes = [], []
        for i, (b,c) in enumerate(zip(knots, knots[1:])):
            a,d = knots[max(0,i-1)],knots[min(i+2,len(knots)-1)]
            for j in range(steps):
                t = j/steps
                q = b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*(b-c)+d-a)))
                arc.append(p(*q))
                sizes.append(radii[i]+(radii[i+1]-radii[i])*t)
        g.tube(arc+[p(*knots[-1])], sizes+[radii[-1]], shade, slot, n)

    def relief(point, normal, r, h, layers, n=14):
        # Build the eye or naris as one continuous annulus, with the
        # dark patch recessed below the raised wooden rim.
        normal = V(normal).normalized()
        a = V((0,0,1)).cross(normal).normalized()
        b = normal.cross(a)
        loops = []
        for radius, lift, colour in layers:
            ring = []
            for j in range(n):
                u = tau*j/n
                q = V(point)+normal*lift+radius*(a*(r*cos(u))+b*(h*sin(u)))
                ring.append(p(*q))
            loops.append(ring)
        stitch(loops, lambda k:layers[min(len(layers)-1,1+k//n)][2])

    head([(-23,0,10,12,0),(-15,1,20,20,.02),(-6,3,28,27,.021),
          (7,4,33,29,.024),(15,4,32,27,.034),(24,4,27,22,.042),
          (30,3,23,18,.041),(39,1,20,14,.065),(51,2,20,14,.047),
          (60,3,23,15,.06),(70,4,21,14,.061),(76,3,16,11,.063),
          (79,3,9,7,.04),(80,3,4,4,.04)], timber, 28)
    head([(0,-9,16,8,.02),(10,-17,23,10,.03),(24,-26,24,9,.04),
          (37,-32+gape,21,7,.08),(56,-36+gape,19,8,.08),
          (68,-35+gape,18,8,.09),(74,-32+gape,15,7,.06),
          (78,-30+gape,9,5,.04),(79,-30+gape,3,3,.02)], bark)
    head([(14,-12,19,9,0),(24,-16,21,11,.04),(32,-19,19,10,.03),
          (43,-20+gape,14,5,.05),(47,-21+gape,10,3,.03)], hollow)
    head([(24,-20,14,4,.02),(36,-26+gape,16,5,.026),
          (55,-28+gape,14,6,.03),(67,-25+gape,10,5,.02),
          (71,-23+gape,6,3,.02)], '803D2B', 16)
    rail([(39,0,-21+gape),(55,0,-22+gape),(63,0,-21+gape),(68,0,-20+gape)],
         [.1,.68,.61,.14], deep, 6)
    # Projecting nose ridges step down from the bridge to the upper lip.
    for i in range(4):
        x,h = ((22,24),(29,20),(36,16),(44,14))[i]
        rail([(x+3,-12,h-5),(x+1,-9,h),(x-1,0,h+1.4),
              (x+1,9,h),(x+3,12,h-5)], [.24,2.6,3.1,2.6,.24],
             rim if i%2 else timber,7,2)
    # One continuous carving over the centreline, so the lit upper lip
    # keeps its bevel across the nose when the camera looks straight up.
    def lip(path,radii):
        rail(path+[(x,-y,z) for x,y,z in path[-2::-1]],
             radii+radii[-2::-1],rim,9)

    lip([(12,27,-3),(24,26,-5),(35,22,-10),(46,20,-11),
         (61,21,-10),(72,16,-9),(78,8,-8),(79,0,-8)],
        [3.3,4,3.8,4.2,4.4,4.7,4,3.4])
    lip([(13,26,-7),(23,25,-19),(36,21,-29+gape),(55,19,-32+gape),
         (69,16,-29+gape),(76,9,-28+gape),(77,0,-27+gape)],
        [3.1,3.5,4.2,4.5,4.1,3.6,3.1])
    head([(47,-35+gape,10,5,0),(55,-39+gape,17,7,.03),
          (64,-39+gape,16,8,.05),(70,-37+gape,13,6,.06),
          (75,-34+gape,6,3,.05)],timber,16)

    for sign in (-1,1):
        def line(path, radii, shade, n=7, steps=3):
            rail([(x,y*sign,z) for x,y,z in path],radii,shade,n,steps)

        def boss(point, normal, a, b, layers, n=14):
            point = (point[0], point[1]*sign, point[2])
            normal = (normal[0], normal[1]*sign, normal[2])
            relief(point,normal,a,b,layers,n)

        # Coal-coloured stones cupped in a deeply bevelled socket.
        boss((23,26.5,14.7),(.82,.60,.015),12.9,9.65,
             [(1.12,-5,deep),(1.17,-1,bark),(1.12,1.7,rim),(.94,3.3,worn),
              (.84,3.1,bark),(.79,2.3,deep),(.74,2.6,hollow),(.68,4,'85512B'),
              (.59,5.53,'BC8E54'),(.48,6.6,'92643B'),(.43,6.96,coal),
              (.29,7.64,coal),(.14,7.94,'34271F')],18)
        line([(38,8,10),(34,16,17),(29,25,23),(19,33,29),(4,38,26),
              (-4,44,26),(-4,43,33)],[1.3,4,6.4,7.2,5.3,3.1,.37],rim,10)
        line([(35,11,15),(32,20,23),(24,27,30),(14,35,34),(1,41,30)],
             [.2,1.8,2.5,1.7,.21],worn,6)
        line([(31,17,5),(28,22,2),(20,30,.5),(13,37,5),(6,41,12)],
             [.28,2.1,3.6,3.5,.28],rim)
        line([(32,16,3),(26,25,-2),(19,32,-3),(10,39,4)],
             [.35,1.02,1.15,.12],deep,6,2)
        # Cut two swept grooves between the cheek and the brow. The
        # underside is darker where the raised edges shelter it from wear.
        line([(34,18,13),(34,24,17),(29,29,21),(21,37,24),(10,41,24)],
             [1.1,1.61,1.73,1.46,.27],deep,7)
        line([(35,17,6),(32,23,6),(28,30,8),(21,35,12),(15,37,17)],
             [.6,1.54,2.3,1.85,.31],worn,8)
        # Nasal rims turn back inwards, leaving a hollow instead of a painted dot.
        boss((70.3,17.1,8.1),(.62,.69,.46),8.8,5.8,
             [(1,-7,bark),(1.16,-3,timber),(1.17,1,rim),(.96,5,rim),
              (.75,5.4,rim),(.58,5.1,worn),(.49,4.1,deep),(.42,3.8,hollow),(.28,3.43,coal)])
        line([(75,6,11),(65,10,19),(54,13,17),(48,19,8),(45,23,4)],
             [.4,3.1,4.4,3.5,.42],rim)
        line([(74,5,2),(76,10,-3),(67,21,-6),(52,22,-6),(39,22,0),
              (35,24,6)],[.24,2.1,2.8,2.6,1.97,.3],bark,6)
        for i in range(7):
            x = 36+5.8*i
            y = 17.5-.45*i-(2 if i==6 else 0)
            base = -10.1+i*.26
            length = (7,9,7,9,10,16,9)[i]+rng.uniform(-.71,.58)
            size = 3.29 if i==5 else rng.uniform(1.76,2.38)
            line([(x,y,base),(x+.6,y+.5,base-4),(x-.32,y,base-.73*length),
                  (x-2.7,y-.5,base-length)],[size,size*.86,size*.54,.14],
                 teeth if i==5 else worn,7,2)
        for i in range(3):
            x = 42+i*8
            z = -31+gape
            h = (7,14,7)[i]
            line([(x,16,z),(x+1.9,17,z+h*.58),(x,17.3,z+h)],
                 [2.72,2,.17],teeth if i==1 else light,6,2)
        # Forked horns and folded ears on the first three pairs.
        if rank!=3:
            high = (69,63,56)[rank]+rng.uniform(-3,2)
            path = [(-3,14,21),(5,19,36),(1,27,48),(-8,37,high-10),
                    (-10,47,high+1),(-3,48,high+8)]
            line(path,[9.5,8.1,6.3,5.1,3.1,.61],rim,10)
            line([(0,20,25),(9,24,37),(4,32,49),(-5,40,high-8),(-8,48,high)],
                 [2.1,2.3,1.6,1.2,.1],worn,6)
            line([(2,26,45),(6,35,high-14),(18,38,high-10),(22,37,high+3)],
                 [5.2,4.2,2.8,.3],rim)
            if rank==0:
                line([(-8,37,high-11),(-15,42,high-5),(-20,53,high-3),(-18,60,high+3)],
                     [4.2,3.6,2.3,.36],timber)
        else:
            # The outer pair has curls lying on the skull in place of horns.
            for k in range(3):
                a = 4.5+5*k
                line([(21,a,21),(10,a+2,31-k*1.8),
                      (0,a+5,33-k*1.2),(-7,a+10,29-k*1.4),
                      (-6,a+17,26-k*1.1),(2,a+18,28-k*1.4)],
                     [2.9,3.6,3.2,2.6,1.8,.23],timber if k==1 else rim)
        line([(-7,21,12),(-6,38,17),(-11,53,24),(-9,65,39),(-5,64,44)],
             [9,8,6.8,3.1,.31],timber,9)
        line([(-2,25,15),(-1,38,20),(-6,55,26),(-7,62,38)],
             [2.1,4.3,2.38,.09],deep,6)

        # Moustache in flat S curves, with the tip returning over clear air.
        curl = rng.uniform(-6,7)
        line([(55,18,0),(59,34,-1),(72,51,-14),(75,73,-15),
              (68,87,-3),(60,86,17+curl),(62,72,24+curl),
              (72,65,18+curl),(75,68,11+curl)],
             [5.5,4.6,3.7,3.1,2.62,2.14,1.87,1.21,.26],rim,8,4)
        # Offset combs in the mane reveal dark undercuts between the lobes.
        for i in range(7):
            h = 17-i*5.9
            sweep = rng.uniform(54,67)+3*sin(1.74*i)
            line([(13,22,h),(9,34,h-3),(3,44,h-6),(-6,sweep-7,h-1),
                  (-9,sweep,h+6-i),(-6,sweep+3,h+15-1.8*i)],
                 [5.9,6.2,5,3.6,2.1,.22],timber if i%2 else rim,7,3)
            line([(14,28,h),(12,36,h-4),(7,44,h-7),(-4,sweep-6,h-3)],
                 [.16,1.24,1.19,.17],bark,5,2)
        for i in range(5):
            u = 24-5*i
            line([(u,21,-12),(u+3,27,-25),(u,33,-36),(u-7,37,-48-3*i),
                  (u-5,39,-56-3*i)],[5.3,5.1,4.1,2,.17],rim if i%2 else timber,7,3)
        for i in range(5):
            a = 1.92+3.28*i
            h = -83+4.1*i+rng.uniform(-3.,3.)
            line([(65-3*i,a,-33+gape),(64-2*i,a+1,-44+gape),
                  (57-3*i,a+1,h+23),(56-4*i,a+7,h+10),(63-4*i,a+10,h+4),
                  (66-4*i,a+11,h)],
                 [4.1,4.7,3.9,2.82,1.38,.13],rim if i%2 else timber,7,3)

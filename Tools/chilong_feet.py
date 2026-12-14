"""Undercut limbs of the eight east portico carvings. Column space is in cm."""
from math import sin, cos, tau
from random import Random
from mathutils import Vector as V


def _sweep(g, knots, sizes, tone, n=8, sub=2, squash=1.):
    """Turn a sequence of tapering cuts, transporting the flat of the blade."""
    points, radii = [], []
    for i in range(len(knots)-1):
        a,b,c,d = knots[max(0,i-1)], knots[i], knots[i+1], knots[min(i+2,len(knots)-1)]
        for k in range(sub):
            t = k/sub
            points.append(b+(c-b)*t*t*(3-2*t)+((c-a)*(1-t)-(d-b)*t)*(.5*t*(1-t)))
            radii.append(sizes[i]*(1-t)+sizes[i+1]*t)
    points.append(knots[-1])
    radii.append(sizes[-1])
    vertices, faces = [], []
    u = (points[1]-points[0]).orthogonal().normalized()
    for i, (pos, radius) in enumerate(zip(points,radii)):
        axis = (points[min(i+1,len(points)-1)] - points[max(i-1,0)]).normalized()
        v = axis.cross(u).normalized()
        u = v.cross(axis)
        for j in range(n):
            a = tau*j/n
            vertices.append(pos + radius*(u*cos(a) + v*(squash*sin(a))))
            if i:
                k = (i-1)*n+j
                nxt = (i-1)*n+(j+1)%n
                faces.append((k,nxt,nxt+n,k+n))
    faces += [tuple(range(n-1,-1,-1)), tuple(range(len(vertices)-n,len(vertices)))]
    g.add(vertices,faces,tone,'Carving')


def build(g, frame, side, rank, seed):
    # Tuck the first joint into the flank. Alternating elbows cup the
    # air between coils. The raised right hand alludes to the V-shaped
    # carving at Shengmu Hall. Digit count, cuts and poses are stylised.
    rng = Random(seed)
    axis = V((3220,side*(341,805,1280,1770)[rank],0))
    up = V((0,0,1))
    for k,t in enumerate((.242,.475,.676,.873)):
        pair = rank==2 and side>0 and k>=2
        raised = pair and k==3
        if pair:
            t = .945 if raised else .921
        front = k>1
        c,n,r,f,s = frame(t+rng.uniform(-.009,.009))
        d = s*(side if k in (0,2) else -side)
        fw = f if front else -f
        warm = rng.choice(('8D5937','855032','93603A'))
        edge = rng.choice(('B67B4B','AB7347','B57946'))
        dark = '5D3525'
        tip = 'C29963'
        # Elbow, carpal joint and metacarpus lie on separate levels.
        root = c+n*(.34*r)
        bulge = c+d*(.7*r+4)+n*(r*.73)
        elbow = c+d*(r+10)+n*(r+11)-fw*(18 if front else 15)
        wrist = c+d*(r+28)+n*(r+5)+fw*8
        hand = c+d*(r+36)+n*(r+7)+fw*21
        # Keep the two lower, front-facing claws clear of the column,
        # with one reaching up and its counterpart rolling sideways.
        if k==1:
            wrist += n*4 + fw*(6 if rank==0 else -3)
            hand += n*6 + fw*(7 if rank==0 else -1)
        if pair:
            chest = axis + up*frame(1.)[0].z
            n = V((-1,0,0))
            d = V((0,-1 if raised else 1,0))
            fw = up if raised else -up
            if raised:
                bulge = chest+V((-72,-23,-43))
                elbow = chest+V((-65,-73,-89))
                wrist = chest+V((-60,-97,-66))
                hand = chest+V((-60,-108,-46))
            else:
                bulge = chest+V((-71,65,-43))
                elbow = chest+V((-67,96,-57))
                wrist = chest+V((-87,80,-96))
                hand = chest+V((-89,73,-114))
        # Twin ridges split away from the flesh at the elbow.
        path = [root,bulge,(bulge+elbow)*.5+fw*2,elbow,
                elbow.lerp(wrist,.34)+n*3,elbow.lerp(wrist,.72)+n*2,wrist,hand]
        cuts = [10.,14.,11.7,11.4,12.2,8.6,7.,6.] if pair else [8,11.2,10.2,8.8,9.5,7.1,5.95,6]
        _sweep(g,path,cuts,warm,11,3,.915)
        for sign in (-1,1):
            relief = [bulge+fw*(4*sign)+n*3,path[2]+fw*(5.9*sign)+n*6,
                      elbow+fw*(5.4*sign)+n*5.4,path[4]+d*(4.1*sign)+n*7.4,
                      path[5]+d*(3.2*sign)+n*5.3,wrist+d*(1.7*sign)+n*4.2]
            _sweep(g,relief,[.6,1.85,2.8,2.1,1.51,.52],edge,6,2)
        if pair:
            # The forward-facing pair protrudes beyond the dragon's
            # flank. Chisel long facets into the broad faces of the arm.
            for j in (-1,0,1):
                bank = (wrist-elbow).cross(n).normalized()
                ridges = [elbow.lerp(wrist,t)+n*h+bank*(j*w) for t,h,w in
                          ((.06,7,4),(.29,13.6,6),(.45,14,5.5),(.72,10.3,4.2),(.96,5,2))]
                _sweep(g,ridges,[.45,2.7,2.55,2.01,.17],edge if j==0 else warm,7,2)
                shoulder = [bulge.lerp(elbow,t)+n*h+fw*(j*w) for t,h,w in
                            ((0,8.,4),(.22,11.9,6),(.54,11.3,5),(.78,9,4),(.89,7,2))]
                _sweep(g,shoulder,[.42,2.38,2.82,1.74,.15],edge if j else warm,6,2)
        # The outer blade of each elbow has a swept, forked flame fringe.
        for i in range(4):
            u = (i-1.5)*4
            stem = elbow+d*u+n*3
            length = rng.uniform(21.,27.)-abs(u)*.85
            hair = [stem+fw*4,stem-fw*7+n*4,
                    stem-fw*(length*.69)+d*(u*.48)+n*8,
                    stem-fw*length+d*(u*.73)+n*(6+i),
                    stem-fw*(length+5)+d*(u*.72)+n*(13+i)]
            _sweep(g,hair,[2.1,4.1,3.2,1.84,.17],edge if i%2 else warm,6,2,.74)
        # Rotate the plane of the palm independently of the elbow.
        a = (.29,.68,.36,.8)[k]+rank*.092+rng.uniform(-.11,.10)
        lead = fw*cos(a)+d*sin(a)
        span = d*cos(a)-fw*sin(a)
        out = n
        if pair:
            lead,span,out = fw,V((0,1,0)),n
        def at(x,y,h):
            return hand + lead*x + span*y + out*h
        _sweep(g,[wrist,hand.lerp(wrist,.33),hand,at(5,0,0),at(8,0,-.68)],
               [5.84,8.1,10.6,9.2,5.66],warm,12,2,.84)
        for finger in range(4):
            thumb = finger==3
            # Three long rays and an opposed spur. Each has a swollen
            # knuckle, a separate dorsal ridge and a hooked horn tip.
            if thumb:
                start = at(-3,-5,-.4)
                ray = -.43*lead-.903*span
                scale = .87
            else:
                j = finger-1
                start = at(3,j*6.66,.6)
                ang = j*(.52+rank*.048)+rng.uniform(-.07,.07)
                if raised:
                    ang = (-.424,.412,1.92)[finger]
                ray = lead*cos(ang)+span*sin(ang)
                scale = (1.-abs(j)*.097)*rng.uniform(.95,1.09)
            opened = raised and finger<2
            if opened:
                scale *= 1.16
            if raised and not opened:
                scale *= .82
            roll = .21 if opened else (1.36 if thumb or raised else rng.uniform(.65,1.09))
            def digit(x,h):
                return start + ray*(x*scale) + out*h
            base = [start, digit(4,1.27),digit(9.6,3.7),digit(14.,3.37),
                    digit(18,2.-roll*3.),digit(21,1.-roll*6.),digit(22.,1.-roll*9.)]
            _sweep(g,base,[4.38,3.74,4.11,3.22,3.78,3.13,2.31],warm,8,2)
            _sweep(g,[hand.lerp(wrist,.42)+out*5,start+out*6.42,
                      base[1]+out*3.47,base[2]+out*3.4,base[3]+out*2.05],
                   [.38,1.77,1.52,1.93,.43],edge,6,2)
            # A shadowed socket with a short rim separates nail from pad.
            _sweep(g,[base[4].lerp(base[5],.5),base[5],base[6]],
                   [3.37,3.48,2.8],dark,8,1)
            hook = [base[5],base[6],digit(24.8,-2.-roll*10.),
                    digit(25.2,-5.-roll*10.6),digit(22.,-9.-roll*10.),
                    digit(19.,-10.-roll*10.)]
            if opened:
                tuck = span*(1 if finger==0 else -1)
                hook[2:] = [digit(26,-2.),digit(28.8,-3.)+tuck*.95,
                            digit(31.,-5.5)+tuck*2.83,digit(31.2,-8.)+tuck*6.]
            _sweep(g,hook,[2.48,3.11,2.58,1.77,1.03,.135],tip,7,2,.85)

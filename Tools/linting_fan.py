"""Bake a ginkgo shoot. RGBA stores wood, light, leaf relief and coverage.

Run with python3 Tools/linting_fan.py. Positions use pixel units, starting at
the centre of the bottom edge. The far end of the shoot points towards V=0.
"""
from math import atan2, ceil, cos, hypot, sin
from pathlib import Path
from random import Random
from struct import pack
from zlib import compress, crc32

N = 1024


def step(p, angle, length):
    return p[0]+sin(angle)*length, p[1]-cos(angle)*length


def bake(path):
    rng = Random(25214)
    pick = rng.uniform
    pixels = bytearray((0, 121, 115, 0))*(N*N)
    leaves = []

    def stalk(p, q, r, s):
        dx, dy = q[0]-p[0], q[1]-p[1]
        scale = 1./(dx*dx+dy*dy)
        pad = max(r,s)+1.
        for j in range(max(0,int(min(p[1],q[1])-pad)),min(N,ceil(max(p[1],q[1])+pad))):
            y = j+.5-p[1]
            for i in range(max(0,int(min(p[0],q[0])-pad)),min(N,ceil(max(p[0],q[0])+pad))):
                x = i+.5-p[0]
                t = min(1.,max(0.,(x*dx+y*dy)*scale))
                width = r+(s-r)*t
                d = hypot(x-dx*t,y-dy*t)
                if d >= width+.5:
                    continue
                k = 4*(j*N+i)
                cover = int(255*min(1.,width+.5-d))
                if cover >= pixels[k+3]:
                    pixels[k] = 246 if r>2. else 181
                    pixels[k+1] = int(154-55*d/width)
                    pixels[k+2] = int(225*max(0.,1.-d/width))
                    pixels[k+3] = cover

    def blade(p, a, radius):
        # Different left and right spans, a cleft, scalloped rim and forking
        # veins. Encode the fold and ageing in the leaf, not per-pixel noise.
        width = pick(.59,1.06)
        skew, split = pick(-.19,.19), pick(.055,.30)
        light, curl, hue = pick(.69,1.25), pick(-.20,.20), pick(-38.,43.)
        phase, forks = pick(0.,6.28), rng.randint(6,11)
        ax, ay = sin(a), -cos(a)
        pad = radius*1.13+1.
        for j in range(max(0,int(p[1]-pad)),min(N,ceil(p[1]+pad))):
            y = j+.5-p[1]
            for i in range(max(0,int(p[0]-pad)),min(N,ceil(p[0]+pad))):
                x = i+.5-p[0]
                t = hypot(x,y)/radius
                if t>1.13:
                    continue
                angle = atan2(y*ax-x*ay,x*ax+y*ay)-curl*t
                v = angle/(width+skew if angle>0 else width-skew)
                side = (1.-abs(v)-.27*(1.-t)**2)*radius*t*width
                if side<-.5:
                    continue
                rim = 1.+.032*cos(v*9.+phase)+.018*sin(v*19.-phase)+.015*cos(v*41.)
                rim -= split*max(0.,1.-abs(v)*8.)+.095*v*v
                d = min(side,(rim-t)*radius)
                if d<-.5:
                    continue
                k = 4*(j*N+i)
                cover = int(255*min(1.,.5+d))
                if cover < pixels[k+3]:
                    continue
                g = (v+.021*sin(4.*t+phase))*forks
                vein = max(0.,1.-abs(g-round(g))*9.*t)
                if t>.55:
                    vein = max(vein,.62*max(0.,1.-abs(g-round(g)-.47*(t-.55)/.45)*11.))
                fold = cos(8.*v+phase+.7*t)
                patina = sin(.16*x+phase)*cos(.13*y+.048*x)
                pixels[k] = 0
                pixels[k+1] = min(255,int(light*(84.+54.*t+9.*fold+22.*vein+7.*patina)))
                pixels[k+2] = int(111.+hue+17.*fold+40.*vein+15.*t-9.*patina)
                pixels[k+3] = cover

    def fan(p, a, size):
        q = step(p,a,pick(.21,.45)*size)
        stalk(p,q,1.76,1.2)
        leaves.append((q,a+pick(-.28,.28),size))

    # Long shoots bear alternate short spurs. Stagger their heights and
    # directions to leave large and small windows onto branches behind.
    origin = (512.,1024.)
    for i in range(12):
        top = step(origin,-.06+.19*sin(.83*i)+pick(-.095,.095),75.)
        stalk(origin,top,8.6-.56*i,8.04-.56*i)
        if 0<i<11:
            side = 1 if i%2 else -1
            angle = side*pick(.85,1.30)
            length = pick(272.,355.)*(1.-.45*(i/10.)**2)
            segments = 5 if i<7 else 4
            p = origin
            for n in range(segments):
                angle += pick(-.17,.17)-side*.045
                q = step(p,angle,length/segments)
                stalk(p,q,4.8-.66*n,4.14-.66*n)
                for sign in (-1,1):
                    if rng.random()<.09:
                        continue
                    t = pick(.24,.55) if sign<0 else pick(.69,.98)
                    site = (p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t)
                    fan(site,angle+sign*pick(.74,1.61),pick(52.,94.))
                p = q
            fan(p,angle,pick(64.,91.))
        origin = top
    for a in (-1.22,-.49,.17,.98):
        fan(origin,a,pick(57.,79.))
    rng.shuffle(leaves)
    for leaf in leaves:
        blade(*leaf)

    alpha = pixels[3::4]
    area = sum(alpha)/(255*N*N)
    print('JC_LINTING_FANS',len(leaves),'coverage',round(area,5))
    assert .21<area<.39
    assert alpha[-N//2]==255 and pixels[-2*N]>128
    assert not any(alpha[0::N]) and not any(alpha[N-1::N]) and not any(alpha[:N])

    def chunk(name, data):
        return pack('>I',len(data))+name+data+pack('>I',crc32(name+data))
    rows = b''.join(b'\0'+pixels[i:i+4*N] for i in range(0,len(pixels),4*N))
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',pack('>IIBBBBB',N,N,8,6,0,0,0))
                     +chunk(b'IDAT',compress(rows))+chunk(b'IEND',b''))


if __name__=='__main__':
    bake(Path(__file__).resolve().parents[1]/'Saved/Linting/T_LintingFans.png')

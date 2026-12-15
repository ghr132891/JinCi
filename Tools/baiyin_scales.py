"""Bake a curved cypress shoot in UV space. RGBA = wood, exposure, ridge, coverage.

The root at U=.5, V=1 is shared by the modeled shoots. Grow individual
scale-bearing fans along both sides with an uneven, partially open outline.
No input textures or third-party Python packages are required.
"""
from math import sin, cos, hypot, ceil
from pathlib import Path
from random import Random
from struct import pack
from zlib import crc32, compress

N = 1024


def bake(path):
    rng = Random(36502)
    pick = rng.uniform
    pixels = bytearray((0, 136, 128, 0)) * (N*N)
    bounds = [N, N, 0, 0]

    def twig(x, y, u, v, width, wood, light):
        # Tapered capsule. Subpixel coverage keeps the serrated rim at the
        # smallest tips, and the rounded cross section modulates scale colour.
        du, dv = u-x, v-y
        length2 = du*du+dv*dv
        pad = width + 1
        xmin, ymin = int(min(x,u)-pad), int(min(y,v)-pad)
        xmax, ymax = ceil(max(x,u)+pad), ceil(max(y,v)+pad)
        bounds[0] = min(bounds[0], xmin)
        bounds[1] = min(bounds[1], ymin)
        bounds[2] = max(bounds[2], xmax)
        bounds[3] = max(bounds[3], ymax)
        for j in range(max(0,ymin),min(ymax,N)):
            dy = j+.5-y
            for i in range(max(0,xmin),min(xmax,N)):
                dx = i+.5-x
                f = max(0., min(1., (dx*du+dy*dv)/length2))
                radius = width*(1.-.39*f)
                dist = hypot(dx-f*du,dy-f*dv)
                if dist >= radius+.5:
                    continue
                k = (j*N+i)*4
                w = int(255*min(1.,radius+.5-dist))
                if w < pixels[k+3]:
                    continue
                ridge = max(0.,1.-dist/radius)
                pixels[k] = wood
                pixels[k+1] = min(255,int(light*(.80+.37*ridge+.12*f)))
                pixels[k+2] = int(ridge*244)
                pixels[k+3] = w

    def shoot(x,y,a,length,order,light):
        n = (5,5,7,12)[order]
        bend = pick(-.37,.37)
        for k in range(n):
            f = k/n
            a += bend/n+pick(-.068,.068)
            dx,dy = length*sin(a)/n, -length*cos(a)/n
            w = (3.2,4.3,5.8,9.)[order]*(1.-.59*f)
            lum = light*(.76+.41*f)
            wood = (0,7,49,235)[order] if f < .74 else 0
            twig(x,y,x+dx,y+dy,w,wood,lum)
            for side in (-1,1):
                if (order==3 and k==0) or (order>0 and rng.random()<.086):
                    continue
                t = .96 if side>0 else .43
                u, v = x+t*dx, y+t*dy
                if order == 0:
                    h = a+side*pick(.4,.93)
                    r = pick(6.,12.)*(1.-.34*f)
                    twig(u,v,u+r*sin(h),v-r*cos(h),pick(1.9,3.5),0,lum*1.16)
                else:
                    gap = pick(.39,.75)*(1.-.24*f) if order < 3 else pick(.73,1.17)*(1.-.34*f)
                    b = a+side*gap
                    scale = (.0,.443,.31,.545)[order]
                    size = length*scale*pick(.83,1.13)*(1.-.83*f)
                    if size > 12.:
                        shoot(u,v,b,size,order-1,light*pick(.79,1.43))
            x,y = x+dx,y+dy

    shoot(512,1016,-.09,894,3,119.)
    coverage = sum(pixels[3::4])/(255*N*N)
    print('BAIYIN_SCALE',bounds,'coverage',round(coverage,5))
    assert min(bounds[:2])>0 and max(bounds[2:])<=N+4
    assert .16<coverage<.43
    def chunk(tag,body):
        return pack('>I',len(body))+tag+body+pack('>I',crc32(tag+body))
    stride = N*4
    data = b''.join(b'\0'+pixels[i:i+stride] for i in range(0,len(pixels),stride))
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',pack('>IIBBBBB',N,N,8,6,0,0,0))
                     +chunk(b'IDAT',compress(data))+chunk(b'IEND',b''))


if __name__=='__main__':
    bake(Path(__file__).resolve().parents[1]/'Saved/Baiyin/T_BaiyinScales.png')

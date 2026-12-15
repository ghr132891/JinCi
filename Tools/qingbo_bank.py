"""Project the modeled coping and marginal plants into a small reflection atlas.

The four strips have the local U and Z axes of tingying_shore._frame, in cm.
Only solid areas replace the more distant panorama. Standard library only,
so that UE's Python can rebuild these from geometry without Blender.
"""
from array import array
from math import ceil, floor
from struct import pack
from zlib import crc32, compress

import tingying_shore as shore

W, ROWS = 2048, 256
TOP, SPAN = 400., 1184.


class Bank:
    def __init__(self):
        self.depth = array('f', [-200.]) * (W*ROWS*4)
        self.rgb = bytearray(4*W*ROWS*4)

    def add(self, verts, faces, color, material):
        # Determine the bank by the centroid, so the corner of an ashlar
        # stays with its own side even where the two orthographic views meet.
        x = sum(p[0] for p in verts)
        y = sum(p[1] for p in verts)
        side = (0 if x>0 else 2) if abs(x)>abs(y) else (1 if y>0 else 3)
        a,b = ((1,0),(0,1),(-1,0),(0,-1))[side]
        pts = [((.5+(a*y-b*x)/6000.)*W-.5,(TOP-z)*ROWS/SPAN-.5,3000.-(a*x+b*y))
               for x,y,z in verts]
        for i,face in enumerate(faces):
            rgb = bytes.fromhex(color(i))+b'\xff'
            for j in range(2,len(face)):
                self.tri(side,pts[face[0]],pts[face[j-1]],pts[face[j]],rgb)

    def tri(self,side,p,q,r,rgb):
        x,y,d = p
        u,v,w = (e-f for e,f in zip(q,p))
        a,b,c = (e-f for e,f in zip(r,p))
        det = u*b-v*a
        if abs(det)<1e-7:
            return
        x0 = max(0,ceil(min(x,q[0],r[0])))
        x1 = min(W-1,floor(max(x,q[0],r[0])))
        y0 = max(0,ceil(min(y,q[1],r[1])))
        y1 = min(ROWS-1,floor(max(y,q[1],r[1])))
        for j in range(y0,y1+1):
            k = (j+ROWS*side)*W
            for i in range(x0,x1+1):
                l = ((i-x)*b-(j-y)*a)/det
                m = ((j-y)*u-(i-x)*v)/det
                if l>=0 and m>=0 and l+m<=1:
                    z = d+l*w+m*c
                    if z>self.depth[i+k]:
                        self.depth[i+k] = z
                        s = 4*(i+k)
                        self.rgb[s:s+4] = rgb

    # Thin stalks and small moss cushions lie below the sample spacing.
    def tube(self,*args,**kwargs):
        pass

    def ell(self,*args,**kwargs):
        pass


def bake(path):
    bank = Bank()
    shore.build(bank)
    write(bank,path)


def write(bank,path):
    def chunk(tag,data):
        return pack('>I',len(data))+tag+data+pack('>I',crc32(tag+data))
    rows = bytearray()
    for side in range(4):
        n = 4*side*W*ROWS
        alpha = bank.rgb[n+3:n+4*W*ROWS:4]
        assert .37 < alpha.count(255)/len(alpha) < .69
    for n in range(0,len(bank.rgb),4*W):
        rows.append(0)
        rows.extend(bank.rgb[n:n+4*W])
    path.write_bytes(bytes.fromhex('89504e470d0a1a0a')
                     +chunk(b'IHDR',pack('>IIBBBBB',W,4*ROWS,8,6,0,0,0))
                     +chunk(b'IDAT',compress(rows,9))+chunk(b'IEND',b''))

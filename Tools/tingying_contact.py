"""Procedural pad distance data. UE XY to water UV, in centimetres."""
from math import hypot
from struct import pack
from zlib import crc32, compress
from tingying_lilies import PADS, FLOWERS, BUDS


def bake(file):
    size=2048
    scale=size/6000.
    raw=bytearray(size*(1+3*size))
    for cluster in (PADS,FLOWERS,BUDS):
        for x,y,r in cluster:
            cx,cy=(x+3000)*scale-.5,(y+3000)*scale-.5
            spread=int((r+31)*scale+1)
            for j in range(int(cy)-spread,int(cy)+spread+1):
                for i in range(int(cx)-spread,int(cx)+spread+1):
                    dist=hypot(i-cx,j-cy)/scale
                    penumbra=max(0.,min(1.,(r*1.37+8.-dist)/(.81*r+9.)))
                    ring=max(0.,1.-abs(dist-r-1.)/5.)
                    corona=max(0.,min(1.,1.-abs(dist-r-11.)/18.))
                    k=j*(size*3+1)+1+i*3
                    for c,v in enumerate((penumbra,ring,corona)):
                        raw[k+c]=max(raw[k+c],round(v*255.))

    def chunk(tag,data):
        return pack('>I',len(data))+tag+data+pack('>I',crc32(tag+data))
    file.write_bytes(bytes.fromhex('89504e470d0a1a0a')
                     +chunk(b'IHDR',pack('>IIBBBBB',size,size,8,2,0,0,0))
                     +chunk(b'IDAT',compress(raw,9))+chunk(b'IEND',b''))

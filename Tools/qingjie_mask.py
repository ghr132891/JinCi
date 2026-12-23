"""Fixed footprints of the approach in UE cm. R contact, G moisture, B shelter.
Regenerate after moving a lamp, pier, pool or tree in TempleWalk / RiverNotes.
No image inputs or artist assets are overwritten.
"""
from math import floor, hypot, sin, tau
from pathlib import Path
from struct import pack
from zlib import compress, crc32

N = 2048
X0, Y0, W, H = -32100, -8800, 26400, 17600
OUT = Path(__file__).resolve().parents[1]/'Saved/Qingjie/T_QingjieGround.png'


def gate_mounds():
    """Mirror the first FRandomStream draw of each GateIslands bed in GardenLife.cpp."""
    for bank in (-1,1):
        for east in (0,1):
            seed=(41137 if bank>0 else 74099)+577*east
            phase=(((196314165*seed+907633515) & 0xffffffff)>>9)*(tau/8388608)
            span=(433 if bank>0 else 368) if east else (310 if bank>0 else 352)
            for j in range(5):
                u=j*.25
                x=-8610+span*u if east else -9890-span*u
                bend=(-128 if east else 89)*u+54*sin(phase+4.3*u)
                y=bank*((1720 if east else 1020)+bend)
                yield bank,east,j,x,y,1-.38*u*u


def generate(*,taigen=False,jieyin=False,dest=None):
    taigen=taigen or jieyin
    mask = bytearray(b'\0\0\0\xff') * (N*N)
    counts = {}

    def footprint(label, x, y, rx, ry, reach, channel=0, gain=1., circle=False):
        counts[label] = 1+counts.get(label, 0)
        a = max(0, floor((x-rx-reach-X0)*N/W))
        b = min(N, 1+floor((x+rx+reach-X0)*N/W))
        c = max(0, floor((y-ry-reach-Y0)*N/H))
        d = min(N, 1+floor((y+ry+reach-Y0)*N/H))
        assert a<b and c<d
        for j in range(c,d):
            dy = abs(Y0+(j+.5)*H/N-y)
            for i in range(a,b):
                dx = abs(X0+(i+.5)*W/N-x)
                distance = hypot(dx,dy)-rx if circle else hypot(max(0,dx-rx),max(0,dy-ry))
                t = 1.-max(0.,distance)/reach
                if t<=0:
                    continue
                k = (N*j+i)*4+channel
                mask[k] = max(mask[k], round(255*gain*t*t*(3.-2.*t)))

    def lamp(x,y,scale):
        footprint('lamp',x,y,23*scale,23*scale,44*scale,gain=.91)

    def pool(x,y,length,span):
        footprint('pool',x,y,length/2+21.5,span/2+21.5,121,1)
        footprint('kerb',x,y,length/2+21.5,span/2+21.5,36,gain=.56)

    for x in (-27900,-26400,-24900):
        footprint('channel',x,0,122,2530,132,1)
    lamp(-28100,-815,.74)
    footprint('gauge',-28077,-586,21,34,45)
    footprint('plinth',-16100,-5967,261,108.5,44)
    footprint('terrace',-12650,6830,1310,680,84)
    footprint('stele',-16104,6260,153,29,45)
    for x in (-14220,-12650,-11080):
        pool(x,-6940,1460,1840)
    pool(-12650,3970,3610,1570)
    pool(-12650,-4000,3810,1460)
    for s in (-1,1):
        pool(-22600,s*1020,2780,610)
        pool(-12650,s*1110,4410,845)
        lamp(-16100+s*350,-5998,.97)
        for x in (-30300,-27530,-25920,-24100,-21040,-17350,-15000,-12650,-10300,-7870):
            lamp(x,s*603,.92)
        for x,a,b,depth in ((-29300,482,1060,284),(-18800,695,1510,452),(-6530,482,1060,284)):
            for t in (-1,1):
                for y in (a,b):
                    r = .82*(97 if x==-18800 else 78)
                    footprint('pier',x+depth*t,s*y,r,r,68,circle=True)
                if x==-18800:
                    footprint('pier',x+depth*t,s*(a+b)/2,66,66,68,circle=True)
            if x!=-6530:
                lamp(x-depth-245,s*(a+213),1.08)
            footprint('screen',x,s*(a+b)/2,62,(b-a)/2,90)
            footprint('roof',x,s*b/2,depth,b/2,340,2,.85)
        for x in (-16100,-9200):
            footprint('roof',x,2500*s,700,254,208,2,.78)
            for k in (-1,1):
                for sign in (-1,1):
                    footprint('pier',x+k*595,2500*s+sign*162,53,53,66,circle=True)
                for y in (3460,4670,6230):
                    lamp(x+k*446,y*s,.83)
        for x,y in ((-28730,1710),(-26124,1855),(-23530,1587),(-21495,1792),
                    (-14660,1920),(-11030,1835),(-15160,3700),(-10210,3700),
                    (-15100,6865),(-10200,6832)):
            cx=x+s*91
            if taigen and s<0:
                cx={-26124:-26027,-10200:-10080}.get(x,cx)
            footprint('root',cx,y*s,57,57,151,gain=.87,circle=True)
            footprint('crown',cx,y*s,98,98,405,2,.72,True)
        for left,right in ((-31600,-16800),(-15400,-9900),(-8500,-6310)):
            footprint('wall',(left+right)*.5,s*2500,(right-left)*.5,44,86,gain=.73)
        footprint('wall',-12650,8450*s,5000,44,117,gain=.77)
        for x in (-17650,-7650):
            footprint('wall',x,5475*s,44,2975,117,gain=.77)

    if jieyin:
        # R shades the buried edges, G spreads water over neighbouring joints.
        # Keep the B channel for existing tree and roof shelter.
        for bank,east,j,x,y,size in gate_mounds():
            footprint('bed',x,y,82*size,82*size,56*size,0,.88,True)
            footprint('runoff',x,y,87*size,87*size,112*size,1,.72,True)

    def at(x,y,c):
        return mask[4*(int((y-Y0)*N/H)*N+int((x-X0)*N/W))+c]
    assert counts['lamp']==51 and counts['pool']==9 and counts['root']==20 and counts['pier']==44, counts
    assert at(-30300,603,0)>210 and at(-30300,443,0)==0
    assert at(-27900,0,1)==255 and at(-27800,0,1)>at(-27700,0,1)>0
    assert at(-29300,0,2)>180 and at(-29300,0,0)==0
    assert at(-16100,2500,0)==0 and at(-16100,2500,2)>174
    def block(name, data):
        return pack('>I',len(data))+name+data+pack('>I',crc32(name+data))
    rows = b''.join(b'\0'+mask[j:j+4*N] for j in range(0,len(mask),4*N))
    out = (bytes.fromhex('89504e470d0a1a0a')+block(b'IHDR',pack('>IIBBBBB',N,N,8,6,0,0,0))+
           block(b'IDAT',compress(rows,8))+block(b'IEND',b''))
    if dest is None:
        if jieyin:
            dest=OUT.parents[1]/'Jieyin/Source/T_JieyinGround.png'
        else:
            dest=OUT.parents[1]/'Taigen/T_TaigenGround.png' if taigen else OUT
    if jieyin:
        assert counts['bed']==counts['runoff']==20
        for _,_,_,x,y,_ in gate_mounds():
            assert at(x,y,0)>=220 and at(x,y,1)>=180
        for y in (-1640,-1080,0,1080,1640):
            assert at(-9167,y,0)==at(-9167,y,1)==0
    if taigen:
        for old,new,y in [(-26215,-26027,-1855),(-10291,-10080,-6832)]:
            assert at(new,y,0)>210 and at(old,y,0)<180
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes(out)
    print('QINGJIE_MASK', counts, len(out))


if __name__=='__main__':
    import sys
    generate(taigen='--taigen' in sys.argv,jieyin='--jieyin' in sys.argv)

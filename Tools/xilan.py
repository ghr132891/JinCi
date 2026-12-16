"""Bank profiles sampled from the original Tingying courses, in court cm."""
from copy import copy
from math import ceil, floor
from struct import pack
from zlib import compress,crc32

import tingying_shore as masonry

WIDTH=4096
HEIGHT=64
LEVELS=(151.,96.,27.,-56.,-142.,-248.,-358.,-466.,-579.,-708.)


def profile():
    # 16 rows per wall. Rows 0..8 correspond to actual masonry courses.
    # R = projection into the water, G = proximity to mortar, B = block phase.
    rows=[bytearray(WIDTH*3) for _ in range(HEIGHT)]
    counts=[0]*9
    class Capture:
        def add(self,verts,faces,colours,slot):
            assert slot=='Stone'
            course=LEVELS.index(round(verts[0][2]-.75))-1
            assert 0<=course<9
            counts[course]+=1
            row=rows[side*16+course]
            face=verts[16:21] if not course else verts[6:8]
            def local(v):
                x,y,_=v
                station=(y,-x,-y,x)[side]
                return station,3000.-max(abs(x),abs(y))
            front=sorted(map(local,face))
            start,stop=front[0][0],front[-1][0]
            phase=(start*0.0673+stop*.0231)%1.
            for i in range(ceil((start/6000+.5)*WIDTH-.5),floor((stop/6000+.5)*WIDTH-.5)+1):
                x=((i+.5)/WIDTH-.5)*6000.
                for (u,d),(v,e) in zip(front,front[1:]):
                    if u<=x<=v:
                        width=d+(e-d)*(x-u)/(v-u)
                        break
                else: raise ValueError(x)
                assert 29<width<49
                joint=max(0.,1.-min(x-start,stop-x)/15.)
                row[i*3:i*3+3]=bytes((round((width-28)*10),round(joint*255),round(phase*255)))
    for side in range(4):
        for sign in (-1,1):
            masonry._wall(Capture(),side,sign)
    assert counts[0]==91 and min(counts)>55,counts
    # Close sub-texel gaps between adjacent blocks, never the stair openings.
    for row in rows:
        for i in range(6,len(row)-6,3):
            if not row[i] and row[i-3] and (row[i+3] or row[i+6]):
                row[i:i+3]=bytes((row[i-3],255,row[i-1]))
    return rows,counts


def texture_bytes():
    rows,_=profile()
    def chunk(tag,data):
        return pack('>I',len(data))+tag+data+pack('>I',crc32(tag+data))
    return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',pack('>IIBBBBB',WIDTH,HEIGHT,8,2,0,0,0))+
            chunk(b'IDAT',compress(b''.join(b'\0'+r for r in rows),9))+chunk(b'IEND',b''))


# Reuse the Huitan pool's 4-wall orientation. Fade to the existing model at
# the stairs, the corners and the exposed toe. Derivatives precede the branch.
wash="""
float edgeFoot=max(length(ddx(P.xy)),length(ddy(P.xy)));
float wallY=step(gap.y,gap.x);
float2 wallNormal=lerp(float2(sign(P.x),0.),float2(0.,sign(P.y)),wallY);
float2 tangentWall=float2(-wallNormal.y,wallNormal.x);
float stationCm=dot(P.xy,tangentWall);
float zone=smoothstep(850.,905.,abs(stationCm))*(1.-smoothstep(2830.,2940.,abs(stationCm)));
zone*=smoothstep(-700.,-673.,P.z)*(1.-smoothstep(10.,35.,edgeFoot));
[branch] if(zone>0. && bank<276.)
{
    float panel=wallY+2.*step(wallNormal.x+wallNormal.y,0.);
    float row=COURSES;
    float2 lookup=float2(.5+stationCm/6000.,(panel*16.+row+.5)/64.);
    float3 jointInfo=Texture2DSampleLevel(Ashlar,AshlarSampler,lookup,0.).rgb;
    float inset=clamp(28.+25.5*jointInfo.r,30.,49.);
    float gapCm=max(0.,bank-inset);
    float reach=zone*(1.-smoothstep(12.,218.,gapCm));
    float detail=1.-smoothstep(1.4,8.,edgeFoot);
    float crack=jointInfo.g*jointInfo.g;
    float beat=.033*stationCm+Sec*.73;
    float advance=.164*gapCm+Sec*2.54+.96*sin(beat)+.72*jointInfo.b;
    float returned=.235*gapCm-Sec*2.98+.77*cos(.83*beat)+.85*jointInfo.b;
    float swell=.019*sin(advance)+.014*cos(returned);
    float eddy=sin(.39*gapCm-3.45*Sec+.092*stationCm+sin(beat));
    float along=.013*sin(beat+.093*gapCm-Sec*1.65)+.027*crack*eddy;
    float lip=(1.-smoothstep(0.,4.8,gapCm))*(.018+.013*sin(advance));
    float secondary=sin(.163*stationCm-.309*gapCm+Sec*2.61+.63*eddy);
    slope+=reach*(tangentWall*(along+.010*secondary*detail)-wallNormal*(swell+lip+.013*eddy*detail));
    bank+=reach*(toe-inset+.92*sin(advance)+.63*eddy*detail+1.65*crack);
}
""".replace('COURSES','+'.join(f'(1.-smoothstep({int(h)-4}.,{int(h)+4}.,P.z))' for h in LEVELS[1:-1]))


def finish(original):
    tide=copy(original)
    tide.backwash+=wash
    tide.rim+="""
float edgeGain=1.-smoothstep(.9,5.5,Wave.w);
float broken=smoothstep(.012,.046,abs(Wash.x)+abs(Wash.y));
float abscissa=min(abs(P.x),abs(P.y));
float endFade=smoothstep(850.,905.,abscissa)*(1.-smoothstep(2830.,2940.,abscissa));
float openWater=endFade*edgeGain*(1.-Leaf.r)*smoothstep(-700.,-673.,P.z);
[branch] if(openWater>0. && Wash.w<196.)
{
    float spanCm=Wash.w-toe;
    float bend=Wave.x+Wave.y;
    float phase=.103*abscissa+.18*spanCm+29.*bend;
    float variable=sin(phase)+.61*sin(.37*phase-.21*spanCm+37.*Wash.y);
    float lipWidth=abs(spanCm-3.4-27.*bend-1.26*variable);
    float capillary=1.-smoothstep(.27,2.65+Wave.w*.37,lipWidth);
    float brokenEdge=smoothstep(-.46,1.24,variable+.36*broken);
    float runout=1.-smoothstep(1.,37.,abs(spanCm));
    float ray1=sin(phase+.57*variable);
    float ray2=sin(.163*abscissa-.217*spanCm+42.*Wave.y);
    float beam=1.-smoothstep(.021,.36+.09*Wave.w,abs(ray1+.72*ray2));
    float rays=beam*beam*runout*(.28+.72*bright);
    rim+=openWater*(capillary*(.003+.093*brokenEdge)*(.38+.62*broken)+.035*rays);
    image*=1.+openWater*runout*(.17*variable+.24*beam);
}
"""
    return tide

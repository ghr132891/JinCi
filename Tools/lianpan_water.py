"""Waterline of the two groups of unflowered pads in each gauge pool."""
import math
import re

ORIGINAL="""    float r=min(length(float2(x-347.,P.y+6280.)),length(float2(x-114.,P.y+6368.)));
    pad=max(pad,1.-smoothstep(23.,75.,r));"""


def layout(header):
    pads=[tuple(map(int,row)) for row in re.findall(
        r'{(-?\d+), (-?\d+), (\d+), (\d+), (-?\d+)}',header)]
    rafts=[tuple(map(int,row)) for row in re.findall(r'{(\d+), (-\d+), (\d+)}',header)]
    turn=int(re.search(r'SouthPoolTurn=(\d+);',header)[1])
    assert len(pads)==7 and len(rafts)==2
    for i,(x,y,r,_,_) in enumerate(pads):
        # Bound the longest possible lobes, including the .054 radial variation.
        assert math.hypot(x,y)+1.054*r+6<77
        for xx,yy,rr,_,_ in pads[:i]:
            assert math.hypot(xx-x,yy-y)>1.054*(rr+r)+1
    assert math.dist(rafts[0][:2],rafts[1][:2])>154
    return pads,rafts,turn


def contact(header):
    pads,rafts,turn=layout(header)
    a,b=rafts
    # The groups are disjoint. Transform once, then solve the slit and edge
    # only for the nearest disc. The contact fades before the bounds of either group.
    code=f"""    float2 nearA=float2(q.x-hand*{a[0]}.,P.y-({a[1]}.));
    float2 nearB=float2(q.x-hand*{b[0]}.,P.y-({b[1]}.));
    bool useA=dot(nearA,nearA)<dot(nearB,nearB);
    float2 raft=useA?nearA:nearB;
    [branch] if(dot(raft,raft)<5929.)
    {{
        float poolId=round((Box.x+14220.)/1570.);
        float theta=(poolId*{turn}.+(useA?{a[2]}.:{b[2]}.))*.01745329252;
        float sn,cs;
        sincos(theta,sn,cs);
        float2 local=float2(dot(raft,float2(cs,sn)),dot(raft,float2(-sn,cs)));
        float best=100.;
        float2 offsetToHub=0.;
        float padRadius=1.;
        float angle=0.;
"""
    for x,y,r,spin,_ in pads:
        code+=f"""        {{
            float2 dv=local-float2({x}.,{y}.);
            float gapToDisc=length(dv)-{r}.;
            if(gapToDisc<best)
            {{
                best=gapToDisc;
                offsetToHub=dv;
                padRadius={r}.;
                angle=theta+{spin}.*.01745329252;
            }}
        }}
"""
    return code+"""        float dist=length(offsetToHub);
        float rel=angle-theta;
        float2 slit=float2(cos(rel),sin(rel));
        float along=dot(offsetToHub,slit);
        float lateral=dot(offsetToHub,float2(-slit.y,slit.x));
        float width=.12+.055*sin(angle);
        float lobe=sqrt(saturate(.5-.5*along/max(.01,dist)));
        float radius=padRadius*(.82+.18*lobe);
        float edge=max(dist-radius,along*width-abs(lateral));
        float seal=1.-smoothstep(-.75,1.5,edge);
        float soft=1.-smoothstep(-.45,5.8,dist-radius);
        pad=max(pad,.53*seal+.21*soft);
    }"""


def revise(codes,header):
    assert sum(s.count(ORIGINAL) for s in codes)==1
    body=contact(header)
    return [s.replace(ORIGINAL,body) for s in codes]

"""Waterline for the Quanting lily mesh. Lengths in local centimetres."""
from math import cos, sin, tan
from hanfang_water import _CONTACT

# Centre, radius, turn and half angle of the cleft in quanting_lily.pad.
PADS = ((-25,-17,13,.73,.108), (14,-29,16,-.63,.159),
        (37,10,18,2.91,.094), (-18,28,15,-.92,.133))


def vector(fn):
    return 'float4('+','.join(f'{fn(*pad):.8f}' for pad in PADS)+')'


# Four independent, rolled ellipses. The waterline cut follows both lips
# of the leaf rather than a disc. All derivatives are taken downstream,
# outside the branch. Beyond 90 cm the distance-dependent terms are zero.
outline = f"""
float lily=30.;
[branch] if(dot(plant,plant)<8100.)
{{
    float4 lx=plant.x-{vector(lambda x,y,r,a,g:x)};
    float4 ly=plant.y-{vector(lambda x,y,r,a,g:y)};
    float4 ca={vector(lambda x,y,r,a,g:cos(a))};
    float4 sa={vector(lambda x,y,r,a,g:sin(a))};
    float4 sizePad={vector(lambda x,y,r,a,g:r)};
    float4 uPad=lx*ca+ly*sa;
    float4 vPad=(ly*ca-lx*sa)*{vector(lambda x,y,r,a,g:1/(.89+.09*sin(a)))};
    float4 roll=uPad+.046*sizePad;
    float4 cleft=uPad*{vector(lambda x,y,r,a,g:tan(g))}-abs(vPad);
    float4 fold=saturate(1.+(cleft-.07*sizePad)/(.46*sizePad));
    float4 edge=sqrt(roll*roll+vPad*vPad)-sizePad*(1.-.34*fold*fold);
    float4 distPad=max(edge,cleft);
    float beside=min(min(distPad.x,distPad.y),min(distPad.z,distPad.w));
    // Both flower stalks pass through the surface slightly off axis.
    float2 stalk=plant-float2(-.35,.23);
    float stem=min(length(stalk),length(stalk-float2(5.,20.)))-.72;
    lily=min(30.,min(stem,beside)*zoom);
}}
"""

contact = '(.42*(1.-smoothstep(-.65,1.55,D.y))+.135*(1.-smoothstep(-.9,5.4,D.y)))'
meniscus = """
float meniscus=.052*(1.-smoothstep(.12,1.46,gap));
float lilyShelter=1.-smoothstep(0.,8.,gap);
normalSlope*=1.-.38*lilyShelter*margin;
"""
rim = """
float lipAA=min(2.5,Wave.w*.36);
float rim=(1.-smoothstep(.10,.94+lipAA,abs(D.y-.44-5.4*Wave.y)))*
    (1.-smoothstep(.92,4.2,Wave.w));
"""
# Intersect the reflected ray with the bud's stalk between the surface and
# the green sepals. The old image contained a detached dark oval instead.
stalk = """
    float2 shaft=bud-LilyFrame.xy-.35*LilyFrame.zw+.23*float2(-LilyFrame.w,LilyFrame.z);
    float plane=max(.001,dot(R.xy,R.xy));
    float reach=clamp(dot(shaft,R.xy)/plane,0.,6.05*zoom/max(.001,R.z));
    float gapStem=length(shaft-reach*R.xy);
    float reflectedStem=(1.-smoothstep(.33*zoom,1.06*zoom+.37*Wave.w,gapStem))*visibility;
    reflected=lerp(reflected,float3(.144,.192,.046),.91*reflectedStem);
    up=float3(R.xy/3.7,R.z/5.3);
"""


def revise(original):
    """Change only existing Custom nodes. Fail if the source graph drifts."""
    result=list(original)
    start='float lily=min(length(plant)-9.'
    end='lily*=zoom;'
    source,=[s for s in result if start in s]
    block=source[source.index(start):source.index(end)+len(end)]
    for old,new,count in (
        (block,outline,1),
        (_CONTACT,contact,2),
        ('float meniscus=.074*(1.-smoothstep(.24,2.14,gap));',meniscus,1),
        ('float rim=(1.-smoothstep(.2,2.8,abs(D.y-1.-18.*Wave.y)));',rim,1),
        ('up=float3(R.xy/3.7,R.z/5.3);',stalk,1),
        ('return .013+.061*smoothstep(-1.,13.,D.y);',
         'return .027+.047*smoothstep(-.6,4.5,D.y);',1)):
        if sum(s.count(old) for s in result)!=count:
            raise ValueError('unexpected lily source '+old)
        result=[s.replace(old,new) for s in result]
    return result

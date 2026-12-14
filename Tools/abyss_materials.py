"""Local B3 surfaces. Shared bind-space detail and animated normal inputs live in mire_import."""
from surface_materials import node, code, sample, scalar, output


def enamel(dye,grain,n,eye,bronze):
    if bronze:
        body="""
float crust=smoothstep(.26,.88,M.x+.54*M.z);
float wear=smoothstep(.32,.9,-M.x+.42*M.y-.4*M.z);
float3 tint=Dye.rgb*(1.04+.45*M.x+.39*M.z-.43*M.y);
tint=lerp(tint,float3(.094,.207,.145),.42*crust);
return lerp(tint,float3(.294,.148,.057),.46*wear);
"""
        rough='return clamp(.388+.19*M.x-.13*M.z+.21*M.y,.216,.654);'
    else:
        # Taper the warm stain out at the black sockets and the light enamel.
        body="""
float mask=smoothstep(.012,.054,Dye.g)*(1.-smoothstep(.23,.38,Dye.r));
float3 tint=Dye.rgb*float3(.96,.963,.971)*(1.02+.32*M.x-.34*M.y+.28*M.z);
float spot=smoothstep(.36,.79,M.x+.27*M.z);
return lerp(tint,float3(.104,.055,.028),.32*mask*spot);
"""
        rough='return clamp(.237+.078*M.x+.13*M.y+.048*M.z,.147,.418);'
    rgb=code('Salt and broken casting' if bronze else 'Umber dapples',body,-719,-376,Dye=dye,M=grain)
    output(rgb,'BASE_COLOR')
    output(code('Broken sheen',rough,-454,-52,1,M=grain),'ROUGHNESS')
    scalar(.63 if bronze else .018,'METALLIC',167)
    scalar(.46 if bronze else .56,'SPECULAR',310)
    # Two broken strips of reflected light stand in for the high slit in
    # the roof and its return from the pool. No runtime reflection capture.
    light=code('Roof and pool',"""
float rim=pow(1.-saturate(dot(N,Eye)),3.7);
float3 ray=reflect(-Eye,N);
float vault=pow(saturate(dot(ray,normalize(float3(-.38,.42,.95)))),31.);
float strip=pow(saturate(dot(ray,normalize(float3(.24,-.62,.79)))),83.);
float fleck=max(.016,.74+.47*M.x-.67*M.y+.76*M.z);
float keyLight=saturate(dot(N,normalize(float3(.77,.28,.68))));
float cool=saturate(dot(N,normalize(float3(.019,-.69,.56))));
float wrap=saturate(.59+.41*N.z);
float3 fill=float3(1.,.909,.81)*keyLight+float3(.45,.67,.86)*cool;
float3 wet=float3(.018,.027,.036)*pow(wrap,3.)*smoothstep(.003,.036,C.g);
return C*(AMBIENT+fill*FILL)+wet*fleck+float3(.062,.093,.109)*rim*fleck+
       (float3(.168,.19,.22)*vault+float3(.24,.194,.151)*strip)*fleck;
""".replace('AMBIENT','.315' if bronze else '.399').replace('FILL','.24' if bronze else '.586'),-560,635,M=grain,N=n,Eye=eye,C=rgb)
    output(light,'EMISSIVE_COLOR')


def current(wave,depth,eye):
    glow=code('Cistern currents',"""
float3 R=reflect(-Eye,W);
float rim=pow(1.-saturate(dot(Eye,W)),3.);
float light=pow(saturate(dot(R,normalize(float3(-.3,-.51,.84)))),31.);
float glint=smoothstep(.043,.125,abs(W.y+.51*W.x));
float foam=(1.-smoothstep(.0,.067,D))*(.22+.58*glint);
return float3(.007,.034,.049)*(.64+2.15*W.x+.58*(1.-D))
      +float3(.176,.327,.395)*(rim*.45+glint*.21+foam+light*(.13+1.21*glint));
""",-534,-360,D=depth,W=wave,Eye=eye)
    output(glow,'EMISSIVE_COLOR')
    output(code('Submerged hands',"""
float crest=smoothstep(.052,.147,abs(W.x-W.y));
return saturate(.088+.892*smoothstep(.18,.929,D)+.26*crest+.39*(1.-smoothstep(0.,.071,D)));
""",-385,117,1,W=wave,D=depth),'OPACITY')


def bed():
    p=node('WorldPosition',-2030,-80)
    uv=code('Limestone','return (P.xy+float2(0,5030))/217.;',-1770,-240,2,P=p)
    color=sample('Limestone_C',-1470,-250,uv)
    normal=sample('Limestone_N',-1470,249,uv)
    seams=code('Staggered dressed courses',"""
float2 q=(P.xy+float2(0,5030)+1.7*B.xy+.57*sin(P.yx*.38))/float2(107.,54.)+.5;
q.x+=.5*floor(q.y);
float2 d=(.5-abs(frac(q)-.5))*float2(107.,54.);
float k=min(d.x,d.y);
float salt=frac(sin(dot(floor(q),float2(79.31,42.13)))*234.91);
return float3(smoothstep(.32,1.47,k),smoothstep(1.13,2.55,k),salt);
""",-1030,140,P=p,B=normal)
    floor=code('Waterline and slate',"""
float stain=.5+.25*sin(.031*P.y+.016*P.x+.43*sin(P.x*.117))+.25*cos(P.y*.069-P.x*.034);
float3 tint=lerp(float3(.19,.223,.235),float3(.303,.314,.278),S.z);
float edge=.24+.76*S.x+.23*(S.x-S.y);
return tint*edge*C.rgb*(.65+.62*stain);
""",-512,-277,P=p,C=color,S=seams)
    output(floor,'BASE_COLOR')
    output(normal,'NORMAL')
    output(code('Patches of damp','return clamp(.19+.128*S.z+.19*C.r+.29*(1.-S.y),.22,.67);',
                -481,102,1,S=seams,C=color),'ROUGHNESS')
    scalar(.46,'SPECULAR',340)

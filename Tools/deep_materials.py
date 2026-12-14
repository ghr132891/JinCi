"""Wet hide and mineral accretion on the submerged offering.

Use pre-skin geometry for the grain and the displaced pixel position only
for the orientation of the reflected bands. Reuse the B3 pool and floor.
"""
from surface_materials import node, code, scalar, output


def enamel(dye,grain,n,eye,bronze,position,*,chenyuan=False):
    # Fracture the smooth highlight at two scales. The anisotropy follows
    # the animal's spine. Blend out the finest marks at play distance.
    film=code('Eroded mineral edge' if bronze else 'Mucous channels',"""
float3 p=P.xyz;
float aa=1.-smoothstep(.24,1.88,length(fwidth(p)));
float3 q=p*float3(.36,.61,.78)+.56*sin(.29*p.zxy+M.x);
float cells=.3333*dot(cos(q+q.zxy),sin(q.yzx*1.52+q));
float capillary=1.-smoothstep(.018,.152,abs(cells+.18*M.z));
float spots=smoothstep(.23,.582,cells+.23*M.z-.11*M.x);
float pits=saturate(.71*M.y+.57*spots+.29*capillary)*aa;
float relief=.116*M.x+.077*M.z+.091*cells*aa-.135*pits-.039*capillary*aa;
return float3(relief,pits,capillary*aa);
""",-925,370,P=position,M=grain)
    if chenyuan and bronze:
        # Thin warm metal on clean relief. Blue-green salt is concentrated
        # inside chipped scrolls rather than uniformly tinting the casting.
        body="""
float wear=smoothstep(.055,.72,-M.x+.35*M.z-.42*F.y);
float oxide=smoothstep(.13,.76,.72*M.x+.43*F.z+.63*F.y);
float3 c=Dye.rgb*(1.04+.26*M.x-.63*F.y+.28*M.z);
float rim=smoothstep(.014,.115,Dye.r+.3*Dye.g);
c=lerp(c,float3(.027,.117,.097),.58*oxide);
return lerp(c,float3(.34,.157,.063),.63*wear*rim);
"""
        rough='return clamp(.39+.19*M.x-.12*M.z+.24*F.y+.08*F.z,.24,.79);'
    elif chenyuan:
        # Irregular ochre tide marks fade into graphite on the flanks.
        # Drive the colour and gloss from the same pre-skinning field.
        body="""
float mask=smoothstep(.003,.022,Dye.g)*(1.-smoothstep(.14,.38,Dye.r));
float stain=smoothstep(.21,.86,M.x+.39*M.z+.29*F.z);
float3 c=Dye.rgb*float3(1.04,.956,.913)*(.92+.263*M.x-.51*F.y+.29*M.z);
c=lerp(c,float3(.093,.046,.027),.46*mask*stain);
return c*(1.+.15*F.z-.18*F.y);
"""
        rough='return clamp(.196+.075*M.x+.21*F.y+.041*M.z-.043*F.z,.118,.432);'
    elif bronze:
        body="""
float salt=smoothstep(.16,.74,M.x-.44*M.z+.34*F.z);
float polish=smoothstep(.49,.94,-M.x+.39*M.z-.52*F.y);
float3 base=Dye.rgb*(.92+.33*M.x-.51*F.y+.22*M.z);
base=lerp(base,float3(.044,.131,.103),.48*salt);
return lerp(base,float3(.218,.124,.054),.43*polish);
"""
        rough='return clamp(.44+.22*M.x-.09*M.z+.23*F.y+.053*F.z,.23,.73);'
    else:
        body="""
float dyeLevel=smoothstep(.004,.035,Dye.g)*(1.-smoothstep(.21,.41,Dye.r));
float cloud=smoothstep(.21,.91,M.x+.37*M.z);
float3 base=Dye.rgb*float3(.99,.966,.942)*(.98+.298*M.x-.39*F.y+.205*M.z);
base=lerp(base,float3(.054,.034,.026),.28*dyeLevel*cloud);
return base*(1.+.18*F.z-.14*F.y);
"""
        rough='return clamp(.208+.062*M.x+.187*F.y+.052*M.z-.033*F.z,.124,.423);'
    rgb=code('Buried bronze' if bronze else 'Peat mottling',body,-492,-422,Dye=dye,M=grain,F=film)
    output(rgb,'BASE_COLOR')
    output(code('Broken sheen',rough,-430,-118,1,M=grain,F=film),'ROUGHNESS')
    scalar(.58 if bronze else .013,'METALLIC',167)
    scalar(.42 if bronze else .55,'SPECULAR',310)
    # Screen derivatives recover a tangent gradient without needing a
    # continuous UV seam. Only the simulated aperture reflection uses this
    # perturbed normal. UE still lights the actual deformed geometry.
    world=node('WorldPosition',-1220,1130)
    fill=('.39' if bronze else '.78') if chenyuan else ('.24' if bronze else '.54')
    sheen=('.57' if bronze else '1.03') if chenyuan else ('.48' if bronze else '1.12')
    light=code('Cistern skylight and return from the wet floor',"""
float3 dx=ddx(W.xyz), dy=ddy(W.xyz);
float3 tx=cross(dy,N), ty=cross(N,dx);
float det=dot(dx,tx);
float3 grad=(tx*ddx(F.x)+ty*ddy(F.x))*sign(det)/max(abs(det),.00001);
float3 normal=normalize(N-grad*1.23);
float3 ray=reflect(-Eye,normal);
float edge=pow(1.-saturate(dot(normal,Eye)),3.65);
float vault=pow(saturate(dot(ray,normalize(float3(-.39,.46,.88)))),39.);
float bar=pow(saturate(dot(ray,normalize(float3(.24,-.57,.79)))),112.);
float spark=pow(saturate(dot(ray,normalize(float3(.31,-.41,.65)))),237.);
float flicker=max(.025,.64+.47*M.x-.71*F.y+.9*M.z+.63*F.z);
float key=saturate(dot(N,normalize(float3(.74,.28,.68))));
float sky=saturate(dot(N,normalize(float3(.06,-.7,.65))));
float3 fill=float3(1.,.916,.79)*key+float3(.56,.71,.88)*sky;
float wrap=pow(saturate(.52+.48*N.z),3.)*smoothstep(.003,.038,C.g);
float3 shine=float3(.22,.274,.326)*vault+float3(.32,.294,.237)*bar+
             float3(.45,.46,.427)*spark+float3(.053,.076,.093)*edge;
return C*(AMBIENT+fill*FILL)+flicker*(shine*SHEEN+float3(.012,.018,.025)*wrap);
""".replace('AMBIENT','.275' if bronze else '.383').replace('FILL',fill)
        .replace('SHEEN',sheen),
        -400,765,M=grain,N=n,Eye=eye,C=rgb,F=film,W=world)
    output(light,'EMISSIVE_COLOR')

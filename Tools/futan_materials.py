"""Water film on slate skin and worn bronze. Bound coordinates are cm.

The copper lip and spread hands should stay legible against a dark shoulder
even after the water has drained. Only the reflection follows the camera.
"""
from surface_materials import node, code, scalar, output


def enamel(dye,grain,n,eye,bronze,position):
    film=code('Casting pits' if bronze else 'Mucus and gland pores',"""
float3 p=P.xyz;
float nearDetail=1.-smoothstep(.19,1.64,length(fwidth(p)));
float3 b=p*float3(.36,.62,.78)+.41*sin(p.zxy*.286+.72*M.x);
float m=.33333*dot(cos(b+b.zxy),sin(b.yzx*1.52+b));
float pore=smoothstep(.292,.608,m+.179*M.z-.085*M.x);
float runnel=1.-smoothstep(.022,.177,abs(m+.164*M.z));
float micro=saturate(.514*M.y+.691*pore+.21*runnel)*nearDetail;
float h=.075*M.x+.041*M.z+.065*m*nearDetail-.112*micro-.021*runnel*nearDetail;
return float3(h,micro,runnel*nearDetail);
""",-933,410,P=position,M=grain)

    if bronze:
        body="""
float top=smoothstep(151.,167.,P.z);
float exposed=smoothstep(.052,.324,Dye.r+.18*Dye.g);
float abrasion=smoothstep(-.24,.71,-M.x+.43*M.z-.39*F.y);
float salt=smoothstep(.063,.71,.69*M.x+.41*F.z+.75*F.y);
float3 metal=Dye.rgb*(.99+.24*M.x-.51*F.y+.17*M.z);
metal=lerp(metal,float3(.036,.105,.078),.56*salt);
float3 worn=lerp(float3(.237,.109,.042),float3(.438,.293,.124),top);
return lerp(metal,worn,.63*abrasion*exposed);
"""
        rough='return clamp(.393+.137*M.x-.136*M.z+.223*F.y+.037*F.z,.222,.746);'
    else:
        # Shift only the hide. Spare the mouth, teeth and cloudy eye film.
        # Flatten the previous coarse high-contrast ochre islands.
        body="""
float skin=smoothstep(.002,.013,Dye.g)*(1.-smoothstep(.091,.26,Dye.r));
float hue=smoothstep(.06,.81,M.x+.31*M.z+.22*F.z);
float flank=smoothstep(8.,49.,abs(P.y));
float wrist=smoothstep(70.,106.,abs(P.y));
float brow=smoothstep(111.,176.,P.x)*smoothstep(31.,55.,P.z);
float3 base=Dye.rgb*float3(.952,.992,1.038);
float3 graphite=lerp(float3(.017,.019,.024),float3(.043,.034,.025),hue);
graphite+=float3(.009,.008,.005)*flank+float3(.011,.012,.009)*wrist;
// Irregular rows of pale pinpoints follow the cheek and fingers.
// Sample in bind space and fade the detail before a spot is subpixel.
float3 p=P.xyz;
float3 q=p*float3(1.13,1.46,1.73)+1.31*sin(p.yzx*.172+1.4*M.x);
float mote=.33333*dot(cos(q+q.zxy),sin(q.yzx*1.52+q));
float closeup=1.-smoothstep(.31,1.59,length(fwidth(p)));
float dots=smoothstep(.384,.649,mote+.22*M.y-.074*M.x)*closeup;
float silt=smoothstep(.09,.78,M.x-.71*M.z+.34*F.z);
float3 c=lerp(base,graphite,skin*(.36+.05*brow));
c=lerp(c,float3(.088,.057,.033),.19*skin*silt);
float clusters=smoothstep(-.32,.56,.74*M.z-.52*M.x+.51*F.z);
float speckle=dots*(.18+.82*clusters)*skin*(.23+.38*flank+.41*brow-.22*wrist);
c+=float3(.066,.064,.052)*speckle;
return c*(.965+.185*M.x+.26*M.z+.156*F.z-.46*F.y);
"""
        rough='return clamp(.223+.056*M.x+.182*F.y+.074*M.z-.087*F.z,.119,.433);'
    rgb=code('Oxidised casting' if bronze else 'Dark wet skin',body,-531,-415,
             Dye=dye,M=grain,F=film,P=position)
    output(rgb,'BASE_COLOR')
    output(code('Wetness',rough,-454,-59,1,M=grain,F=film),'ROUGHNESS')
    scalar(.64 if bronze else .012,'METALLIC',168)
    scalar(.46 if bronze else .58,'SPECULAR',311)
    # The cistern has no moving reflection probe. Suggest the overhead
    # opening and the long screen lights. Keep the broad reflection soft
    # at the silhouette. Break only the inner highlight with surface grain.
    world=node('WorldPosition',-1276,1114)
    bounce=code('Roof opening, window bars and grazing reflection',"""
float3 dx=ddx(W.xyz),dy=ddy(W.xyz);
float3 tx=cross(dy,N),ty=cross(N,dx);
float det=dot(tx,dx);
float3 grad=(tx*ddx(F.x)+ty*ddy(F.x))*sign(det)/max(abs(det),.00001);
float3 wet=normalize(N-grad*.81);
float3 r=reflect(-Eye,wet);
float3 ray=reflect(-Eye,N);
float edge=pow(1.-saturate(dot(N,Eye)),3.8);
float ceiling=pow(saturate(dot(ray,normalize(float3(-.39,.46,.88)))),17.);
float arch=pow(saturate(dot(r,normalize(float3(.36,-.57,.78)))),75.);
float pin=pow(saturate(dot(r,normalize(float3(.28,-.43,.67)))),287.);
float windowBand=pow(saturate(1.-abs(r.z-.37)),19.)*smoothstep(.26,.91,abs(r.x));
float varMask=saturate(.71+.29*M.x-.61*F.y+.41*M.z+.38*F.z);
float key=saturate(dot(N,normalize(float3(.72,.31,.68))));
float fill=saturate(dot(N,normalize(float3(-.07,-.79,.63))));
float3 soft=float3(1.,.91,.76)*key+float3(.48,.66,.93)*fill;
float3 sheen=float3(.041,.066,.085)*edge+float3(.055,.083,.122)*ceiling;
float3 flash=float3(.244,.223,.196)*arch+float3(.54,.521,.482)*pin+
             float3(.12,.125,.137)*windowBand;
return C*(BASEWEIGHT+soft*SIDEWEIGHT)+(sheen+varMask*flash)*GLASSWEIGHT;
""".replace('BASEWEIGHT','.284' if bronze else '.346')
       .replace('SIDEWEIGHT','.44' if bronze else '.883')
       .replace('GLASSWEIGHT','.43' if bronze else '1.08'),
        -468,760,M=grain,N=n,Eye=eye,C=rgb,F=film,W=world)
    output(bounce,'EMISSIVE_COLOR')

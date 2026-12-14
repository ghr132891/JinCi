"""Water in B3. A local reflection proxy for the chamber, columns and lamp locations."""
import unreal as u
from surface_materials import node,code,output,sample


def pool(mat, *, hanguang=False):
    mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
    mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    p=code('Room position','return P.xyz+float3(0.,5030.,4200.);',-2740,247,
           P=node('WorldPosition',-2980,254))
    t=node('Time',-2700,604)
    a=code('Long swells','return P.xy/float2(962.,694.)+T*float2(.009,-.011);',
           -2350,191,2,P=p,T=t)
    b=code('Fine ripples','return float2(P.x+.66*P.y,P.y-.66*P.x)/414.+T*float2(-.018,.012);',
           -2350,483,2,P=p,T=t)
    field=code('Ripples returning from the pier foot',"""
float2 q=abs(P.xy);
float2 side=q.x>q.y ? q.xy : q.yx;
float2 toColumn=side-float2(1745.,round(side.y/756.)*756.);
float radius=length(toColumn);
float ripple=.046*sin(radius*.145-2.14*T)*exp(-radius*.006);
float2 offset=normalize(toColumn+.0001)*ripple;
return normalize(float3(A.xy*.39+B.yx*.21+offset,1.));
""",-1692,380,P=p,T=t,A=sample('Spring_N',-2001,136,a),B=sample('Spring_N',-2001,486,b))
    wave=field
    if hanguang:
        wave=code('Reflected swell and capillary rings',"""
float2 rel=float2(abs(P.x)-1050.,P.y-538.);
float dist=length(rel);
float2 normal=rel*rsqrt(.001+dot(rel,rel));
normal.x*=sign(P.x);
float2 swirl=normal*.032*sin(.152*dist-2.32*T)*exp2(-.0095*dist);
float2 base=N.xy*float2(.81,.91)+swirl;
return normalize(float3(base,1.));
""",-1407,538, N=field,P=p,T=t)
    eye=node('CameraVectorWS',-1692,-370)
    depth=node('DepthFade',-1036,717,fade_distance_default=133.,opacity_default=1.)
    if hanguang:
        from hanguang_water import reflection
        return reflection(p,wave,eye,depth,t)
    # Intersect the reflected view ray with the actual square chamber.
    # Keep the broad silhouettes coherent while the narrow muntins disperse.
    wall=code('Reflected piers, upper screens and wood',"""
float3 r=reflect(-Eye,W);
float2 along=(sign(r.xy)*1780.-P.xy)/float2(abs(r.x)>.0001?r.x:.0001,abs(r.y)>.0001?r.y:.0001);
float travel=max(0.,min(along.x,along.y));
float3 hit=P+travel*r;
float u=along.x<along.y?hit.y:hit.x;
float z=hit.z;
float surf=frac((u+378.)/756.)-.5;
float column=1.-smoothstep(35.,73.,abs(surf*756.));
float2 q=float2(frac(u/756.)-.5,z-754.);
float panes=(1.-smoothstep(.34,.407,abs(q.x)))*(1.-smoothstep(96.,147.,abs(q.y)));
float bar=smoothstep(6.,21.,abs(frac(u/150.)-.5)*150.);
float band=1.-smoothstep(27.,62.,abs(z-545.));
float roof=smoothstep(955.,1147.,z);
float3 shaft=lerp(float3(.103,.123,.108),float3(.082,.042,.031),smoothstep(302.,326.,z));
float3 plaster=lerp(float3(.079,.131,.156),shaft,max(column,band));
float warm=smoothstep(.12,.24,abs(q.x));
float3 glow=lerp(float3(.211,.362,.415),float3(.408,.213,.078),warm);
float3 sky=plaster+glow*panes*(.35+.65*bar);
return lerp(sky,float3(.023,.054,.067),roof);
""",-1120,-390,P=p,W=wave,Eye=eye)
    # Project the known lamp positions into the reflection. The long
    # penumbra is strongest at grazing angles, including on the first drain.
    lanterns=code('Warm lamp streaks',"""
float3 dir=reflect(-Eye,W);
float energy=0.;
float3 lamps[6]={float3(1050.,538.,372.),float3(-1050.,538.,252.),
                 float3(825.,1520.,371.),float3(-825.,1520.,371.),
                 float3(433.,-1070.,120.),float3(-433.,-1070.,120.)};
[unroll] for (int i=0;i<6;++i)
{
    float3 v=lamps[i]-P;
    float3 d=v*rsqrt(.001+dot(v,v));
    float radial=length(d.xy-dir.xy);
    float spread=saturate(1.-radial*7.-abs(d.z-dir.z)*1.74);
    energy+=spread*spread*step(.01,v.z)*saturate(1.14-length(v)*.00041);
}
return energy*(.65+.35*smoothstep(.012,.071,abs(W.y-W.x)));
""",-1073,71,1,P=p,W=wave,Eye=eye)
    glow=code('Tarn and shallow contact foam',"""
float fres=pow(1.-saturate(dot(Eye,W)),3.6);
float brush=smoothstep(.031,.118,abs(W.y+.59*W.x));
float foam=(1.-smoothstep(.01,.076,D))*(.15+.56*brush);
float3 r=reflect(-Eye,W);
float sky=pow(saturate(dot(r,normalize(float3(-.32,-.55,.84)))),53.);
float3 ink=float3(.006,.028,.037)*(.61+1.49*W.x+.63*(1.-D));
float3 light=Wall*(.144+.85*fres)+float3(1.,.55,.182)*L;
return ink+light+float3(.16,.342,.396)*(foam+brush*.093+sky*(.164+.91*brush));
""",-531,-189,W=wave,D=depth,Eye=eye,Wall=wall,L=lanterns)
    output(glow,'EMISSIVE_COLOR')
    output(code('Water clarity and shallow edges',"""
float ripple=smoothstep(.04,.127,abs(W.x-W.y));
return saturate(.091+.89*smoothstep(.17,.95,D)+.21*ripple+.35*(1.-smoothstep(.0,.061,D)));
""",-518,487,1,W=wave,D=depth),'OPACITY')

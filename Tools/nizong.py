"""Local shoe impressions and capillary fronts in Gongying's wet film."""
names=tuple('SiltStep'+str(i) for i in range(6))
contact="""
float2 bound=abs(P.xy-Window.xy);
[branch] if (Window.z<=0. || max(bound.x,bound.y)>Window.z) return float4(0.,0.,0.,0.);
float4 marks[6]={SiltStep0,SiltStep1,SiltStep2,SiltStep3,SiltStep4,SiltStep5};
float2 slope=0.;
float depth=0., rim=0.;
[unroll] for (int i=0;i<6;i++)
{
    float4 mark=marks[i];
    float age=mark.z;
    float2 d=P.xy-mark.xy;
    [branch] if (age>=0. && dot(d,d)<5476.)
    {
        float sn,cs;
        sincos(mark.w,sn,cs);
        float2 axis=float2(cs,sn);
        float2 lateral=float2(-sn,cs);
        float2 shoe=float2(dot(d,axis),dot(d,lateral));
        // Anchor at the ankle. Leave the raised arch between heel and forefoot.
        float2 q=float2(shoe.x-clamp(shoe.x,5.,11.),shoe.y);
        float2 heel=shoe+float2(1.,0.);
        float dist=min(length(q)-5.25,length(heel)-4.35);
        dist+=clamp((Grain.g-.17)*5.5,-.7,.8);
        float life=1.-smoothstep(.44,1.48,age);
        float printMask=1.-smoothstep(-1.35,1.25,dist);
        float bank=(1.-smoothstep(.25,2.2,abs(dist-1.1)))*life;
        depth=max(depth,life*printMask);
        rim=max(rim,bank);
        // First the toe parts the shallow water, then a secondary crest follows.
        float2 local=float2((shoe.x-5.)*.84,shoe.y);
        float r=length(local);
        float front=r-(5.+age*(62.-21.*age));
        float width=1.85+age*2.1;
        float wave=exp2(-front*front/(width*width))-.62*exp2(-.57*(front+5.)*(front+5.)/(width*width));
        float2 outward=(axis*(local.x*.84)+lateral*local.y)/max(1.,r);
        slope+=outward*(wave*.56*(1.-smoothstep(.04,.84,age))*Bed.a);
        slope+=lateral*sign(shoe.y)*bank*.21;
    }
}
return float4(slope,depth,rim)*(1.-Sheet);
"""


def stamps(g,u,pos,bed,runoff,fine):
    window=g.node('VectorParameter',-3200,940,parameter_name='SiltWindow',default_value=u.LinearColor(0.,0.,0.,0.))
    params={}
    for i,name in enumerate(names):
        y=1260+i*320
        stamp=g.node('VectorParameter',-3200,y,parameter_name=name,default_value=u.LinearColor(0.,0.,-1.,0.))
        params[name]=g.code(name,'return float4(At,Yaw);',-2780,y,4,At=stamp,Yaw=(stamp,'A'))
    impact=g.code('Footfall on the drained pond',contact,-1220,1050,4,
                  P=pos,Window=window,Bed=bed,Sheet=runoff,Grain=fine,**params)
    colour=g.code('Damp compressed silt',"""
float3 pressed=Bed.rgb*(1.-.60*Mark.z)+float3(.048,.037,.019)*Mark.w;
return float4(lerp(pressed,Bed.rgb,Bed.a*.85),Bed.a);
""",-740,1330,4,Bed=bed,Mark=impact)
    return impact,colour

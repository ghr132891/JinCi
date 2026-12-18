"""Insert local mesh reflections before the coping and lily layers."""


def shader(fans):
    assert fans.count("return col;")==1
    return fans.replace("return col;", """
float3 viewRay=normalize(R.xyz);
float horizontal=max(.001,length(viewRay.xy));
float2 axis=viewRay.xy/horizontal;
float weight=Plants*smoothstep(.20,.51,axis.y)*(1.-smoothstep(.77,.93,viewRay.z))
             *(1.-smoothstep(2.,6.,Wave.w));
[branch] if(weight>.001 && abs(zone.x-414.)<560. && abs(zone.y)<395.)
{
    // Intersect the reflected ray with the centre plane of this stand.
    // Reproject the SAME intersection into all four adjacent views.
    float travel=-zone.y/viewRay.y;
    float hitX=(zone.x-414.)*hand+travel*viewRay.x;
    float hitZ=P.z-3603.2+travel*viewRay.z;
    float contact=smoothstep(-32.,12.,-zone.y);
    float3 meshColor=Behind.rgb;
    [branch] if(abs(hitX)<612. && hitZ<375. && contact>.001)
    {
        float az=clamp((atan2(axis.x,axis.y)*57.29578+70.)/20.,0.,7.);
        float el=clamp((atan2(viewRay.z,horizontal)*57.29578-6.)/12.,0.,4.);
        float2 first=min(floor(float2(az,el)),float2(6.,3.));
        float2 blend=smoothstep(0.,1.,float2(az,el)-first);
        float pool=clamp(round((Box.x+14220.)/1570.),0.,2.);
        float phase=Sec*1.56+.017*(Box.x+hand*414.+hitX)+.014*6110.+.008*(3603.2+hitZ);
        float gust=sin(phase)+.32*sin(phase*1.61-.022*6110.);
        hitX-=(1.45*gust+.51*sin(.83*phase-.013*6110.))*smoothstep(8.,75.,hitZ);
        float lod=clamp(log2(max(.1,Wave.w)*.75),0.,1.8);
        float3 mask=0.;
        [unroll] for(int k=0;k<4;k++)
        {
            float2 stepUV=float2(k%2,k/2);
            float2 slot=first+stepUV;
            float2 angle=(slot*float2(20.,12.)+float2(-70.,6.))*.017453293;
            float2 s=sin(angle),c=cos(angle);
            float edge=(245.*abs(s.x)+136.*c.x)*s.y+22.;
            float top=148.*c.y+edge;
            float2 uv=float2(.5+hitX*c.x/576.,(top-hitZ*c.y+hitX*s.x*s.y)/(top+edge));
            uv=(slot+float2(0.,pool*5.)+clamp(uv,.012,.988))/float2(8.,16.);
            float2 factor=lerp(1.-blend,blend,stepUV);
            mask+=Texture2DSampleLevel(Bank,BankSampler,uv,lod).rgb*factor.x*factor.y;
        }
        float cover=saturate(mask.r+mask.g);
        float light=saturate(mask.b/max(.01,cover));
        float3 leaf=float3(.012,.026,.006)+light*float3(.064,.089,.017);
        float3 seed=float3(.024,.012,.005)+light*float3(.145,.066,.019);
        float3 pigment=lerp(leaf,seed,saturate(mask.g/max(.01,cover)));
        meshColor=lerp(meshColor,pigment,.95*cover*contact);
    }
    col=lerp(col,meshColor,weight);
}
return col;
""")

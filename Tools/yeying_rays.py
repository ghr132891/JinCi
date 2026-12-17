"""Directional water reflections from the eight bank mesh views per elevation."""
import re


def shader(header):
    sites=re.findall(r'{(-?\d+), (-?\d+), (\d+), (\d+), (-?1)}',header)
    assert len(sites)==8
    def select(i):
        x,y=map(int,sites[i][:2])
        if i%4==3:
            return f'float3({x}.,{y}.,{i}.)'
        cut=(x+int(sites[i+1][0]))*.5
        return f'(bankX<{cut}?float3({x}.,{y}.,{i}.):{select(i+1)})'
    return """
float3 result=Behind.rgb;
float3 dir=normalize(R.xyz);
float flatLen=max(.001,length(dir.xy));
float2 axis=dir.xy/flatLen;
float face=abs(axis.y);
float fade=Plants*smoothstep(.20,.53,face)*(1.-smoothstep(.76,.929,dir.z))
            *(1.-smoothstep(1.9,6.,Wave.w));
[branch] if(fade>.001)
{
    float2 pool=P.xy-float2(-12650.,3970.);
    float bankX=pool.x+axis.x*(sign(axis.y)*728.-pool.y)/axis.y;
    float3 bed=axis.y>0.?"""+select(0)+":"+select(4)+""";
    float2 local=pool-bed.xy;
    float forward=-dot(local,axis);
    float across=dot(local,float2(face,-axis.x*sign(axis.y)));
    float height=(P.z-3603.2)*flatLen+forward*dir.z;
    [branch] if(abs(across)<124. && forward>0. && height<106.)
    {
        // Same sin/cos projection and bounds as the supersampled bank bake.
        float az=clamp((atan2(axis.x,face)*57.29578+70.)/20.,0.,7.);
        float el=clamp((atan2(dir.z,flatLen)*57.29578-6.)/16.,0.,3.);
        float2 slot=min(floor(float2(az,el)),float2(6.,2.));
        float2 mixView=smoothstep(0.,1.,float2(az,el)-slot);
        float2 elev=sin((6.+16.*(slot.y+float2(0.,1.)))*.017453293);
        float2 v=(88.+48.*elev-height)/(98.+168.*elev);
        float2 anchor=bed.xy+float2(-12650.,3970.);
        float phase=Sec*1.56+dot(anchor,float2(.017,-.014))+.008*(3603.2+height);
        float gust=sin(phase)+.32*sin(phase*1.61+.022*anchor.y);
        float sway=1.45*gust+.51*sin(.83*phase+.013*anchor.y);
        // Keep the pebble band and the roots anchored at the water surface.
        across-=sway*(face-.63*axis.x*sign(axis.y))*smoothstep(11.,59.,height);
        float u=(slot.x+.5+across/256.)*.125;
        v=(bed.z*4.+slot.y+float2(0.,1.)+clamp(v,.035,.965))/32.;
        float lod=clamp(log2(max(.1,Wave.w)*.88),.08,2.);
        float3 a=Texture2DSampleLevel(Bank,BankSampler,float2(u,v.x),lod).rgb;
        float3 b=Texture2DSampleLevel(Bank,BankSampler,float2(u+.125,v.x),lod).rgb;
        float3 c=Texture2DSampleLevel(Bank,BankSampler,float2(u,v.y),lod).rgb;
        float3 d=Texture2DSampleLevel(Bank,BankSampler,float2(u+.125,v.y),lod).rgb;
        float3 mask=lerp(lerp(a,b,mixView.x),lerp(c,d,mixView.x),mixView.y);
        float cover=saturate(mask.r+mask.g);
        float light=saturate(mask.b/max(.01,cover));
        float3 leaf=float3(.018,.031,.007)+light*float3(.068,.096,.022);
        float3 rock=float3(.015,.017,.012)+light*float3(.093,.079,.058);
        float3 tint=lerp(leaf,rock,mask.g/max(.01,cover));
        float strength=.84*fade*smoothstep(0.,8.,forward)*(1.-smoothstep(81.,104.,height));
        result=lerp(result,tint,cover*strength);
    }
}
return result;
"""

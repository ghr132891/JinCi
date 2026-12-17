"""Project the hall panorama into the sheltered part of the fish pond."""
import qingwu

# Keep the existing bank, reflected posts and wake normals. Only the
# panorama samples a narrower range of slopes in the middle distance.
arcade = """
float farBank=max(abs(P.x),abs(P.y));
float gap=1.-smoothstep(2140.,2660.,farBank);
float pool=gap*(1.-Leaf.r)*smoothstep(-450.,85.,P.z);
float grazing=1.-smoothstep(.35,.72,Eye.z);
float calm=pool*grazing*smoothstep(3.,20.,Wave.w);
float3 flat=float3(-Eye.xy,Eye.z);
float3 ray=lerp(R,flat,.49*calm);
float2 extent=float2(ray.x>0.?3320.:3960.,3490.);
float2 reach=(extent-sign(ray.xy)*P.xy)/max(abs(ray.xy),.0001);
float3 hit=P+min(reach.x,reach.y)*ray;
float2 uv=float2(.5+atan2(hit.y,hit.x+.0001)*.15915494,
                 1.-atan2(max(1.,hit.z-134.),max(1.,length(hit.xy)))*.63661977);
float lod=clamp(log2(max(1.,Wave.w)*.22),.44,3.35);
float width=length(float2(ddx(Eye.z),ddy(Eye.z)))*652.;
float detail=clamp(log2(max(1.,width))+.8+.45*smoothstep(42.,156.,Wave.w),.8,2.4);
float3 env=Texture2DSampleLevel(Court,CourtSampler,uv,lerp(lod,detail,calm)).rgb;
float high=smoothstep(.22,.43,env.b);
float3 tint=lerp(float3(1.02,1.05,1.09),float3(.65,1.,1.18),high);
float3 wood=env*float3(1.25,1.09,1.02);
return float4(tint*lerp(env,wood,calm*(1.-high)),high);
"""


def water(base):
    tide = qingwu.wind(base)
    tide.arcade = arcade
    return tide

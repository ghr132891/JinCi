"""North pool seed heads in world cm, measured before vertex wind displacement."""
import re

# Keep the full set under test against JC_SEED_STALK in the study logs.
STALKS = (
    ((-13859.5013,4702.6017,3598.5000), (-13862.6221,4696.1010,3664.0550), 0),
    ((-13822.7352,4701.5152,3598.5000), (-13809.1526,4700.0374,3660.6033), 1),
    ((-12148.5289,4694.7897,3598.5000), (-12150.1157,4687.6230,3665.2293), 0),
    ((-11349.0880,4695.9035,3598.5000), (-11350.2149,4688.4944,3666.6299), 0),
    ((-11318.4989,4707.5331,3598.5000), (-11306.1224,4709.8911,3655.7688), 1),
    ((-14000.3690,3253.3460,3598.5000), (-13998.3956,3259.1651,3654.3597), 0),
    ((-13055.8057,3236.1416,3598.5000), (-13058.2295,3243.0444,3665.0088), 0),
    ((-13024.5531,3242.7523,3598.5000), (-13012.1790,3242.7336,3654.7459), 1),
    ((-11600.9708,3249.0761,3598.5000), (-11598.8228,3255.3315,3658.6268), 0),
)


def verify_stalks(log):
    rows = re.findall(r'JC_SEED_STALK root=([^ ]+) collar=([^ ]+) side=([01])\b', log)
    actual = [(tuple(map(float, a.split(','))), tuple(map(float, b.split(','))), int(side))
              for a, b, side in rows]
    if actual != list(STALKS) or log.count('JC_SEED_STALK ') != len(STALKS):
        raise ValueError("The north bank geometry no longer matches the water material")


def shader():
    def vector(v):
        return ','.join(f'{x:.4f}' for x in v)

    roots = ',\n'.join('    float3('+vector(p)+')' for p, _, _ in STALKS)
    tips = ',\n'.join('    float4('+vector(t)+f',{side}.)' for _, t, side in STALKS)
    return """
float3 colour=Behind.rgb;
float fade=Plants*(1.-smoothstep(1.2,4.5,Wave.w));
[branch] if(fade>0. && R.z>.006)
{
    const float3 bases[9]={
""" + roots + """
    };
    const float4 collars[9]={
""" + tips + """
    };
    float3 dir=normalize(R.xyz);
    float closest=1.e5;
    float coverage=0.;
    float3 pigment=0.;
    [loop] for(int k=0;k<9;++k)
    {
        // Reject each stand using a sphere enclosing stem, head and wind.
        float3 start=bases[k]-P.xyz;
        float3 shaft=collars[k].xyz-bases[k];
        float3 mid=start+.6*shaft;
        float along=dot(mid,dir);
        float3 miss=mid-dir*along;
        [branch] if(along> -46. && along<closest+46. && dot(miss,miss)<2116.)
        {
            // Same world-space phase as M_YejuLeaf at the collar, with a
            // straight centreline approximation between the pinned root and top.
            float3 top=collars[k].xyz;
            float phase=Sec*1.56+dot(top.xy,float2(.017,-.014))+.008*top.z;
            float gust=sin(phase)+.32*sin(1.61*phase+.022*top.y);
            float sway=.92*(1.45*gust+.51*sin(.83*phase+.013*top.y));
            float3 axis=shaft+float3(sway,.63*sway,.193*cos(phase));
            // Project into the plane perpendicular to the reflected ray.
            float3 across=axis-dir*dot(dir,axis);
            float f=clamp(-dot(start,across)/max(.0001,dot(across,across)),0.,1.19);
            float3 delta=start+f*axis;
            float t=dot(delta,dir);
            float dist=length(delta-t*dir);
            float husk=smoothstep(.984,1.022,f);
            float width=lerp(.68-.26*min(f,1.),clamp(.022*shaft.z,1.12,1.83),husk);
            float blur=.22+min(1.4,.32*Wave.w+.0016*max(0.,t));
            float mask=(1.-smoothstep(width-blur,width+blur,dist))*smoothstep(0.,2.,delta.z);
            if(t>0. && t<closest && mask>.001)
            {
                float3 seed=lerp(float3(.103,.038,.012),float3(.205,.096,.024),collars[k].w);
                pigment=lerp(float3(.093,.117,.035),seed,husk);
                coverage=mask;
                closest=t;
            }
        }
    }
    colour=lerp(colour,pigment,.86*coverage*fade);
}
return colour;
"""

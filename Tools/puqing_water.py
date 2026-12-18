"""Specialise the south reflection graph without changing its atlas or wave train."""

# A SouthGauge in TempleWalk always has Y=-6940 and X in {-14220,-12650,-11080}.
# Only fold branch selectors. Keep actual world positions and all wave phases.
SELECTORS=(
    ('abs(Box.y)<2000.', 'false', 4),
    ('abs(Box.y)<6000.', 'false', 1),
    ('Box.x<-18000.', 'false', 3),
    ('Box.y>0.', 'false', 3),
    ('sign(Box.y)', '(-1.)', 2),
    ('Box.y < -6000.', 'true', 2),
    ('Box.y>3000.', 'false', 1),
)

# Each pair of azimuths and elevations is shared by all four samples.
# Project in the order 00,10,01,11 and keep both angular interpolations.
PROJECTION="""
        float2 azimuth=(20.*(first.x+float2(0.,1.))-70.)*.017453293;
        float2 elevation=(12.*(first.y+float2(0.,1.))+6.)*.017453293;
        float2 sx,cx,sy,cy;
        sincos(azimuth,sx,cx);
        sincos(elevation,sy,cy);
        float4 edge=(245.*abs(sx.xyxy)+136.*cx.xyxy)*sy.xxyy+22.;
        float4 top=148.*cy.xxyy+edge;
        float4 v=(top-hitZ*cy.xxyy+hitX*sx.xyxy*sy.xxyy)/(top+edge);
        v=(first.y+pool*5.+float4(0.,0.,1.,1.)+clamp(v,.012,.988))*.0625;
        float2 u=(first.x+float2(0.,1.)+clamp(.5+hitX*cx/576.,.012,.988))*.125;
        float3 a=Texture2DSampleLevel(Bank,BankSampler,float2(u.x,v.x),lod).rgb;
        float3 b=Texture2DSampleLevel(Bank,BankSampler,float2(u.y,v.y),lod).rgb;
        float3 c=Texture2DSampleLevel(Bank,BankSampler,float2(u.x,v.z),lod).rgb;
        float3 d=Texture2DSampleLevel(Bank,BankSampler,float2(u.y,v.w),lod).rgb;
        float3 mask=lerp(lerp(a,b,blend.x),lerp(c,d,blend.x),blend.y);
"""


def reflection(source):
    """Evaluate the old fan only where it still contributes to the blend."""
    start=source.index('[branch] if(Plants>.01')
    view=source.index('float3 viewRay=',start)
    branch=source.index('[branch] if(weight>.001',view)
    project=source.index('        float3 mask=0.;',branch)
    shade=source.index('        float cover=',project)
    # The entire fan domain (528 x 342 cm) is inside the atlas domain
    # (560 x 395 cm). Outside the latter neither path contributes.
    assert 'abs(zone.x-414.)<528. && abs(zone.y)<342.' in source[start:view]
    assert 'abs(zone.x-414.)<560. && abs(zone.y)<395.' in source[branch:project]
    fans=source[start:view].replace('if(Plants>.01','if(weight<1. && Plants>.01')
    return (source[:start]+
            'if(Plants<=.001 || Wave.w>=14. || abs(zone.x-414.)>=560. || abs(zone.y)>=395.) return col;\n'+
            source[view:branch]+fans+source[branch:project]+PROJECTION+source[shade:])


def revise(original,bank):
    result=list(original)
    assert result.count(bank)==1
    result[result.index(bank)]=reflection(bank)
    for key,replacement,count in SELECTORS:
        if sum(code.count(key) for code in result)!=count:
            raise ValueError('check south pool selector '+key)
        result=[code.replace(key,replacement) for code in result]
    return result

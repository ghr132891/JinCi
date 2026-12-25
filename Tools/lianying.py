"""Let resolved middle-distance slopes break up the gallery and roof reflections."""
from copy import copy

# World-space water footprint in cm. The bank, exposed bed and unresolved
# horizon retain the original filtered panorama. Keep floating leaves pinned.
weight="""
float lyOpen=1.-smoothstep(2240.,2790.,max(abs(P.x),abs(P.y)));
float lyView=smoothstep(.07,.20,Eye.z)*(1.-smoothstep(.54,.78,Eye.z));
float lyScale=smoothstep(3.,12.,Wave.w)*(1.-smoothstep(38.,78.,Wave.w));
float lyGain=lyOpen*lyScale*lyView*(1.-Leaf.r)*smoothstep(-110.,94.,P.z);
"""

# The shared reflected ray already filters the normal at wide footprints.
# Reduce the second flattening only for the panorama, retaining the same
# ray for gallery columns, coping stones and lily undersides.
projection=weight+"""
float3 ray=lerp(R,flat,.49*calm*(1.-.86*lyGain));
"""

# Add a small amount of scattered light on wind-facing facets of dark
# reflections. Do not brighten sunlit sky, the shoreline, posts or wakes.
scatter=weight+"""
float lyFace=smoothstep(-.018,.029,dot(Wave.xy,Eye.xy));
float lyShade=(1.-Sky.a)*(1.-Shore.a)*(1.-Bay.a)*(1.-saturate(Wash.z));
float lyRipple=lyGain*lyShade*lyFace*lyFace;
image+=lyRipple*float3(.021,.053,.056);
"""


def finish(base):
    tide=copy(base)
    anchor='float3 ray=lerp(R,flat,.49*calm);'
    assert tide.arcade.count(anchor)==1
    tide.arcade=tide.arcade.replace(anchor,projection)
    tide.rim+=scatter
    return tide

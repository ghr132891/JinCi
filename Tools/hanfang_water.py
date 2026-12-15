"""Hanfang. Use the same lily footprint as the contact and occlusion pass."""
from pathlib import Path
import sys

# D.y is the signed distance in centimetres to the nearest pad, flower or bud.
# Invert the water plane's two screen derivatives to recover the world gradient.
# Keep all derivatives outside the branch. Silhouette pixels fall back to zero.
_WAKES = """
float2 du=ddx(P.xy), dv=ddy(P.xy);
float2 df=float2(ddx(D.y),ddy(D.y));
float det=du.x*dv.y-du.y*dv.x;
float2 grad=float2(dv.y*df.x-du.y*df.y,du.x*df.y-dv.x*df.x);
float2 padNormal=grad*sign(det)/max(.000001,max(abs(det),length(grad)));
float gap=max(0.,D.y);
float margin=(1.-smoothstep(.6,3.7,pixel))*(1.-smoothstep(2.,22.,gap));
margin*=smoothstep(-2.,.3,D.y);
float meniscus=.074*(1.-smoothstep(.24,2.14,gap));
float phase=dot(LilyFrame.zw,float2(2.7,4.1));
float small=.019*sin(.91*gap-2.36*Sec+phase+.31*sin(phase+Sec));
normalSlope+=padNormal*margin*(meniscus+small);
float2 offset=LilyFrame.xy;
float r=length(offset);
float extent=min(159.,Box.z*.161);
float age=frac(Sec*(.152+.014*LilyFrame.z)+phase+.0017*Box.x+.00081*Box.y);
float propagation=extent*age;
float delta=r-propagation;
float envelope=smoothstep(0.,.16,age)*(1.-smoothstep(.5,1.,age));
float outer=1.-smoothstep(extent*.76,extent,r);
float train=sin(.246*delta)+.39*sin(.442*(delta+9.)-.84*age);
float wake=train*envelope*outer*(1.-smoothstep(7.,46.,abs(delta)));
normalSlope+=.021*detail*wake*offset/max(1.,r);
"""

_RAY = """
float taper=smoothstep(1.65,10.5,Wave.w);
float3 slope=normalize(float3(Wave.xy*(1.-.74*taper),Wave.z));
float3 r=reflect(-Eye,slope);
return float3(r.xy,max(.001,r.z));
"""


# Strong at the point of contact. Leave only a faint, broad penumbra.
_CONTACT = '(.56*(1.-smoothstep(-1.,3.7,D.y))+.22*(1.-smoothstep(-1.,10.5,D.y)))'


def make_water(apply):
    import unreal as u
    sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
    import linting_water
    return linting_water.make_water(apply, edition='Hanfang', wakes=_WAKES,
                                    reflected_ray=_RAY, pad_contact=_CONTACT)


if __name__=='__main__':
    import unreal as u
    make_water('-jincihanfangapply' in u.SystemLibrary.get_command_line().lower())

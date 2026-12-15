"""The two flights interrupt the long masonry wall at the ends of the bridge."""
from copy import copy

# Each tread is 50 cm deep and rises 30 cm. Blend only around a riser,
# leaving the normal rectangular pond below the bridge deck.
steps="""
float rise=smoothstep(-6.,5.,P.z);
float run=50.*(rise+smoothstep(24.,35.,P.z)+smoothstep(54.,65.,P.z)
                   +smoothstep(84.,95.,P.z)+smoothstep(114.,125.,P.z));
"""
# Distance from a water pixel to the nearer of the last wet riser,
# the return wall and the corner of the opening. Preserve the original
# absolute bank convention for the contact and rim terms downstream.
inlet=steps+"""
float2 gap=max(0.,3000.-abs(P.xy));
float side=420.-abs(P.y);
[branch] if(rise>0. && side>0. && gap.x<328.)
{
    float corner=length(float2(max(0.,gap.x-toe),side));
    float riser=max(0.,3000.+run-abs(P.x));
    float dist=min(corner,riser);
    float open=smoothstep(0.,26.,side)*rise*(1.-smoothstep(263.,328.,gap.x));
    gap.x=lerp(gap.x,dist+toe,open);
}
"""
# The bank lookup encodes the four elevations as X+, Y+, X-, Y-.
# A reflected ray through an opening reaches the recessed riser or a
# return wall further back. Use the actual station where it crosses X.
reflection=steps+"""
float opening=0.;
[branch] if(rise>0. && frac(2.*Coord.y)<.5 && abs(Coord.w)<420.)
{
    float station=abs(Coord.w);
    float side=420.-station;
    float travel=max(0.,3000.+run-max(abs(P.x),3000.-toe));
    float extra=min(travel,side);
    float angle=clamp((Coord.z-P.z)/max(1.,3000.-toe-abs(P.x)),.03,3.);
    opening=rise*smoothstep(0.,24.,side)*smoothstep(0.,105.,extra*angle+extra*.36);
}
"""
def recess(base):
    tide=copy(base)
    gap='float2 gap=max(0.,3000.-abs(P.xy));'
    assert tide.backwash.count(gap)==1
    tide.backwash=tide.backwash.replace(gap,inlet)
    toe='float toe=33.+3.*smoothstep(21.,34.,P.z)+8.*smoothstep(90.,103.,P.z);'
    assert tide.shell.count('soaked),alpha);')==1
    tide.shell=tide.shell.replace('float lod=',toe+reflection+'float lod=').replace(
        'soaked),alpha);','soaked),alpha*(1.-opening));')
    return tide

"""A shared travelling wave for the floating blade and its water contact."""

# World centimetres, game seconds. Both components use one phase per hub.
# The low swell carries the pad. Shorter waves add a smaller roll at the rim.
WAVE="""    float2 course=float2(.39,.92);
    float2 crosswind=float2(-.92,.39);
    float longPhase=dot(padHub,course)*.039-2.52*padTime;
    float shortPhase=dot(padHub,crosswind)*.062-3.285*padTime;
    float2 rocking=float2(sin(longPhase),sin(shortPhase));
    float2 padShift=course*(.54*cos(longPhase))+crosswind*(.31*cos(shortPhase));
    float heave=.078*rocking.x+.037*rocking.y;
    float2 gradient=course*(.011*cos(longPhase))+crosswind*(.007*cos(shortPhase));
"""

LEAF="""[branch] if(Stem.x< -32.)
{
    float2 arm=float2(Stem.x+64.,Stem.y);
    float2 padHub=P.xy-arm;
    float padTime=Seconds;
"""+WAVE+"""    // The petiole moves as a whole. Tilt is proportional to lever length.
    float lift=heave+dot(arm,gradient);
    float freeboard=max(0.,P.z-3603.2);
    return float3(padShift,max(lift,-.92*freeboard));
}
"""

CONTACT="""        float2 padHub=P.xy-float2(cs*offsetToHub.x-sn*offsetToHub.y,
                                  sn*offsetToHub.x+cs*offsetToHub.y);
        float padTime=PadClock;
"""+WAVE+"""        offsetToHub-=float2(cs*padShift.x+sn*padShift.y,-sn*padShift.x+cs*padShift.y);
        float2 lever=float2(cs*offsetToHub.x-sn*offsetToHub.y,sn*offsetToHub.x+cs*offsetToHub.y);
        float separation=smoothstep(-.12,.36,heave+dot(lever,gradient));
"""


def water(code):
    distance='        float dist=length(offsetToHub);'
    seal='pad=max(pad,.53*seal+.21*soft);'
    assert code.count(distance)==code.count(seal)==1
    return code.replace(distance,CONTACT+distance).replace(
        seal,'pad=max(pad,(.53-.17*separation)*seal+(.21-.05*separation)*soft);')

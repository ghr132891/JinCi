"""Sampling contract for the three planted rows in GardenLife.cpp, in cm."""
from math import hypot, sin

COUNT, FIRST, STEP = 12, 612, 36
Y, AMPLITUDE, FREQUENCY = 6110, 37, 2.4
RADIUS = 38
OFFSETS = (-1, 0, 1)

# Beyond one neighbour on either side, even the closest untested tuft is
# 1.5 steps away. Keep this assertion next to the HLSL used by UE.
assert STEP*1.5 > RADIUS
assert len(OFFSETS) == 3
stems = f"""
    float3 pick=clamp(k+float3({','.join(str(i)+'.' for i in OFFSETS)}),0.,{COUNT-1}.);
    float3 dx=x-{FIRST}.+{STEP}.*pick;
    float3 dy=P.y+{Y}.-{AMPLITUDE}.*sin(pick*{FREQUENCY});
    float3 d2=dx*dx+dy*dy;
    float nearTuft=sqrt(min(d2.x,min(d2.y,d2.z)));
    reed=max(reed,1.-smoothstep(6.,{RADIUS}.,nearTuft));
"""


def footprint(centre, x, y):
    """Distance clamped at the cutoff, before smoothstep. Mirrors the shader."""
    x = (x-centre) * (1 if abs(centre+12650)<100 else -1)
    k = min(COUNT-1, max(0, round((FIRST-x)/STEP)))
    candidates = [min(COUNT-1, max(0, k+i)) for i in OFFSETS]
    return min(RADIUS, min(hypot(x-FIRST+STEP*j, y+Y-AMPLITUDE*sin(j*FREQUENCY))
                           for j in candidates))

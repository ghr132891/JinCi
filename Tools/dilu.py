"""Choose droplet impacts on the open-water side of the Yihe lily rims, in cm."""
from math import hypot
from functools import lru_cache

from tingying_lilies import DRIFTS, PADS, FLOWERS, BUDS
import yihe_lilies


class _Rims:
    def __init__(self):
        self.edges = []

    def leaf_uv(self, verts, faces, colors, uv):
        if uv[0][0] < 4:
            return
        # The downturned lip is duplicated at the tail of each Yihe sheet.
        n = 0
        for f in reversed(faces):
            if f[1] != f[2]-1 or f[-1] >= f[1]:
                break
            n += 1
        assert n > 0
        self.edges.append(verts[-n-1:])

    def ell(self, *args, **kwargs):
        pass

    tube = ell


@lru_cache(maxsize=1)
def impacts():
    rims = _Rims()
    yihe_lilies.build(rims)
    assert len(rims.edges) == len(PADS)
    selected = []
    for cx, cy, _, a, _, *_ in DRIFTS:
        candidates = []
        for (x, y, r), edge in zip(PADS, rims.edges):
            if hypot(x-cx, y-cy) > min(95., .9*a) or r < 12:
                continue
            for u, v, z in edge:
                if z < .52 or not .8*r < hypot(u-x, v-y) < 1.2*r:
                    continue
                # Let a bead run just clear of the lip. Avoid the adjacent pads.
                k = 1.8 / hypot(u-x, v-y)
                px, py = u + k*(u-x), v + k*(v-y)
                gap = min(hypot(px-i, py-j)-1.07*w for i,j,w in PADS+FLOWERS+BUDS
                          if (i,j) != (x,y))
                score = min(gap, 27.) + 6.*z - .12*hypot(px-cx,py-cy)
                if gap > 9. and all(hypot(px-i,py-j)>134 for i,j,*_ in selected):
                    candidates.append((score, px, py, u, v, z))
        assert candidates, (cx,cy)
        selected.append(max(candidates)[1:])
    return tuple(selected)


# Each drop has its own period and first contact in game seconds. A single
# decision tree classifies water pixels and bead vertices, without ten wave
# evaluations per pixel. Keep even the fading last crest inside its cell.
RADIUS = 61.
TIMES = ((5.83, 1.71), (6.37, 2.76), (7.53, 2.86), (5.31, 1.14),
         (6.69, 3.35), (7.67, 1.99), (6.19, 4.44), (8.13, 5.68),
         (5.57, 2.47), (7.19, 3.88))


def split(indices):
    gaps = []
    for axis in (0, 1):
        seq = sorted(indices, key=lambda i: impacts()[i][axis])
        for k in range(1,len(seq)):
            a,b = (impacts()[i][axis] for i in seq[k-1:k+1])
            if b-a > 2*RADIUS + 1:
                gaps.append((min(k,len(seq)-k), b-a, axis, (a+b)/2, seq[:k], seq[k:]))
    assert gaps, indices
    return max(gaps)[2:]


def emit(indices, bead):
    if len(indices) == 1:
        i, = indices
        px,py,u,v,z = impacts()[i]
        period, first = TIMES[i]
        code = f'drop=float4({px:.4f},{py:.4f},{period:.3f},{first:.3f});'
        if bead:
            code += f' lip=float3({u-px:.4f},{v-py:.4f},{z:.4f});'
        return code
    axis, cut, left, right = split(indices)
    return (f'if(P.{"xy"[axis]}<{cut:.3f}){{\n{emit(left,bead)}\n}}'
            f'else{{\n{emit(right,bead)}\n}}')


def clock(bead):
    assert len(impacts()) == len(TIMES)
    return ('float4 drop;\n' + ('float3 lip;\n' if bead else '')
            + emit(range(len(TIMES)), bead) + """
float age=frac((Sec-drop.w)/drop.z)*drop.z;
""")


def release():
    # UV.x stores the undeformed vertex height (cm, packed from -1..1).
    # Gather on the turned edge, then follow the tangent and fall to the
    # water with g=980 cm/s². Submerge the entire mesh after contact.
    return clock(True) + """
float remain=drop.z-age;
float flight=sqrt(2.*lip.z/980.);
float fall=saturate(1.-remain/flight);
float size=.38*smoothstep(.0,.83,1.09-remain);
float3 local=float3(P.xy-drop.xy,UV.x*2.-1.);
float3 centre=float3(lip.xy*(1.-fall),lip.z*(1.-fall*fall));
centre.z+=size*.36*(1.-fall);
if(remain>1.09) centre=float3(0.,0.,-1.);
return centre+local*(float3(size,size,size*(1.+.28*fall))-1.);
"""


def packet():
    # The wave packet grows as its wavelengths disperse. Its energy
    # decays with radius. Damp the normal beneath floating leaves before
    # feeding both near-bank and far-field reflection paths.
    return """
float activeWater=smoothstep(-665.,-545.,P.z)*(1.-smoothstep(.68,2.65,footprint));
[branch] if(activeWater>0.)
{
""" + clock(False) + f"""
    float2 offsetCm=P.xy-drop.xy;
    float rr=dot(offsetCm,offsetCm);
    [branch] if(rr<{RADIUS**2:.1f} && age<1.76)
    {{
        float radius=sqrt(max(rr,.0001));
        float lead=31.*age;
        float delta=radius-lead;
        float envelope=1.-smoothstep(0.,1.,abs(delta)/(delta>0.?6.:5.+8.*age));
        float fade=(1.-smoothstep(1.05,1.76,age))*smoothstep(0.,.055,age);
        float spread=rsqrt(1.+radius*.13);
        float train=sin(delta*(.97-.11*age)-.022*delta*delta);
        float kick=.21*sin(age*33.)*(1.-smoothstep(.03,.24,age))*(1.-smoothstep(.5,3.1,radius));
        float power=activeWater*fade*(1.-.96*Leaf.r);
        slope+=offsetCm/max(1.2,radius)*power*(.129*envelope*spread*train+kick);
    }}
}}
"""

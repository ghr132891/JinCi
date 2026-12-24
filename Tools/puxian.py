"""Replace the six fans at the west return path. Run inside Blender."""
from math import cos, sin, pi
from pathlib import Path
from random import Random
import sys

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'Tools'))
from mathutils import Vector
from chuiman import Vine, mix
import yihe


def west(p):
    return -3085. < p[0] < -2990. and -2100. < p[1] < -1700.


def curve(points, t):
    # Centred cubic tangents preserve the six original midrib stations.
    n = len(points)-1
    j = min(int(t*n), n-1)
    a, b = points[j:j+2]
    before = points[j-1] if j else 2*a-b
    after = points[j+2] if j+2 <= n else 2*b-a
    f = t*n-j
    return a+(b-a)*(f*f*(3-2*f))+.5*f*(1-f)*((1-f)*(b-before)-f*(after-a))


class WestRush(Vine):
    def __init__(self, target, part):
        super().__init__(target, part)
        self.tube = self.stalk
        self.rush_rng = Random(414019)
        self.blades = self.heads = self.sheaths = 0
        self.westmost = 0.

    selected = staticmethod(west)

    def stalk(self, points, radii, c, m, n=7):
        if m == 'Wood' and n == 7 and len(points) == 6 and self.selected(points[0]):
            # A pale collar and slightly irregular velvet spike, still joined
            # to the original stalk and awn. Keep its silhouette in the atlas.
            self.heads += 1
            ends = list(map(Vector, points))
            from yuzhao import geo
            rng = Random(13821+self.heads*483)
            pigment = geo.colour(c)
            rings = (0., .019, .046, .104, .19, .28, .37, .46, .54, .62, .71, .8, .88, .94, .98, 1.)
            sizes = (.48, .97, 1.38, 1.59, 1.68, 1.7, 1.68, 1.65, 1.61, 1.63, 1.58, 1.53, 1.49, 1.36, .98, .47)
            axis = (ends[-1]-ends[0]).normalized()
            right = axis.cross(Vector((0, 1, 0))).normalized()
            side = axis.cross(right)
            phase = rng.random()*pi
            vertices, faces, colours = [], [], []
            for j, (t, radius) in enumerate(zip(rings, sizes)):
                centre = ends[0].lerp(ends[-1], t)+.19*sin(pi*t)*right
                for k in range(11):
                    angle = 2*pi*k/11+phase+.15*sin(7*t)
                    radial = cos(angle)*right+sin(angle)*side
                    r = radius*radii[2]/1.61*rng.uniform(.982, 1.018)
                    vertices.append(tuple(centre+radial*r))
                    # Interpolate the velvet down a continuous column of seeds.
                    # Keep neighbouring faces on the same colour at each corner.
                    shade = (.72+.31*t+.085*sin(angle*3.+4*t)+.068*cos(23*t+angle))
                    collar = max(0.,1.-t/.065)+max(0.,(t-.915)/.085)
                    colours.append(mix(tuple(channel*shade for channel in pigment),
                                       geo.colour('B39157'), .66*collar))
                    if j:
                        p, q = 11*j+k, 11*j+(k+1)%11
                        faces.append((p-11, q-11, q, p))
            faces.extend((tuple(reversed(range(11))), tuple(range(len(vertices)-11, len(vertices)))))
            assert len(vertices) == len(colours)
            dyes = dict(zip(vertices, colours))
            def sample(x, y, z):
                return dyes[(x, y, z)]
            geo.add(vertices, faces, lambda _: sample, 'Wood')
            return
        self.target.tube(points, radii, c, m, n)

    def leaf_uv(self, v, faces, dye, uv):
        if len(v) != 16 or uv[3][1] != .2 or not self.selected(v[1]):
            return super().leaf_uv(v, faces, dye, uv)
        self.blades += 1
        self.count[0] += 1
        rng = self.rush_rng
        mid = [Vector(v[j]) for j in range(1, 15, 3)]+[Vector(v[-1])]
        wings = [(Vector(v[j+2])-Vector(v[j]))*.5 for j in range(0, 15, 3)]
        wings.append(Vector((0,0,0)))
        extent = sum((b-a).length for a, b in zip(mid, mid[1:]))
        phase = rng.uniform(0., 2*pi)
        twist = rng.uniform(-.41, .41)
        drift = rng.uniform(-.076, .076)*extent
        dry = dye[-1][0] > dye[-1][1]
        lanes = (-1., -.38, 0., .38, 1.)
        steps = 14 if extent > 57. else 10
        vertices, quads, colours, cloth = [], [], [], []
        for i in range(steps):
            t = i/steps
            axis = (curve(mid, t+.005)-curve(mid, max(0., t-.005))).normalized()
            wing = curve(wings, t)
            width = wing.length
            wing = (wing-axis*axis.dot(wing)).normalized()
            normal = axis.cross(wing)
            roll = twist*sin(3.8*t)+.11*sin(5.*t+phase)
            outer = cos(roll)*wing+sin(roll)*normal
            ridge = axis.cross(outer)
            centre = curve(mid,t)+outer*(drift*sin(t*pi)**2)
            tone = mix(dye[1], dye[-1], t**.82)
            for j, s in enumerate(lanes):
                edge = abs(s)
                crease = .21*edge+.135*edge*edge+.046*s*sin(t*13.+phase)
                spread = s*(1.+.07*sin(10*t+phase+s))
                p = centre+width*(outer*spread-ridge*crease)
                self.westmost = min(self.westmost, p.x)
                vertices.append(tuple(p))
                value = (.73,.94,1.13,.87,.76)[j]*(1.+.065*sin(13*t+phase))
                wear = max(0., (t-.56)*2.) if dry else .13*edge*t
                colours.append(tuple(a*b*value for a,b in zip(tone,(1.+.56*wear,1.-.12*wear,1.-.18*wear))))
                cloth.append(((s+1.)*.5,t))
                if i and j:
                    k = len(vertices)-1
                    quads.append((k-6,k-1,k,k-5))
        tip = len(vertices)
        vertices.append(tuple(mid[-1]))
        colours.append(dye[-1])
        cloth.append((.5,1.))
        quads.extend((j,tip,j+1) for j in range(tip-5,tip-1))
        self.target.leaf_uv(vertices, quads, colours, cloth)
        if self.blades % 3 == 1:
            # Older sheaths curl into the gap between fans. Start within the
            # fixed socket and use the same root-to-tip wind coordinates.
            self.sheaths += 1
            arm = Vector((sin(phase)*.59, cos(phase), 0.)).normalized()
            across = Vector((-arm.y,arm.x,0.))
            length = rng.uniform(21., 43.)
            verts, fs, hues, tex = [], [], [], []
            for i in range(10):
                t = i/10.
                q = mid[0]+arm*(length*t*t)+Vector((0,0,length*(1.44*t-1.11*t**3)))
                for j in range(3):
                    p = q+across*((j-1)*1.35*(1.-t**3))
                    p.z -= .49*abs(j-1)
                    verts.append(tuple(p))
                    hues.append(tuple(c*(.27+.51*t)*(1.23 if j==1 else .78) for c in dye[-1]))
                    tex.append((.5*j,t))
                if i:
                    k = i*3
                    fs.extend(((k-3,k,k+1,k-2),(k-2,k+1,k+2,k-1)))
            verts.append(tuple(mid[0]+length*(arm+Vector((0,0,.33)))))
            fs.extend(((27,30,28),(28,30,29)))
            tex.append((.5,1.))
            hues.append(hues[-1])
            self.target.leaf_uv(verts, fs, hues, tex)

    def finish_bank(self):
        super().finish_bank()
        print('JC_PUXIAN_SOURCE', self.blades, self.heads, self.sheaths, self.westmost, flush=True)
        assert 60 <= self.blades <= 96 and self.heads > 0 and self.westmost > -3170.


if __name__ == '__main__':
    tag = sys.argv[sys.argv.index('--')+1]
    assert tag.isascii() and tag.isalnum()
    output = root/'Saved/Puxian'/tag/'source'
    output.mkdir(parents=True, exist_ok=False)
    yihe.generate('Puxian', output, WestRush, bank_only=True)

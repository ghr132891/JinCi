"""Stonework of the submerged sanctuary. Local -Y faces the aisle, units cm.

The plain foot of a Shengmu Hall column suggests the bearing plate, lip
and inverted bowl. The tall dado and staggered joints fit the game's banks.
"""
from math import cos, sin, tau
from pilgrim_shapes import colour, joint, solid, value


STONE = 'Skin'
joint_dark, undercut, damp, ash, grey, buff, chalk = map(
    colour, '454844 656863 797E75 93928B 9C9C94 ABA9A1 C1BEB1'.split())


def _finish(rows, profile, bottom, top, gain=1.):
    """Mild weathering across courses. Carry the stone colour onto the caps."""
    count = len(rows[0])

    def paint(face):
        i, j = divmod(face, count)
        if i == len(rows)-1:
            return value(top if j else bottom, gain)
        tone = profile[i][-1]

        def pigment(x,y,z):
            stratum = sin(.086*x + .13*y + .156*z)
            stain = cos(.174*x - .035*y + .042*z)
            return value(tone, gain*(.992 + .068*stratum + .041*stain))
        return pigment

    solid(rows, paint, STONE)


def _plate():
    # A clipped square fits the 60 cm radial limit at all four corners.
    # The fine bed joint is recessed under the turned part of the foot.
    corners = ((-26.,-54.), (26.,-54.), (54.,-26.), (54.,26.),
               (26.,54.), (-26.,54.), (-54.,26.), (-54.,-26.))
    profile = ((-1.,.948,undercut), (.9,.98,damp), (2.6,1.,ash),
               (7.,1.,grey), (8.4,.969,undercut), (9.1,.962,ash),
               (11.,.982,grey), (23.6,.982,buff), (26.4,1.,buff),
               (28.6,1.,chalk), (30.6,.966,damp), (31.4,.953,undercut))
    rows = []
    for z,k,_ in profile:
        row = []
        for j,(x,y) in enumerate(corners):
            chip = {1:1.1, 4:.84, 7:.34}.get(j,0.) if 23.<z<30. else 0.
            row.append((x*(k-.008*chip),y*(k-.026*chip),z-.59*chip))
        rows.append(row)
    _finish(rows, profile, joint_dark, ash)


def _bowl():
    # Rising section. The lip catches a narrow streak of light. A receding
    # band above it separates the lip from the broad, uncarved dome.
    profile = ((31.,48.3,joint_dark), (32.1,48.3,undercut),
               (33.1,50.2,ash), (33.9,53.7,ash), (35.1,55.1,grey),
               (36.7,55.8,buff), (38.3,55.9,buff), (40.3,55.4,buff),
               (41.8,54.3,chalk), (43.,52.3,buff), (43.6,50.,damp),
               (44.3,49.5,undercut), (45.2,49.7,ash), (46.2,53.3,ash),
               (47.5,57.2,grey), (49.4,59.1,grey), (52.1,59.8,grey),
               (55.,59.6,grey), (58.5,58.7,grey), (61.7,57.1,grey),
               (64.5,54.8,buff), (66.5,52.1,buff), (68.,48.9,buff),
               (69.5,47.5,grey), (71.2,47.5,ash), (72.,47.,damp))
    rows = []
    for z,r,_ in profile:
        row = []
        for j in range(48):
            a = tau*j/48
            wear = .16*(1.+sin(a*7+.15*z))+.06*(1.+sin(a*19-.22*z))
            # Lost flecks along the moulding taper out on the dome.
            chip = {31:.48,32:1.45,33:.28,43:.72,6:.53}.get(j,0.)
            wear += chip*max(0.,1.-abs(z-40.)/6.)
            rad = r-wear if 32.<z<69. else r
            row.append((rad*cos(a),rad*sin(a),z))
        rows.append(row)
    _finish(rows, profile, undercut, damp)


def _block(left, right, profile, phase=0, gain=1.):
    # Each row gives the stone's height, projection towards the aisle and
    # setback at the joints. The arrises roll off into dark bedding mortar.
    rows = []
    for z,front,inset,_ in profile:
        a, b = left+inset, right-inset
        loss = .51+.47*sin(phase+z*.17)
        edge = -front+.23*cos(.36*z+phase)
        rows.append([(a,edge+1.1+loss),(a+1.2+loss,edge+.32*loss),
                     (b-1.5,edge),(b,edge+1.2),(b,70.-inset),
                     (b-1.6,72.-inset),(a+1.5,72.-inset),(a,70.-inset)])
        rows[-1] = [(x,y,z) for x,y in rows[-1]]
    _finish(rows, profile, undercut, grey, gain)


def _dado():
    # One dark backing carries both courses. Set the backing's upper face
    # just below the coping so only a thin, dark line shows in the joints.
    solid([[(-170.,-61.,z),(170.,-61.,z),(170.,73.,z),(-170.,73.,z)]
           for z in (-2.,64.2)],lambda _:joint_dark,STONE)
    toe = ((-1.6,69.,1.4,undercut),(1.4,72.5,.28,damp),
           (6.5,72.5,.28,ash),(8.3,71.7,.46,buff),
           (10.,68.3,1.1,damp),(10.8,66.8,1.3,undercut))
    _block(-170.,170.,toe)
    for line, ends in enumerate(((-170.,-86.,60.,170.),(-170.,-36.,97.,170.))):
        z = 11.+line*19.
        for i,(a,b) in enumerate(zip(ends,ends[1:])):
            phase = line*4.+i*1.32
            d = 68.6+.58*sin(phase)
            profile = ((z,d-1.6,1.28,undercut),(z+1.5,d,.33,ash),
                       (z+16.8,d,.33,buff),(z+18.7,d-1.7,1.43,damp))
            _block(a,b,profile,phase,.96+.084*cos(phase))
    cap = ((49.,66.9,1.,joint_dark),(50.,68.6,.5,undercut),
           (51.7,71.5,.4,ash),(53.,71.5,.4,buff),
           (54.,69.,.6,undercut),(55.3,69.,.6,damp),
           (56.6,72.7,.3,grey),(62.8,72.7,.3,chalk),
           (65.,70.7,1.8,buff))
    _block(-170.,170.,cap)


def build():
    joint('QiguangBase',(0,0,0))
    _plate()
    _bowl()
    joint('QiguangDado',(0,0,0))
    _dado()

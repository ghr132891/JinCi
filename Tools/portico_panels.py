"""Six lower screen bays, in court centimetres. The original bars remain exposed."""
from math import cos, sin, tau


def build(g):
    def relief(y, z, contour, profile, material, *, hollow=False):
        # Successive contours run from the back of the board towards -X.
        # Give each sloping cut its own pigment, including the dark undercuts.
        n = len(contour)
        verts, faces, colors = [], [], []
        for x, w, h, color in profile:
            offset = len(verts)
            verts.extend((x, y+w*u, z+h*v) for u, v in contour)
            if offset:
                for i in range(n):
                    a, b = offset+i, offset+(i+1) % n
                    faces.append((a-n, a, b, b-n))
                    colors.append(color)
        if hollow:
            for i in range(n):
                j = (i+1) % n
                faces.append((offset+i, i, j, offset+j))
                colors.append(profile[0][-1])
        else:
            faces.extend((tuple(range(n)), tuple(reversed(range(offset, offset+n)))))
            colors.extend((profile[0][-1], profile[-1][-1]))
        g.add(verts, faces, colors.__getitem__, material)

    corners = ((-.86, -1), (.86, -1), (1, -.82), (1, .82),
               (.86, 1), (-.86, 1), (-1, .82), (-1, -.82))
    # Two rings of mineral-painted petals around a chased bronze stud.
    angles = [tau*i/48 for i in range(48)]
    flower = [((1+.135*cos(8*a))*cos(a), (1+.135*cos(8*a))*sin(a)) for a in angles]

    def panel(y, tone):
        relief(y, 287, corners, [
            (3588, 90, 69, '4B231D'), (3577, 90, 69, '633024'),
            (3573, 86, 65, '9E472D'), (3572, 79, 58, '853621'),
            (3576, 74, 53, '58251A'), (3577, 72, 51, tone)], 'Wood')
        relief(y, 287, corners, [
            (3578, 84, 63, '5C3120'), (3571, 84, 63, '684730'),
            (3570, 82, 61, 'C99957'), (3571, 80, 59, 'A77239'),
            (3574, 78, 57, '432221'), (3576, 76, 55, '77321F')], 'Paint', hollow=True)
        relief(y, 287, flower, [
            (3578, 32, 32, '5D261F'), (3571, 32, 32, '602920'),
            (3568, 29, 29, 'B67943'), (3570, 26, 26, 'C39556'),
            (3571, 24, 24, '243F3E'), (3566, 21, 21, '417468'),
            (3564, 12, 12, '568577'), (3568, 10, 10, '23484B')], 'Paint')
        g.ell((3568, y, 287), (9, 9, 9), 'C99350', 'Metal', 12, 5)
        # Mirrored scrolls turn back on themselves below the blossom.
        for side in (-1, 1):
            def stroke(points, widths, pigment):
                g.tube([(3574, y+side*u, 287+v) for u, v in points],
                       widths, pigment, 'Paint', 5)
            stroke([(0,-41), (17,-40), (32,-35), (46,-27), (56,-15), (61,-3),
                    (61,7), (57,14), (50,17), (44,15), (41,10), (42,5), (47,3)],
                   [1.6,2.2,2.7,3.2,3,3,2.8,2.5,2.4,2.2,2,1.7,1.2], 'BF894D')
            stroke([(57,14), (54,23), (46,30), (32,35), (15,37), (6,41)],
                   [1.4,2.8,4.3,3.9,2.4,.65], '628778')

    def foot(y, width):
        # The limestone course returns at every joint. Each shared edge in
        # the XZ section continues along the whole length of one dressed block.
        section = [(3609,148,'534E43'), (3561,148,'554F44'), (3557,155,'746F61'),
                   (3557,163,'867F71'), (3561,167,'AEA68F'), (3566,169,'938D7A'),
                   (3572,176,'827E6D'), (3572,185,'706E60'), (3565,191,'5E5C50'),
                   (3559,193,'777366'), (3557,197,'918B7B'), (3557,204,'A49F8B'),
                   (3560,207,'B8B295'), (3609,207,'9F9986')]
        n = len(section)
        verts = [(x, y+s*width/2, z) for s in (-1, 1) for x, z, _ in section]
        faces = [(i, (i+1)%n, (i+1)%n+n, i+n) for i in range(n)]
        faces.extend((tuple(reversed(range(n))), tuple(range(n, 2*n))))
        colors = [c for _, _, c in section]+['706E60']*2
        g.add(verts, faces, colors.__getitem__, 'Stone')

    for side in (-1, 1):
        for bay, tone in enumerate(('863926', '7B3424', '803B29')):
            y = side*(582+475*bay)
            for hand in (-1, 1):
                cy = y+hand*118.56
                foot(cy, 226 if bay == 0 and hand == -side else 235)
                panel(cy, tone)
            # Sills sit behind the applied panel mouldings. The upper pair
            # accent the existing transoms without filling the vertical lights.
            for z, depth, height, x, c, m in [
                    (214, 38, 16, 3575, '60271D', 'Wood'),
                    (221, 39, 4, 3573, 'A16C39', 'Paint'),
                    (363, 38, 18, 3576, '773324', 'Wood'),
                    (373, 44, 6, 3574, 'AB5934', 'Wood'),
                    (385, 32, 14, 3574, '345952', 'Paint'),
                    (393, 36, 4, 3574, 'C09151', 'Paint'),
                    (695, 32, 15, 3574, '304F4D', 'Paint'),
                    (703, 36, 4, 3574, 'B98647', 'Paint'),
                    (781, 38, 29, 3572, '652C21', 'Wood')]:
                g.box((x, y, z), (depth, 440, height), c, m, 1.3)
            g.box((3577, y, 288), (34, 28, 139), '67291D', 'Wood', 2)
            for hand in (-1, 1):
                g.box((3564, y+hand*10, 289), (12, 3.5, 132), 'A8663B', 'Paint')
        # Stiles at the four seams of each bank, capped by painted shoes.
        for j in (372, 819, 1294, 1748):
            y = side*j
            g.box((3571, y, 502), (43, 38, 592), '6B3026', 'Wood', 2.4)
            for hand in (-1, 1):
                g.box((3550, y+hand*15, 497), (5, 3, 548), 'A46339', 'Paint')
            for z in (225, 382, 694, 775):
                g.box((3566, y, z), (45, 43, 28), '2A4A49', 'Paint', 1.4)
                for edge in (-11, 11):
                    g.box((3565, y, z+edge), (46, 43.5, 3), 'BE8945', 'Paint')
                g.ell((3544, y, z), (5, 7, 7), 'BA884B', 'Metal', 8, 3)

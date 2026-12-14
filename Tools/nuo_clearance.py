"""Read-only BVH check for the six Nuo elbow offerings and the Qiansi neck silk.

Blender -b Saved/Nuo/mesh/Nuo.blend --python-exit-code 1 -P Tools/nuo_clearance.py

For the new model supply Art/JinCi_Qiansi.blend and append -- --qiansi. For Xianyin use -- --xianyin.
Tests the authored assembly and samples the UE fan, grips, nod and swing
in body space (the .blend mirrors UE Y). The Arm and Digit tables come from
the game. Keep the analytic motion below in sync with MulingPose.h,
TheatrePose.h and RafterGallery.cpp. Gesture and collapse are sampled inputs,
not a replay of the encounter's smoothing or physics. Surface intersections
between frames and complete containment can escape a BVH overlap test.

The neck silk excludes the first 10 cm of its chain.
Only the other cloth, bells and fittings below local Z -24 cm are probes. Exclude
their own suspension, dew effects, environment, separate weight and intentional
elbow contacts. The authored pin instances include any mounting struts.
"""
import json
import sys
from collections import Counter
from math import cos, radians, sin
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

SOURCE = Path(__file__).resolve().parents[1]/'Source/JinCi'


def table(filename, declaration):
    source = (SOURCE/filename).read_text()
    rows = source.split(declaration)[1].split(';')[0].strip()
    return json.loads(rows.replace('{','[').replace('}',']'))


ARMS = table('MulingPose.h', 'constexpr Arm Arms[]=')
DIGITS = table('TheatrePose.h', 'constexpr Digit Digits[]=')
assert len(ARMS) == 6 and len(DIGITS) == 5
NEW = '--qiansi' in sys.argv or '--xianyin' in sys.argv
PREFIX = 'SM_Xianyin' if '--xianyin' in sys.argv else 'SM_Qiansi' if NEW else 'SM_Nuo'
WIDTHS = (1.05, 1., 1.09, 1., .86, .89)
FAN = table('TheatrePose.h','constexpr double NuoFan[]=')
SCALES = table('TheatrePose.h','constexpr double NuoScale[]=')
OFFSETS = table('TheatrePose.h','constexpr Point NuoHang[]=')
SOCKETS = table('TheatrePose.h','constexpr double NuoSocket[]=')


if NEW:
    OFFSETS = table('TheatrePose.h','constexpr Point QiansiHang[]=')
    WIDTHS = table('TheatrePose.h','constexpr double QiansiWidth[]=')
    FAN = table('TheatrePose.h','constexpr double QiansiFan[]=')
    SCALES = table('TheatrePose.h','constexpr Point QiansiScale[]=')
    EYE = table('TheatrePose.h','constexpr Point QiansiThroat')


def mirrored(point, side):
    x,y,z = point
    return Vector((x,-side*y,z))


def rot(axis, degrees):
    return Matrix.Rotation(radians(degrees), 3, axis)


def orientation(pitch, yaw, roll):
    return rot('Z',-yaw) @ rot('Y',-pitch) @ rot('X',roll)


def frame(direction, right=None, forward=(1,0,0)):
    z = direction.normalized()
    if right is None:
        y = z.cross(Vector(forward)).normalized()
        return Matrix([y.cross(z),y,z]).transposed()
    x = right.cross(z).normalized()
    return Matrix([x,z.cross(x),z]).transposed()


def pose(origin, axes, size):
    return Matrix.Translation(origin) @ (axes @ Matrix.Diagonal(Vector(size))).to_4x4()


def ease(x):
    x = min(1., max(0.,x))
    return x*x*(3-2*x)


def rail(i,t):
    phase = (t/6+i*.25)%1
    p = (phase%.5)*4
    slide = ease((p-.26)/.48)
    lift = ease((p-.11)/.23)-ease((p-.66)/.23)
    opening = ease(p/.21)-ease((p-.79)/.21)
    return 57+(1 if phase<.5 else -1)*(slide*112-56), 19*opening, 59*lift, 1-opening


def solve_arm(p,a,w,target):
    delta = target-p
    axis = delta.normalized()
    u,v = (a-p).length,(a-w).length
    reach = min(u+v-.01, max(abs(u-v)+.01,delta.length))
    along = (u*u-v*v+reach*reach)/(2*reach)
    pole = Vector((-1.,0,.25))
    pole = (pole-pole.dot(axis)*axis).normalized()
    return p+along*axis+max(0.,u*u-along*along)**.5*pole, p+reach*axis


def fingers(poses, palm, side, j, t, gesture, hold, after):
    right = palm.to_3x3().col[1].normalized()
    for finger,(root,lengths,splay,radius) in enumerate(DIGITS):
        top = palm @ mirrored(root,side)
        wave = sin(t*2.65+.54*finger+j+side)
        rest = (.32+.16*wave)*(1-gesture) if j else hold
        curl = rest+(1-rest)*after
        for h,length in enumerate(lengths):
            spread = radians(splay*(1-.8*curl)*(.45 if h==2 else 1))
            if finger==4:
                start = (44,32,24)[h] if j else 124+12*h
                stop = (83,83,46)[h]
            else:
                start = (5,17,35)[h]
                stop = (18,93,157)[h]-(8 if finger==3 else 0)
            angle = radians(start+curl*(stop-start))
            bone = length*mirrored((sin(angle)*cos(spread),sin(spread),cos(angle)*cos(spread)),side)
            delta = palm.to_3x3() @ bone
            r = radius*WIDTHS[j]*(1.,.83,.65)[h]
            name = 'Nail' if h==2 else 'Pin'
            poses[name,(side,j,finger,h)] = pose(top,frame(delta,right),(r,r,delta.length*.1))
            top += delta


def sample(t, gesture, elapsed):
    """t is the arm clock. The clock freezes at the onset of the fall."""
    depth = 65*elapsed+490*elapsed*elapsed
    after = ease((depth-130)/305)
    release = ease((elapsed-.14)/.28)
    yaw = 180+2.2*sin(.94*(t+elapsed))
    rock = 4*sin(1.22*t)
    excess = max(0.,rock+7.4+2.6*gesture-11.5)
    lean = (1-after)*(7.4+2.6*gesture-excess**2/(.5+excess)) if NEW else 0
    inverse = orientation(-8*after,yaw+22*after,lean+rock+14*after).transposed()
    turn, cant = (14-8*gesture,-18+5*gesture) if NEW else (10,-13)
    nod = orientation(-19-7*gesture-12*after+3*sin(1.31*t),turn+11*sin(.82*t),cant+4*cos(1.26*t))
    poses = {('Mask',0):pose(Vector((98,0,190))+nod@Vector((21,0,-14)),nod,(.91,)*3)}
    if NEW:
        sway = inverse @ orientation(2+3*sin(t*1.74-.5)-8*after, yaw+12+19*sin(t*1.03)+22*after,
                                     -6+(5+4*gesture)*sin(t*1.48+.3)+14*after)
        poses['Silk',0] = pose(mirrored(EYE,1),sway,(1,1,1))
    steps = (rail(0,t),rail(1,t))
    travel = (steps[0][0]+steps[1][0])*.5-57
    for i,side in enumerate((1,-1)):
        x,inward,down,hold = steps[i]
        target = inverse @ Vector((x-travel,side*(195-inward-release*13)+11*sin(.77*t),
                                    476-8*sin(1.74*t)-down-release*47))
        for j,row in enumerate(ARMS):
            p,a,w,reach = [mirrored(point,side) for point in row]
            k = WIDTHS[j]
            if j:
                phase = t*1.87+.73*j+side*.49
                sway,ripple = sin(phase),sin(phase*1.5+.8)
                lift = 3 if j==1 else 12 if j==5 else 8
                lilt = (1-after)*(side*(-12 if j==1 else 8 if j==2 else -6)+FAN[j])
                shoulder = (sway*3.7+lift*gesture)*(1-after)-(14+j*2)*after+lilt
                forearm = (ripple*5.4+gesture*(13-j))*(1-after)-(29-j)*after+lilt*1.31
                flex = (ripple*8.7-13*gesture)*(1-after)-24*after+lilt
                twist = (sway*12+9*gesture)*(1-after)+26*after
                elbow = p+rot('X',-side*shoulder)@(a-p)
                wrist = elbow+rot('X',-side*forearm)@(w-a)
                if NEW:
                    twist += (1-after)*(37 if j==5 else -23 if j==2 else 14)
                palm = frame(rot('X',-side*flex)@reach) @ rot('Z',-side*twist)
            else:
                elbow,wrist = solve_arm(p,a,w,target)
                if NEW and not elapsed:
                    assert (wrist-target).length<.001, ('wrist clamped',i,t,gesture)
                palm = inverse @ orientation(after*66,-90*side,after*23*side)
            for n,(start,end) in enumerate(((p,elbow),(elbow,wrist))):
                delta = end-start
                poses['Link',(side,j,n)] = pose(start,frame(delta),(k,k,delta.length*.01))
            hand = pose(wrist,palm,(k,)*3)
            poses['Hand' if side>0 else 'Left',j] = hand
            fingers(poses,hand,side,j,t,gesture,hold*(1-release),after)
            if j%2:
                phase = t*2.34+side*1.17+.62*j
                turn = side*7*sin(1.7*t+.73*j)
                swing = inverse @ orientation(3*cos(phase)-8*after,
                    yaw+side*17+9*sin(phase)+turn+22*after,
                    (4+3*gesture)*sin(phase)+14*after)
                anchor = elbow+mirrored(OFFSETS[j//2],side)
                start = elbow.lerp(wrist,SOCKETS[j//2])
                stem = anchor-start
                poses['Pin',(side,j,'support')] = pose(start,frame(stem,forward=(0,0,1)),
                                                      (2.84,2.84,stem.length*.1))
                size = SCALES[3*i+j//2] if NEW else (SCALES[j//2],)*3
                poses['Votive',(side,j)] = pose(anchor,swing,size)
    return poses


def meshes():
    rest,geometry = {},{}
    for obj in bpy.context.scene.objects:
        if obj.type!='MESH' or not obj.name.startswith(PREFIX):
            continue
        name = obj.name.split('.')[0][len(PREFIX):]
        if name not in ('Votive','Link','Hand','Left','Pin','Nail','Mask','Silk'):
            continue
        rest[name,obj.name] = obj.matrix_world.copy()
        if name in geometry:
            continue
        points = [v.co.copy() for v in obj.data.vertices]
        faces = [tuple(p.vertices) for p in obj.data.polygons]
        if name=='Votive':
            faces = [f for f in faces if all(points[n].z < -24 for n in f)]
        if name=='Silk':
            faces = [f for f in faces if all(points[n].z < -10 for n in f)]
        corners = [Vector(p) for p in obj.bound_box]
        geometry[name] = (points,faces,corners)
    counts = Counter(name for name,_ in rest)
    assert counts['Votive']==6 and counts['Link']==24 and counts['Mask']==1, counts
    assert counts['Hand']==counts['Left']==6 and counts['Pin']==126 and counts['Nail']==60, counts
    assert counts['Silk']==int(NEW)
    print(PREFIX, 'BVH geometry',dict(counts),'probe faces',len(geometry['Votive'][1]),flush=True)
    return rest,geometry


def overlaps(poses, geometry):
    boxes,trees = {},{}
    for key,transform in poses.items():
        corners = [transform@v for v in geometry[key[0]][2]]
        boxes[key] = tuple((min(x),max(x)) for x in zip(*corners))

    def tree(key):
        if key not in trees:
            points,faces,_ = geometry[key[0]]
            trees[key] = BVHTree.FromPolygons([poses[key]@v for v in points],faces)
        return trees[key]

    visited = set()
    for probe in poses:
        if probe[0] not in ('Votive','Silk'):
            continue
        visited.add(probe)
        for target in poses:
            if target in visited:
                continue
            if any(a>d or c>b for (a,b),(c,d) in zip(boxes[probe],boxes[target])):
                continue
            hits = tree(probe).overlap(tree(target))
            if hits:
                points,faces,_ = geometry[probe[0]]
                z = [points[n].z for i,_ in hits for n in faces[i]]
                yield probe,target,len(hits),(round(min(z),1),round(max(z),1))


def main():
    rest,geometry = meshes()
    failures = 0
    for label,poses in (
            ('rest',[(0.,0.,0.,rest)]),
            ('active',((i*.321,g,0.,None) for i in range(96) for g in (0.,.5,1.))),
            ('fall',((i*.719,g,sec,None) for i in range(12) for g in (0.,1.)
                     for sec in (.15,.32,.45,.50,.55,.60,.65,.70,.75,.80,.85,.90,1.05,1.19)))):
        tested = failed = 0
        for t,gesture,elapsed,assembly in poses:
            tested += 1
            hits = list(overlaps(assembly or sample(t,gesture,elapsed),geometry))
            if hits:
                failed += 1
                if failed <= 8:
                    print(PREFIX, 'BVH overlap',label,t,gesture,elapsed,hits,flush=True)
        failures += failed
        print(PREFIX, 'BVH',label,'poses',tested,'intersecting',failed,flush=True)
    if failures:
        raise RuntimeError(f'{failures} poses have intersecting surfaces')


if __name__=='__main__':
    main()

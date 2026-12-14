"""Editable sanctuary fittings. Bake once with Blender -b --factory-startup
--python-exit-code 1 -P Tools/portico.py -- --publish. Omit --publish to study.
All dimensions are in court centimetres. The old map supplies two pivots.
"""
from math import cos,sin,pi,tau
from pathlib import Path
import sys
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
import pilgrim_shapes as geo
from yuzhao import Stonework
import portico_panels,portico_treads,portico_lotus
import portico_screen

bronze='BE8C4B'
gilt='E3B56C'
blue='275456'
jade='4E8371'
oxide='8D3725'


def sill(g):
    # The frame is fixed to the hall. Keep the floor, passage and jambs clear.
    for s in (-1,1):
        y=353*s
        g.box((3529,y,448),(92,38,592),'572C21','Wood',3)
        for v in (-12,12):
            g.box((3483,y+v,446),(6,3,536),'AD6938','Paint')
        for z in (198,657,728):
            g.box((3513,y,z),(74,44,54),blue,'Paint',2.5)
            for v in (-23,23):
                g.box((3513,y,z+v),(76,45,3.6),bronze,'Metal')
            g.ell((3473,y,z),(6,12,12),gilt,'Metal',10,5)
        g.box((3532,y,166),(110,50,24),'978E74','Stone',3)
        # Curving wooden spandrel. Recess the ends into the frame.
        for x,d,c in ((3493,16,'633020'),(3486,6,'B3874D')):
            path=[(x,s*u,z) for u,z in ((341,559),(329,589),(322,616),(304,643),
                                        (281,661),(257,666),(239,682),(195,705),(130,716))]
            g.tube(path,d,c,'Wood' if d>10 else 'Paint',8)
    g.box((3530,0,734),(76,707,63),'662C1E','Wood',3.5)
    g.box((3493,0,736),(13,662,40),blue,'Paint',1)
    for z in (709,762):
        g.box((3490,0,z),(24,681,8),'C38649','Paint',1.5)
    for y in (-258,-174,174,258):
        g.box((3472,y,735),(51,36,39),'793521','Wood',4)
        g.ell((3447,y,735),(7,14,14),bronze,'Metal',12,4)
        g.ell((3442,y,735),(4,9,9),jade,'Paint',12,4)
    for k in range(-3,4):
        for s in (-1,1):
            g.tube([(3483,k*44-22,736),(3483,k*44,736+s*15),(3483,k*44+22,736)],2,gilt,'Paint',5)
        g.ell((3483,k*44,736),(3,7,7),jade,'Paint',8,4)


def pulls(g):
    # Bosses and door rings already belong to the animated visibility group.
    # Relief faces grow around the old pivots, leaving the ring openings free.
    for side in (-1,1):
        y=side*68
        for yy in (10,318):
            g.box((3520,side*yy,453),(24,15,543),'6B291A','Wood',2)
            g.box((3507,side*yy,453),(5,3.8,527),'AB683B','Paint')
        for z in (171,260,653):
            g.box((3504,169*side,z),(9,334,19),'773D2B','Wood',1.75)
            for dz in (-8,8):
                g.box((3498,169*side,z+dz),(4,334,3),bronze,'Metal')
            for j in range(5):
                g.ell((3498,side*(22+73*j),z),(4,5,5),gilt,'Metal',8,4)
        for z in (205,621):
            g.box((3520,285*side,z),(21,70,30),'423729','Metal',3)
            g.box((3508,286*side,z),(5,66,16),'8E6535','Metal',1)
        for x,r,w,c in ((3521,45,6,'684425'),(3513,42,3.8,bronze),(3510,39,2,jade)):
            g.tube([(x,y+r*cos(a*pi/24),431+r*sin(a*pi/24)) for a in range(49)],w,c,'Metal',6)
        for k in range(16):
            a=tau*k/16
            g.ell((3512,y+48*cos(a),431+48*sin(a)),(6,4.5,4.5),bronze,'Metal',8,4)
        for s in (-1,1):
            def p(x,u,z):
                return (x,y+s*u,z)
            g.ell(p(3483,15,437),(12,12,11),'523624','Metal',12,5)
            g.ell(p(3472,14,438),(4.2,7,6.1),gilt,'Metal',10,5)
            g.ell(p(3468,14,438),(1.9,3.6,4.1),blue,'Paint',8,4)
            for i in range(2):
                g.tube([p(3473,1,442+i*7),p(3470,11,450+i*6),p(3474,24,451+i*5),
                        p(3486,33,457+i*6),p(3497,38,470+i*4)],[3,4.7,5.2,3.6,1],bronze if i else gilt,'Metal',8)
            g.tube([p(3480,18,426),p(3476,27,431),p(3484,34,440),p(3490,34,429),
                    p(3487,22,419),p(3490,18,409),p(3497,25,405)],[4,5,4,4.7,4,3,1.4],bronze,'Metal',7)
            g.tube([p(3467,5,420),p(3465,11,425),p(3463,18,423),p(3468,20,414),
                    p(3475,23,410)],[4,6,4.6,2.9,.8],gilt,'Metal',7)
        g.ell((3469,y,427),(9,13,8),bronze,'Metal',14,6)
        for i in (-1,1):
            g.ell((3461,y+5*i,425),(1.6,3,2),'392C22','Metal',8,4)


def main():
    out=geo.root/'Saved/Portico/mesh'
    out.mkdir(exist_ok=True,parents=True)
    master=geo.root/'Art/JinCi_Portico.blend' if '--publish' in sys.argv else out/'study.blend'
    if '--publish' in sys.argv and master.exists():
        raise FileExistsError(master)
    for label,source in [('Stone','Silk'),('Wood','Silk'),('Paint','Lacquer'),('Metal','Bronze'),('Jade','Lacquer')]:
        mat=geo.slots[source].copy()
        mat.name=label
        geo.slots[label]=mat
    g=Stonework()
    for part,build in [('Panels',portico_panels.build),('Treads',portico_treads.build),('Sill',sill),
                       ('Pulls',pulls),('Screen',portico_screen.build),('Lotus',portico_lotus.build)]:
        geo.joint('Portico'+part,(3590,0,461) if part=='Pulls' else (4510,0,150))
        build(g)
    manifest,objects=geo.export_meshes('SM_',out,sharp_angle=.74)
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.overlay.show_floor=False
            area.spaces.active.shading.color_type='VERTEX'
            area.spaces.active.region_3d.view_location=(4140,0,390)
            area.spaces.active.region_3d.view_distance=2260
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True)
    print('PORTICO',sum(m['triangles'] for m in manifest.values()),master)


if __name__=='__main__':
    main()

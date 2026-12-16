"""One of four return stairs. Local +Y ascends, Z is relative to the bridge."""
import sys
from math import pi,cos,sin
from pathlib import Path
from random import Random
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
import pilgrim_shapes as geo
from yuzhao import Stonework

rng=Random(8094)
stone=Stonework()
geo.slots['Stone']=geo.slots['Silk'].copy()
geo.slots['Stone'].name='Stone'


def tread(a,b,y,z):
    # Round the exposed lip and chip one short length of each block.
    color=geo.colour(rng.choice(('E3DCCA','D7D2C2','DED8CB','CBC8BC','DCD7C6')))
    x=rng.uniform(a+17,b-17)
    loss=rng.uniform(.6,3.7)
    def ring(h,r,chip):
        left,right=a+r,b-r
        front=y-2.6+r
        return [(u,v,z+h) for u,v in (
            (left,front+2),(left+2,front),(x-7,front),(x-1,front+chip*loss),
            (x+5,front+.32*chip*loss),(right-2,front),(right,front+2),
            (right,y+59.8-r),(left,y+59.8-r))]
    def tint(face):
        # Thicker dark joints beneath the stone nosing, pale rubbed bevels.
        return geo.value(color,(.60,.83,1.13)[face//9] if face<27 else (.53 if face==27 else 1.))
    geo.solid([ring(-12,1.6,0),ring(-10,0,0),ring(-3,0,.32),ring(0,2.3,1)],tint,'Stone')


def medallion(x,y,z):
    # Low eight-petal relief at the ends of every fifth riser.
    stone.col(x,y,z,z+.53,12.2,'666E63','Stone',16)
    for k in range(8):
        t=k*pi/4
        def pt(r,w,h):
            return (x+cos(t)*r-sin(t)*w,y+sin(t)*r+cos(t)*w,z+h)
        stone.add([pt(1,0,.47),pt(6,-2.3,.49),pt(11,0,.54),pt(6,2.3,.49),pt(6,0,1.42)],
                  [(i,(i+1)%4,4) for i in range(4)],'DBD0AF','Stone')
    stone.col(x,y,z+.48,z+1.5,2.8,'B2A37B','Stone',8)


def flight(name='BaijieFlight',*,fillets=True):
    geo.joint(name,(0,0,0))
    for i in range(25):
        y,z=60*i,28*i-672
        # The original 470 x 60 x 70 cm collision cube stays in the level.
        stone.box((0,y+30,z-41),(468,59.7,58),'978F80','Stone',1.25)
        cuts=[-200,-70,70,200] if i%2==0 else [-200,-118,5,123,200]
        for a,b in zip(cuts,cuts[1:]):
            tread(a+.37,b-.37,y,z)
        for side in (-1,1):
            x=217.5*side
            step=i%5==0
            stone.box((x,y+28.8,z-8.1),(34.3,61.4,20.2),'B6AF99','Stone',1.76)
            stone.box((x,y+27,z+2.4),(34.8,59,4.6),'E1D7C3' if step else 'CEC7B6','Stone',1.15)
            if step:medallion(x,y+22,z+4.65)
            if not fillets: continue
            # A narrow recessed-looking fillet returns along the cheeks.
            stone.box((side*234.5,y+30,z-21),(3,57,4),'676F64','Stone',.54)
            stone.box((side*233.8,y+30,z-61),(4,57,7),'AAA48F','Stone',.93)


if __name__=='__main__':
    out=geo.root/'Saved/Baijie/mesh'
    out.mkdir(parents=True,exist_ok=True)
    master=geo.root/'Art/JinCi_Baijie.blend' if '--publish' in sys.argv else out/'study.blend'
    if '--publish' in sys.argv and master.exists():
        raise FileExistsError(master)
    flight()
    manifest,objects=geo.export_meshes('SM_',out,sharp_angle=.78)
    assert manifest['SM_BaijieFlight']['slots']==['Stone']
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.shading.color_type='VERTEX'
            area.spaces.active.region_3d.view_location=(0,-750,-340)
            area.spaces.active.region_3d.view_distance=1540
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True)

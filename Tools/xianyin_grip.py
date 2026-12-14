"""Check Xianyin palms and finger surfaces against the bare part of each elm rail.

Blender -b Art/JinCi_Xianyin.blend --python-exit-code 1 -P Tools/xianyin_grip.py -- --xianyin
The central 300 cm of the shaft lie inside a 12 cm cylinder. Project triangles
onto its normal plane. Distance to a triangle is zero inside the projection or
the minimum distance to one of its three edges. This is a conservative test of
clearance, not a simulation of pressure or a continuous swept intersection.
"""
import re
import sys
from pathlib import Path
import bpy
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from nuo_clearance import PREFIX, SOURCE, WIDTHS, Vector, pose, orientation, fingers, rail

assert PREFIX=='SM_Xianyin'
source=(SOURCE/'TheatrePose.h').read_text()
Y,Z,R=(float(re.search(r'Rail'+k+r'=([\d.]+)',source)[1]) for k in ['Y','Z','Radius'])
assert (Y,Z,R)==(214.,459.,12.)
points={}
faces={}
for name in ('Hand','Left','Pin','Nail'):
    mesh=bpy.data.objects[PREFIX+name].data
    mesh.calc_loop_triangles()
    points[name]=np.array([(*v.co,1.) for v in mesh.vertices])
    faces[name]=np.array([tuple(f.vertices) for f in mesh.loop_triangles])

def separation(name,transform):
    xyz=points[name] @ np.asarray(transform)[:3].T
    assert abs(xyz[:,0]-57.).max()<150., 'Outside unbound centre of rail'
    a=xyz[faces[name],1:]
    b=np.roll(a,-1,axis=1)
    cross=a[:,:,0]*b[:,:,1]-a[:,:,1]*b[:,:,0]
    if np.any(np.all(cross>0,axis=1)|np.all(cross<0,axis=1)):
        return -R
    d=b-a
    dot=lambda v,w: np.einsum('ijk,ijk->ij',v,w)
    t=np.clip(-dot(a,d)/np.maximum(dot(d,d),1e-16),0.,1.)
    nearest=a+t[:,:,None]*d
    return dot(nearest,nearest).min()**.5-R

def measure(side,t):
    x,inward,down,hold=rail(int(side<0),t)
    origin=Vector((x,side*(195-inward-Y),423-down-Z))
    palm=pose(origin,orientation(0,-90*side,0),(WIDTHS[0],)*3)
    transforms={}
    fingers(transforms,palm,side,0,t,0.,hold,0.)
    gaps=[separation('Hand' if side==1 else 'Left',palm)]+[float('inf')]*5
    for (name,(_,_,finger,_)),transform in transforms.items():
        gaps[1+finger]=min(gaps[1+finger],separation(name,transform))
    return gaps

for side in (1,-1):
    # The release has the same curve on alternate half-steps. Test both
    # traversals anyway, including their endpoints and the opposed thumb.
    samples=np.array([measure(side,i/60.) for i in range(361)])
    planted=samples[0]
    print('JC_XIANYIN_GRIP side=%+d min_cm=%.4f per_part=%s closed=%s' %
          (side,samples.min(),samples.min(axis=0).round(3),planted.round(3)),flush=True)
    assert np.isfinite(samples).all()
    assert planted[1:].min()<.25, 'All fingertips float above the beam'
    assert samples.min()>0., 'Finger or palm enters shaft envelope'

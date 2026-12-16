"""Bake a conservative entrance view from the two unchanged Dongbai meshes."""
import numpy as np


def trim(name,mesh,indices,counts,expected,trees):
    # Camera envelope (cm), wider than the runtime hysteresis. Test all
    # endpoints of each perspective interval. Keep >10 cm for leaf motion.
    x,y,z=mesh.verts.astype(np.float64).T
    assert x.min()>5500 and z.min()>-200
    # Low points beyond the square always cross one of the four solid walls.
    wall=(x>5930)&(z<780)
    hall=np.ones(len(x),bool)
    upper=hall.copy()
    for eye in (-5750,-1100):
        # jinci_art.main: solid 31m rear wall and upper gallery screens.
        for plane,low,high,span,mask in [(5050,185,1270,1510,hall),(3555,1360,1620,1490,upper)]:
            t=(plane-eye)/(x-eye)
            mask&=(125*(1-t)+z*t>low)&(795*(1-t)+z*t<high)
            mask&=(1350*(1-t)+np.abs(y)*t<span)
    start=np.cumsum(counts)-counts
    # An entire face has to be hidden by one and the same convex barrier.
    hidden=np.logical_or.reduce([np.logical_and.reduceat(mask[indices],start)
                                 for mask in (wall,hall,upper)])
    # Flood every connected piece. Never split a stem or leaf across
    # sections, which would change its smoothing and wind attachment.
    keep=~hidden
    while True:
        used=np.zeros(len(x),bool)
        used[indices[np.repeat(keep,counts)]]=True
        more=np.logical_or.reduceat(used[indices],start)
        if np.array_equal(more,keep): break
        keep=more
    assert np.sum(counts-2)==expected
    assert np.all(~used[indices[np.repeat(~keep,counts)]])
    manifest={}
    for label,mask in ((name,keep),(name+'_Low',~keep)):
        slots=np.repeat(mask,counts)
        ids,mapping=np.unique(indices[slots],return_inverse=True)
        part=type(mesh)()
        part.verts=mesh.verts[ids]
        ends=np.cumsum(counts[mask])
        part.faces=[tuple(mapping[a:b]) for a,b in zip(ends-counts[mask],ends)]
        part.slots=np.asarray(mesh.slots)[mask].tolist()
        part.uv=np.asarray(mesh.uv)[slots]
        part.colors=np.asarray(mesh.colors)[slots]
        assert set(part.slots)=={0,1}
        count=part.export(label,False)
        assert count==np.sum(counts[mask]-2)
        ue=part.verts*(1,-1,1)
        manifest[label]=dict(trees=trees if label==name else 0,triangles=count,slots=['Bark','Spray'],
                             bounds=[ue.min(axis=0).tolist(),ue.max(axis=0).tolist()])
        print('JC_YINLIN_BAKE',label,count,len(ids))
    assert sum(m['triangles'] for m in manifest.values())==expected
    return manifest

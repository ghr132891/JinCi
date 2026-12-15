"""Retract low exterior boughs without disturbing roots or upper crowns."""
import numpy as np


def wall_clearance(key, pieces, xyz, indices, counts):
    # The walls start 58.8 m from the centre. Keep every low polygon
    # behind the wall, including edges that descend across the coping.
    axis,sign = {'West_0':(0,-1),'West_1':(0,-1),'South':(1,1),
                 'Ridge_N':(1,-1),'Ridge_E0':(0,1),'Ridge_E1':(0,1)}[key]
    start = np.cumsum(counts)-counts
    def low_vertices():
        low = np.minimum.reduceat(xyz[indices,2], start) < 900.
        mask = np.zeros(len(xyz),bool)
        mask[indices[np.repeat(low,counts)]] = True
        return mask
    low = low_vertices()
    dist = sign*xyz[:,axis]
    # Ignore trees beyond the corners. All triangles in each unchanged
    # tree must still be safely beyond at least one courtyard wall.
    changed = cursor = 0
    for p,_,_ in pieces:
        tree = slice(cursor,cursor+p.stop-p.start)
        cursor = tree.stop
        side = xyz[tree,1-axis]
        if side.min()>6050 or side.max()<-6050: continue
        if not np.any(low[tree] & (dist[tree]<5930)): continue
        # Smoothly shorten only wall-facing ends. Keep all roots fixed.
        depth = np.maximum(0.,6050.-dist[tree])
        retract = depth*depth/(depth+100.)
        weight = np.where(low[tree],1.,np.clip((1450.-xyz[tree,2])/550.,0.,1.))
        assert not np.any(retract[:9]), (key,tree)
        xyz[tree,axis] += sign*weight*retract
        assert np.all(sign*xyz[tree,axis][low[tree]]>=5949.)
        changed += 1
    assert cursor==len(xyz) and changed>0
    # A whole polygon must clear a wall, even when its vertices straddle
    # a corner. Half-space containment also covers its triangulation.
    safe = np.minimum.reduceat(xyz[indices,2], start)>=900.
    for dim in (0,1):
        for direction in (-1,1):
            safe |= np.minimum.reduceat(direction*xyz[indices,dim], start)>=5930.
    assert safe.all(), (key,np.sum(~safe))
    print("JC_WALL_CLEAR",key,changed,len(safe))

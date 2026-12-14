"""Chengyi, the closed-eyed gilded statue in FigJam section 23.

Keep Xuanbo's nod, sockets and metal settings. The counter-curled leaves,
granulation and linked ear chains interpret the low-resolution silhouette.
Assembly centimetres, +X towards the player.
"""
from math import cos, sin, pi, tau, sqrt

import pilgrim_shapes as geo
import xuanbo_head as base
from pilgrim_shapes import colour, joint, ell, tube, smooth, solid
from yijiang_head import (bell, mix, skin, metal, ink, gold, light, gild,
                          bronze, black, locks, crest, deep, jade)


def portrait():
    start=len(geo.verts)
    base.portrait()
    # Carry the attached lip and lid surfaces with the clay beneath them.
    # Broaden the chin at its return, soften the nasal ridge into each brow
    # and lower the inner ends of the lashes under the rounded upper lids.
    for i in range(start,len(geo.verts)):
        x,y,z=geo.verts[i]
        a=abs(y)
        front=min(1.,max(0.,x/18.))
        if not front or z>524.:
            continue
        orbit=bell(a-11.2,6.3)*bell(z-505.,4.8)
        cheek=bell(a-14.,8.)*bell(z-496.1,8.1)
        jaw=bell(z-480.6,6.8)
        mouth=bell(z-484.8,3.)*bell(a,8.)
        bridge=bell(z-503.,8.8)
        dx=bridge*(.97*bell(a-3.7,2.7)-.65*bell(a,3.))
        dx-=.77*bell(z-493.7,2.7)*bell(a,3.7)
        dx+=.68*cheek+.91*orbit-.37*bell(z-511.6,2.7)*bell(a-11.,8.)
        dx+=.31*mouth+.36*jaw*bell(a-8.7,6.7)
        dz=(.112*(a-11.)-.33)*bell(z-504.,4.1)*bell(a-11.,9.)
        dz+=.61*bell(z-484.8,2.6)*bell(a-7.5,3.4)
        dz-=.85*bell(z-511.8,3.8)*bell(a-6.,3.8)
        dy=.048*jaw+.023*cheek-.051*mouth-.049*bell(z-493.6,3.)*bell(a,7.)
        geo.verts[i]=(x+front*dx,y*(1.+front*dy),z+front*dz)

    # Preserve the fine eyelash against the gold even under the altar light.
    def wash(c):
        def paint(x,y,z):
            a=abs(y)
            tone=c(x,y,z)
            if x<8.:
                return tone
            blush=bell(a-14.,8.)*bell(z-496.,6.5)
            lid=bell(a-11.,6.6)*bell(z-504.,2.4)
            return mix(mix(tone,rose,.18*blush),bronze,.23*lid)
        return paint
    rose=colour('E9A064')
    for i,(c,m) in enumerate(geo.paints):
        if m==skin and callable(c):
            geo.paints[i]=(wash(c),m)
        elif m==metal and c==deep:
            geo.paints[i]=(mix(black,deep,.29),m)


def hair():
    first=len(geo.verts)
    base.hair()
    # Pull the lower bell into a narrow pear, then turn its rim towards
    # the viewer. Leave the earlobe and anchor in their original sockets.
    for i in range(first,len(geo.verts)):
        x,y,z=geo.verts[i]
        if 5.<x<19. and abs(y)>22. and 451.<z<484.:
            k=min(1.,(484.-z)/16.)
            y-=.26*k*(y-(29. if y>0 else -29.))
            geo.verts[i]=(x+1.26*k,y,z-.12*(484.-z))
    for s in (-1,1):
        # Sickle-shaped side locks break the smooth cap at both temples.
        path=[(29.,1.,528.),(30.6,7.,526.),(28.2,14.,522.9),(24.1,20.,519.4),
              (19.7,23.8,515.),(15.5,25.,508.),(14.6,24.8,501.6),(13.2,24.,497.)]
        for j in range(4):
            k=j/3
            p=[(x+.41*k,y*s,z+k*3.7) for x,y,z in path]
            smooth(p,[.11,.54,.77,.84,.65,.53,.37,.04],
                   mix(locks,crest,.18+.68*(j%2)),ink,5,3)
        # The short chain unites the temple setting and pendant. A plain
        # dark gap between it and the ear keeps the outer contour legible.
        curve=[(17.71,35.7*s,510.66),(17.4,36.2*s,503.),(16.,35.9*s,496.),
               (14.2,33.5*s,490.5),(11.5,28.4*s,489.9)]
        smooth(curve,[.33,.28,.31,.28,.4],gild,metal,6,4)
        for i in range(1,8):
            a,b=curve[i//2:i//2+2]
            p=mix(a,b,.5*(i%2))
            r=1.15 if i==4 else .58 if i%2 else .76
            ell(p,(r,r,r*1.19),jade if i==4 else light,ink if i==4 else metal,7,4)


def leaf(path,width):
    # Hammered, folded vanes with a bright keeled ridge and a dark return.
    rings=[]
    for i,(x,y,z) in enumerate(path):
        _,y0,z0=path[max(0,i-1)]
        _,y1,z1=path[min(i+1,len(path)-1)]
        dy,dz=y1-y0,z1-z0
        r=width*(.029+sin(pi*i/(len(path)-1))**.83)
        h=r/sqrt(dy*dy+dz*dz)
        rings.append([(x+r*v,y+u*dz*h,z-u*dy*h) for u,v in
                      [(0.,.65),(.68,.15),(1.,0.),(0.,-.34),(-1.,0.),(-.68,.15)]])
    solid(rings,lambda i:(light,gold,bronze,bronze,gild,gold)[i%6],metal)


def crown():
    base.crown()
    for s in (-1,1):
        # Curls reach out over the empty gap between the two combs on
        # each side. Continue the casting behind the central open flame.
        def reflect(path):
            return [(x,s*y,z) for x,y,z in path]
        scroll=reflect([(36.,13.9,552.8),(28,22,559),(27,23,570),(29,20,578),
                        (29,22,586),(26,29,589),(25,33,586),(26,32,581),
                        (27,29,581),(27,29,583)])
        smooth(scroll,[1.43,1.56,1.28,1.3,1.12,1.,.97,.75,.54,.24],bronze,metal,7,3)
        smooth([(x+.84,y,z) for x,y,z in scroll],
               [.59,.64,.55,.51,.45,.38,.32,.27,.2,.09],gold,metal,5,3)
        leaf(reflect([(29,21,582),(27,18,587),(25,18,591),(23,21,596),
                      (21,25,601),(20,26,605)]),2.58)
        # Slender outer prongs, swept up into a pair of high finials.
        arm=reflect([(2,38,552),(1,47,557),(-2,49,565),(-3,50,573),
                     (-3,54,580),(-4,61,585),(-3,65,592+s*2)])
        smooth(arm,[2.5,2.54,2.04,1.7,1.51,1.08,.71],gild,metal,7,3)
        smooth([(x+1.28,y,z) for x,y,z in arm],[.8,.92,.93,.72,.69,.44,.12],gold,metal,5,3)
        ell(arm[-1],(1.44,1.44,2.03),light,metal,8,5)
        leaf(reflect([(0,49,565),(1,54,568),(2,59,570),(2,62,574),
                      (2,63,579),(1,63,583)]),2.47)
        leaf(reflect([(-2,51,576),(-1,50,580),(-1,49,584),(-1,49,588),
                      (-2,52,593),(-2,55,596)]),2.36)
        # Graduated bead border on the inner almond.
        p=reflect([(38.5,2,558),(39.8,7,565),(40.1,11,571),
                   (39.9,13,578),(39.,11,584),(38.5,7,589),(38.,2,593)])
        smooth(p,.51,gold,metal,5,3)
        for i in range(1,12):
            r=.51+.37*sin(pi*i/12)
            ell(mix(p[i//2],p[i//2+1],.5*(i%2)),(r,r,r),light,metal,6,4)


def build():
    joint('YiVisage',(0,0,0))
    portrait()
    hair()
    crown()
    base.incline()

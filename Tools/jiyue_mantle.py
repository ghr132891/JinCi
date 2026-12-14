"""A pair of folded inner lapels over the original travelling robe."""
from math import sin, pi
import pilgrim_shapes as geo
from shenting_hair import _curve
from heng_mantle import neckline, collar, sleeve, tailor, flap, skirt
from heng_mantle import robe as travelling_robe

def robe(tunic,cloth_panel):
    travelling_robe(tunic,cloth_panel)
    # The two edges share each cross-section. Narrow the facing at the
    # sternum so it slips between the outer lapels, clear of the egret.
    thread,lining,indigo,reed,rust=map(geo.colour,'BE9660 E9D7B7 173547 457879 832C27'.split())
    for s in (-1,1):
        back=s==-1
        inside=[(-4.7,3.7,56.17),(-2.4,5.63,56.71),(.91,5.73,56.48),
                (3.47,5.19,55.24),(5.91,4.26,53.51),(8.26,3.31,51.54),
                (10.35,1.63,49.76),(11.55,-.34,48.18),(12.04,-2.72,46.13)]
        outside=[(-5.21,5.28,52.19),(-2.79,8.13,52.53),(.84,8.13,51.84),
                 (4.58,7.56,50.23),(7.24,6.23,48.47),(9.92,4.8,46.88),
                 (11.64,3.17,45.53),(12.68,1.44,44.34),(12.77,-.43,43.19)]
        rows=[]
        for i,(a,b) in enumerate(zip(_curve(inside,6),_curve(outside,6))):
            t=i/48.
            row=[]
            for u in (0,.069,.11,.226,.329,.67,.738,.943,1.):
                p=a.lerp(b,u)
                p.x+=(.24*sin(pi*u)+.15*sin(pi*3*u)+.15)*(t+.1)
                p.y=s*p.y+.07
                p.z+=.18*sin(pi*u)
                p.x+=(-.366 if back else .21)*t*t
                if i>=42:p.x-=(t-.875)*7.1
                row.append(p)
            rows.append(row)
        colors=(indigo,thread,rust,reed,lining,thread,indigo,reed)
        points=[p for row in rows for p in row]
        quads=[]
        for i in range(48):
            for j in range(8):
                k=i*9+j
                q=(k,k+1,k+10,k+9)
                quads.append(q if s<0 else q[::-1])
        geo.add(points,quads,lambda i:colors[i%8],'Silk')
        geo.tube([r[0] for r in rows],.087,indigo,'Silk',6)

"""Refine both reed stands around the north-east coping in the Chuiman source."""
from math import sin, cos, pi
from random import Random
from pathlib import Path
import sys

sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
from chuiman import Vine
from puxian import WestRush
import yihe


class NorthRush(WestRush):
    def __init__(self,target,part):
        super().__init__(target,part)
        self.rush_rng=Random(123812)
        self.leaf_rng=Random(69317)
        self.spike_rng=Random(118723)
        self.stems=0
        self.ends=0
        self.sites=set()

    @staticmethod
    def selected(p):
        return min(p[0],p[1])>2250. and max(p[0],p[1])>2900.

    def stalk(self,points,radii,c,m,n=7):
        # Apply the same continuous bend to stalk, seed head and awn.
        # The local frame follows the wall, with most of the lean along it.
        if self.selected(points[0]):
            if m=='Leaf' and n==5 and len(points)==5 and abs(points[0][2]-138.)<.01:
                self.stems+=1
                height=(points[-1][2]-138.)/.795
                az=self.spike_rng.uniform(-pi,pi)
                x,y=cos(az),.42*sin(az)
                self.bend=(height,y,x) if points[0][0]>points[0][1] else (height,x,y)
            elif m=='Wood' and n==5 and len(points)==2 and abs(radii[-1]-.16)<.01:
                self.ends+=1
            elif not (m=='Wood' and n==7 and len(points)==6):
                return self.target.tube(points,radii,c,m,n)
            h,dx,dy=self.bend
            def arc(point):
                x,y,z=point
                t=(z-138.)/h
                drift=h*(.098*t*t+.037*sin(pi*t)*t)
                return x+drift*dx,y+drift*dy,z
            points=list(map(arc,points))
        super().stalk(points,radii,c,m,n)

    def leaf_uv(self,v,faces,dye,uv):
        if len(v)==16 and uv[3][1]==.2 and self.selected(v[1]):
            rootx,rooty,_=v[1]
            self.sites.add((round(rootx,2),round(rooty,2)))
            # The inner rank is upright. Older tips spread farther, turning
            # down at the last two stations. Preserve the heel and wind UV.
            rng=self.leaf_rng
            dx,dy=v[-1][0]-rootx,v[-1][1]-rooty
            reach=(dx*dx+dy*dy)**.5
            curl=rng.uniform(.038,.165)
            roll=rng.uniform(-.155,.155)
            def tip(p,t):
                x,y,z=p
                return x-dy*roll*t*t,y+dx*roll*t*t,z-reach*curl*t**4
            v=[tip(p,t) for p,(_,t) in zip(v,uv)]
            gold=rng.uniform(.65,1.12)
            dye=[(r*gold,g*(.71+.23*gold),b*(.82+.18*gold)) for r,g,b in dye]
        super().leaf_uv(v,faces,dye,uv)

    def finish_bank(self):
        Vine.finish_bank(self)
        print('JC_BEIPU_SOURCE roots',len(self.sites),'leaves',self.blades,'sheaths',self.sheaths,
              'stems',self.stems,'heads',self.heads,'awns',self.ends,flush=True)
        assert self.stems==self.heads==self.ends==12 and (self.blades,self.sheaths)==(211,71)


if __name__=='__main__':
    target=root/'Saved/Beipu/source'
    target.mkdir(parents=True,exist_ok=False)
    yihe.generate('Beipu',target,NorthRush,bank_only=True)

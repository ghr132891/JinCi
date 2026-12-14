"""Procedural branch and furrowed bark maps, independent of the first surface pass."""
from pathlib import Path
import random
import numpy as np
from PIL import Image,ImageDraw
from math import cos,sin
out=Path(__file__).resolve().parents[1]/'Saved/Detail'
out.mkdir(exist_ok=True,parents=True)
# Distorted vertical furrows. All samples wrap at the tile edges.
N=1024
y,x=np.indices((N,N),dtype=np.float32)/N
rnd=np.random.default_rng(8500)
def noise(w,h,u=x,v=y):
    a=rnd.standard_normal((h,w),dtype=np.float32)
    i,j=np.floor(u*w).astype(int),np.floor(v*h).astype(int)
    p,q=u*w-i,v*h-j
    p,q=p*p*(3-2*p),q*q*(3-2*q)
    return ((1-p)*a[j%h,i%w]+p*a[j%h,(i+1)%w])*(1-q)+((1-p)*a[(j+1)%h,i%w]+p*a[(j+1)%h,(i+1)%w])*q
u=x+.014*noise(4,3)+.004*noise(16,7)+.0016*noise(64,14)
grain=.5*noise(227,44,u)+.31*noise(417,52,u)+.26*noise(900,780)
sap=noise(54,7,u)+.26*noise(83,35,u)
pits=np.clip((sap-.55)*1.75,0,1)+.6*np.clip(noise(126,13,u)-.93,0,1)
rid=noise(25,4,u)
lichen=np.clip((noise(9,10)+.38*noise(64,69)+.46*grain-1.21)*2.3,0,1)
b=.67+.12*rid-.37*pits+.105*grain+.092*noise(15,15)
a=np.stack((b+.04*lichen,b*1.06+.38*lichen,b*1.14+.18*lichen,.77+grain*.09),-1)
Image.fromarray(np.uint8(np.clip(a,0,1)*255)).save(out/'T_Bark_C.png')
z=.37*rid-.92*pits+.2*grain+.13*lichen
nx=(np.roll(z,1,1)-np.roll(z,-1,1))*.84
ny=(np.roll(z,-1,0)-np.roll(z,1,0))*.84
k=.5/np.sqrt(nx*nx+ny*ny+1.)
Image.fromarray(np.uint8((np.stack((.5+nx*k,.5+ny*k,.5+k),-1))*255)).save(out/'T_Bark_N.png')
# Fan-shaped horizontal scales around an irregular central shoot.
r=random.Random(5834)
im=Image.new('RGBA',(N,N),(64,89,45,0))
pen=ImageDraw.Draw(im)
def stem(x,y,a,L,rank,lit):
    count=[6,8,10,15][rank]
    for i in range(count):
        f=i/count
        a+=r.uniform(-.21,.21)
        X,Y=x+L*sin(a)/count,y-L*cos(a)/count
        value=lit*(.68+f*.46)
        shade=(110,142,75) if rank<2 else (114,100,66)
        c=tuple(min(244,int(k*value)) for k in shade)+(255,)
        pen.line((x,y,X,Y),c,max(2,int((3.5,6,10,19)[rank]*(1-.72*f))))
        if rank==0:
            for s in (-1,1):
                q=a+.63*s
                R=r.uniform(4.5,10.)
                pen.line((X,Y,X+R*sin(q),Y-R*cos(q)),c,4)
        elif i or rank!=3:
            for s in (-1,1):
                if r.random()<.075:continue
                stem(X,Y,a+s*r.uniform(.64,1.35),L*r.uniform(.27,.47)*(1-.6*f),rank-1,lit*r.uniform(.91,1.21))
        x,y=X,Y
stem(516,1006,0,855,3,1.06)
for sign in (-1,1):
    stem(516,923,.83*sign,482,3,.93)
    stem(520,713,.96*sign,325,3,.97)
im.save(out/'T_Spray.png')
print('JC_DETAIL painted bark and cypress foliage')

"""Author periodic material channels in linear space. Python 3, NumPy, Pillow."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from math import sin, cos
import random

out = Path(__file__).resolve().parents[1]/'Saved/Surfaces'
out.mkdir(parents=True,exist_ok=True)
N=1024
rng=np.random.default_rng(1354)
y,x=np.indices((N,N),dtype=np.float32)/N
tau=2*np.pi
def sat(a):return np.clip(a,0,1)
def noise(w,h=None,u=x,v=y):
    h=h or w
    a=rng.standard_normal((h,w),dtype=np.float32)
    U,V=u*w,v*h
    i,j=np.floor(U).astype('i'),np.floor(V).astype('i')
    p,q=U-i,V-j
    p,q=p*p*(3-2*p),q*q*(3-2*q)
    return ((1-p)*a[j%h,i%w]+p*a[j%h,(i+1)%w])*(1-q)+((1-p)*a[(j+1)%h,i%w]+p*a[(j+1)%h,(i+1)%w])*q
def fract(w,h=None,octaves=6,decay=.68):
    return sum(noise(w<<i,(h or w)<<i)*decay**i for i in range(octaves))
def col(a):return np.asarray(a)[...,None]
def mix(a,b,t):return a+(np.array(b)-a)*col(t)
def save(name,*parts):
    a=np.concatenate([col(p) if p.ndim==2 else p for p in parts],axis=-1)
    Image.fromarray(np.uint8(sat(a)*255+.5)).save(out/('T_'+name+'.png'))
def normal(name,z,g):
    def d(i):return (np.roll(z,1,i)-np.roll(z,-1,i))*g
    a,b=d(1),-d(0)
    k=.5/np.sqrt(1+a*a+b*b)
    save(name+'_N',.5+a*k,.5+b*k,.5+k)
def paint(name,a,r,z,g):
    # Linear multiplier stored in RGB, perceptual roughness in alpha.
    save(name+'_C',a,r)
    normal(name,z,g)
def seam(a):return (a+.5)%1-.5
micro=noise(1024)
dust=fract(40,octaves=5,decay=.86)
cloud=fract(4,octaves=8,decay=.79)
# Stone fissures along gently warped cell boundaries.
u=x*5+.075*fract(6)+.014*dust
v=y*5+.069*fract(8)+.015*dust
a=np.ones_like(u)*8
b=a.copy()
seeds=rng.uniform(.1,.9,(5,5,2))
for i in (-1,0,1):
    for j in (-1,0,1):
        k=np.floor(u).astype('i')+i
        l=np.floor(v).astype('i')+j
        p=seeds[k%5,l%5]
        d=np.hypot(u-k-p[:,:,0],v-l-p[:,:,1])
        b=np.minimum(b,np.maximum(a,d))
        a=np.minimum(a,d)
crack=sat(1-abs(b-a)*46)*sat(.45+.8*fract(5))
pits=sat((noise(280)+.52*micro+.25*dust-1.23)*1.4)
fleck=sat((noise(100)+micro*.35-1.47)*2)
lichen=sat((cloud*.52+fract(9)*.48+dust*.17-1.3)*3)
s=.54+.083*cloud+.047*dust+.047*micro-.31*pits-.35*crack+.18*fleck
stone=mix(col(s)*[.95,.99,1.04],[.25,.295,.144],lichen*.85)
height=.2*cloud+.1*dust+.047*micro-.48*pits-.59*crack+.18*fleck+.12*lichen
paint('Limestone',stone,.71+.055*dust-.19*pits,height,.59)
# Pool floor, rounded fragments in dark wet sediment.
pebbles=sat((noise(41)+.42*dust-.12)*2)
mud=mix(col(.28+.047*cloud+.043*dust)*[.45,.64,.51],stone*[.37,.395,.4],pebbles)
paint('Silt',mud,.34+.18*pebbles+.06*dust,height*.58+pebbles*.8,.66)
# Growth rings, axial checks, patches of lost lacquer and knot eyes.
U=x+.009*fract(4,3)+.002*fract(23,7)
eye=x*0
for cx,cy,r in [(.14,.38,.032),(.72,.21,.016),(.81,.89,.022),(.43,.56,.013)]:
    A,B=seam(x-cx)/r,seam(y-cy)/(r*2.4)
    D=A*A+B*B
    U-=r*A*np.exp(-D*.22)*.85
    eye+=np.exp(-D)*(.64+.36*np.cos(26*np.sqrt(D)))
bands=np.sin(tau*(U*33+.53*noise(14,4)))
fibres=noise(214,7,U,y)+.6*noise(486,14,U,y)+.27*micro
checks=sat((noise(346,6,U,y)-1.35)*2.6)*sat(.6+noise(62,7))
grain=.077*fibres-.17*sat((bands-.52)*3)-.49*checks-.32*eye
wear=sat((.88*cloud+.61*noise(52,8,U,y)+.51*dust+.51*fibres-1.29)*2)
z=grain+.042*dust+.055*micro+.1*cloud-.19*wear
timber=col(.66+grain+.071*cloud+.031*dust)*[.93,.89,.81]
paint('Timber',timber,.62+.056*fibres+.044*dust,z,.53)
paint('Lacquer',mix(col(.66+.49*grain+.078*cloud+.023*dust)*[.87,.72,.67],
                    timber*[.89,1.38,1.88],wear),.43+.23*wear+.05*dust,z,.34)
# Ceramic: accumulated soot, irregular runoff, mineral blooms, lapped tile ends.
wash=fract(24,4)
bands=seam(y*6+.025*noise(5))
joint=sat(1-abs(bands)*47)
edge=sat(1-abs(bands-.019)*56)
calcium=sat((dust*.52+cloud*.56+wash*.29-1.48)*1.7)
tile=.51+.115*wash+.086*cloud+.03*dust-.35*joint+.16*edge+.16*calcium
paint('Earthen',mix(col(tile)*[1.05,1,.92],[.32,.33,.18],lichen*.76),
      .65+.06*dust+.035*cloud,height*.52+.14*wash-.5*joint+.23*edge,.54)
paint('Glaze',col(.59+.083*cloud+.044*dust+.076*wash-.2*crack)*[.93,.86,.68],.25+.18*calcium+.035*dust,
      height*.27+.21*wash,.37)
# Painted band: mirrored scrolls, eight-lobed rosettes, ruler lines. One UV row per beam.
p=Image.new('RGB',(N,N),(27,70,72))
draw=ImageDraw.Draw(p)
gold=(214,160,83)
ivory=(217,198,146)
dark=(19,39,46)
for i in (0,512):
    for off,fill,w in [(0,dark,60),(33,gold,13),(53,(95,43,27),22),(70,ivory,6),(83,(39,110,90),14)]:
        for sign in [-1,1]:
            Y=i+(256+(off-256)*sign)
            draw.line((0,Y,N,Y),fill,w)
    for j in (256,768):
        Y=i+256
        for k in range(8):
            t=tau*k/8
            def pt(r,d=0):return (j+r*cos(t)-d*sin(t),Y+r*sin(t)+d*cos(t))
            draw.polygon([pt(22),pt(85,33),pt(129),pt(85,-33)],(162,73,40),ivory,7)
        for r,c in [(52,dark),(42,gold),(28,(145,60,38)),(13,ivory)]:draw.ellipse((j-r,Y-r,j+r,Y+r),c)
        for sx in [-1,1]:
            for sy in [-1,1]:
                line=[(j+sx*(205+(82-10*t)*cos(t)),Y+sy*(76+(82-10*t)*sin(t))) for t in np.linspace(0,7.6,82)]
                draw.line(line,dark,29)
                draw.line(line,gold,12)
                draw.polygon([(j+sx*149,Y),(j+sx*210,Y-28),(j+sx*248,Y),(j+sx*210,Y+28)],(86,148,118),ivory,5)
rgb=(np.asarray(p)/255.)**2.2
paint('Scroll',mix(rgb*col(.81+.072*cloud+.04*dust),timber*[.23,.105,.046],sat(wear*.72+crack)),.58+.08*dust,z*.65+.24*rgb[:,:,0],.34)
# Two independent panning scales in the water shader.
normal('Spring',fract(9,24,5,.51)+.72*fract(15,6,4,.54)+.047*noise(126),.44)
# Hierarchical branching alpha mask, spring tips less shaded than old needles.
r=random.Random(332)
im=Image.new('RGBA',(N,N),(94,121,56,0))
pen=ImageDraw.Draw(im)
def spray(x,y,a,L,w,depth,light):
    count=(6,8,10,11)[depth]
    for i in range(count):
        t=i/count
        a+=r.uniform(-.14,.14)
        X,Y=x+L/count*sin(a),y-L/count*cos(a)
        b=(119,152,67) if depth<2 else (106,87,51)
        color=tuple(min(254,int(c*light*(.82+.31*t)*r.uniform(.9,1.1))) for c in b)+(255,)
        pen.line((x,y,X,Y),color,max(2,int(w*(1-.68*t))))
        if depth:
            if i or depth<3:
                for side in [-1,1]:
                    spray(X,Y,a+side*r.uniform(.49,1.25),L*r.uniform(.23,.46)*(1-.72*t),w*.44,depth-1,light*r.uniform(.87,1.15))
        else:
            pen.ellipse((X-2,Y-3,X+2,Y+3),color)
        x,y=X,Y
spray(511,1012,0,838,22,3,1)
for i in [-1,1]:spray(512,938,.65*i,513,16,3,.86)
im.save(out/'T_Spray.png')
print('JC_TEXTURES',out)

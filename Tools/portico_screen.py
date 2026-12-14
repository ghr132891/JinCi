"""Backcloth and timber screen for the water offering. All motifs are invented."""
from math import sin,cos,pi,tau
import pilgrim_shapes as geo


def cloth(g,s):
    # The brocade is gathered by a plaited tie. Fold phase follows the cloth
    # through the gather, including the inset border along either selvage.
    def at(u,t):
        pinch=1/(1+((t-.33)*8)**2)
        y=318+88*pinch-114*t*t+(u-.5)*(165+196*t**3-120*pinch)
        angle=u*tau*6+.35*sin(u*17+.25*t)+.3*t
        x=4605+83*pinch+42*t-21*sin(t*pi*2)+(15-8*pinch)*cos(angle)
        z=189+(532*t)+(1-t)*(11*sin(u*17)+5*sin(angle))
        return (x,s*y,z)
    n,h=54,16
    verts=[at(i/n,j/h) for j in range(h+1) for i in range(n+1)]
    faces=[]
    for j in range(h):
        for i in range(n):
            a=i+j*(n+1)
            q=(a,a+n+1,a+n+2,a+1)
            faces.append(q if s>0 else q[::-1])
    def dye(k):
        i=k%n
        c='CE9B48' if i in (1,5,n-5,n-2) or k//n==1 else '215358' if i<6 or i>=n-6 else '972F20'
        return geo.value(geo.colour(c),.85+.29*cos((i+.5)*tau/9))
    g.add(verts,faces,dye,'Silk')
    for i in (0,1):
        g.tube([at(i,j/h) for j in range(h+1)],2.1,'C08B4B','Metal',6)
    for j in range(3):
        g.tube([(x-10,s*y,z) for x,y,z in [(4680,365,374+j*4),(4658,386,352+j*4),
            (4677,415,350+j*4),(4704,436,350+j*4),(4770,447,353+j*4)]],3.6,'DDAC5D','Metal',6)
    for j in (-1,1):
        x,y,z=4638+4*j,s*(371+10*j),307+13*j
        g.tube([(4650,s*378,367),(x,y,z)],3,'CC8B4D','Metal')
        g.ell((x,y,z),(9,9,10),'C58338','Metal')
        for i in range(10):
            g.tube([(x,y,z-7),(x+7*cos(i*2.4),y+7*sin(i*2.4),z-17),
                    (x+10*cos(i*2.4),y+10*sin(i*2.4),z-68+3*sin(i))],[1.5,2.8,1.8],'AF3A22','Silk',4)


def build(g):
    g.box((4951,0,468),(22,1680,624),'412219','Wood')
    for i in range(-5,6):
        y=i*152
        g.box((4937,y,434),(16,146,541),'204043' if abs(i)<2 else '53251D','Paint',2)
        for k in (-1,1):
            g.box((4928,y+k*73,439),(18,8,538),'946336','Wood')
            for j in range(4):
                g.box((4925,y+k*(12+j*15),422),(12,7,477),'2A4947' if abs(i)<2 else '6B3224','Wood')
    for z,d,c in ((171,26,'75523B'),(195,14,'B58850'),(671,14,'C29754'),(694,35,'7F3224')):
        g.box((4910,0,z),(40,1680,d),c,'Wood',2.6)
    # Circular, recessed blue-green field, echoing the spring and the copper rings.
    z0=453
    for x,r,c in [(4910,212,'93643B'),(4904,204,'28524E'),(4900,193,'172F35')]:
        vs=[(x,r*cos(tau*i/72),z0+r*sin(tau*i/72)) for i in range(72)]
        g.add(vs,[tuple(reversed(range(72)))],c,'Paint')
    for x,r,d,c in [(4899,210,5,'A17440'),(4898,193,2.2,'DAB575'),(4895,124,3.2,'92724F')]:
        g.tube([(x,r*cos(tau*i/72),z0+r*sin(tau*i/72)) for i in range(73)],d,c,'Metal',6)
    for i in range(32):
        a=tau*i/32
        def point(r,b=0):
            return (4893,r*cos(a+b),z0+r*sin(a+b))
        g.tube([point(125,-.098),point(145,-.076),point(154,-.051),point(181 if i%2 else 167),
                point(154,.051),point(145,.076),point(125,.098)],1.8,'BC9458','Metal',5)
        g.ell(point(191),(3.7,3.7,3.7),'E9C486','Metal',8,4)
    for s in (-1,1):
        # Fluted trim and splayed capital above the drape.
        g.col(4620,s*486,155,728,29,'712B1F','Wood',24)
        for h,r,c in ((165,45,'7E5B39'),(188,39,'B47F49'),(211,32,'30555A'),
                      (641,32,'B47F49'),(665,39,'315358'),(688,46,'B47F49')):
            g.col(4620,s*486,h,h+18,r,c,'Paint',24)
        cloth(g,s)
    g.box((4644,0,721),(101,1090,44),'742B1F','Wood',3)
    g.box((4584,0,719),(24,1029,18),'245154','Paint',2)
    for z in (707,732):
        g.box((4572,0,z),(12,1044,5),'BB9157','Metal')
    # Layer the header over the edge of the curtains. Folded fabric is seen
    # from both sides while walking past the dais.
    for center in (-274,0,274):
        for j in range(4):
            pts=[]
            for i in range(33):
                t=i/32
                pts.append((4569-5*j,center+(t-.5)*296,706-(29+j*13)*sin(pi*t)**.79))
            g.tube(pts,10 if j<3 else 3,'93311C' if j<3 else 'DFA659','Silk' if j<3 else 'Metal',8)
        g.ell((4550,center,628),(7,7,7),'C3904B','Metal')

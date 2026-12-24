"""The missing corner returns between the last two courses of the pond."""
from math import cos, sin
from collections import Counter


def return_stones(pos,faces,slots,rgba,tex,*,north=False,west=False):
    start=len(pos)
    first=len(faces)

    def face(indices,colour,axis):
        # One reflection reverses the face winding. Two preserve it.
        if north!=west:
            indices=indices[::-1]
        faces.append(indices)
        slots.append(0)
        for v in indices:
            x,y,z=pos[v]
            if north: y=-y
            if west: x=-x
            uv=((x,-y),(x,z),(y,z))[axis]
            tex.append([k/38. for k in uv])
            variation=.96+.04*sin(.24*x+.16*y+.19*z)
            rgba.append([variation*c for c in colour]+[1.])

    # Slightly inset joints. A recessed bed below each stone hides the bare
    # cavity without covering the broken noses on either adjoining run.
    levels=(151.,96.,27.,-56.,-142.,-248.,-358.,-466.,-579.,-708.)
    slate=(.182,.190,.162)
    dark=(.078,.088,.073) if west else (.061,.071,.062)
    pale=(.307,.302,.252)
    for layer,(top,base) in enumerate(zip(levels,levels[1:])):
        cap=layer==0
        lip=2952.1+.36*sin(layer*1.7)
        floor=base+.71
        roof=top-.63
        rings=[(floor,3.,dark),(floor+4.,.4,dark)]
        if cap:
            rings.extend([(126.7,0.,(.097,.118,.088)),(130.4,.3,(.234,.225,.163))])
        rings.extend([(roof-3.6,.47,slate),(roof,3.43,pale if cap else slate)])
        for i,(height,inset,tone) in enumerate(rings):
            a=lip+inset
            b=3006.-inset
            k=6.4+2.8*cos(.8*layer)+.34*inset
            if west:
                # Vary the exposed edge without shifting either end joint.
                k+=1.95*sin(2.23*layer+(1.4 if north else -.8))
            # Clip the pool-facing arris. One extra station at the water
            # line breaks the regularity of both joints on the worn cap.
            row=[(a+k,a),(b-3.,a),(b,a+3.),(b,b-3.),
                 (b-3.,b),(a+3.,b),(a,b-3.),(a,a+k)]
            offset=len(pos)
            for j,(x,y) in enumerate(row):
                dz=.29*sin(j*2.11+layer)+.1*cos(x+y)
                if cap and i in (2,3): dz+=.91*sin(1.2*j)
                if west and cap and i==len(rings)-1 and j in (0,7):
                    dz-=1.24 if (j==0)==north else .32
                pos.append([x,y,height+dz])
            if i:
                for j in range(8):
                    u,v=offset+j,offset+(j+1)%8
                    face((u-8,v-8,v,u),tone,1 if j in (0,3,4,7) else 2)
            else:
                face(tuple(range(offset+7,offset-1,-1)),dark,0)
        centre=len(pos)
        pos.append([2979.,2979.,roof+.24])
        for j in range(8):
            face((offset+j,offset+(j+1)%8,centre),(.31,.304,.252) if cap else slate,0)

    # Mortar in the two narrow vertical joints and behind the bed joints.
    # End faces are buried inside the adjacent stones.
    for z in (-705.,145.4):
        pos.extend([[2947.,2965.,z],[2965.,2947.,z],[3002.,2947.,z],
                    [3002.,3002.,z],[2947.,3002.,z]])
    for j in range(5):
        a,b=len(pos)-10+j,len(pos)-10+(j+1)%5
        face((a,b,b+5,a+5),dark,2 if j==4 else 1)
    face(tuple(range(len(pos)-6,len(pos)-11,-1)),dark,0)
    face(tuple(range(len(pos)-5,len(pos))),dark,0)

    edges=Counter((u,v) for f in faces[first:] for u,v in zip(f,f[1:]+f[:1]))
    assert all(n==1 and edges[v,u]==1 for (u,v),n in edges.items())
    assert all(2946.<x<3007. and 2946.<y<3007. and -708.<z<151.
               for x,y,z in pos[start:])
    if north or west:
        for p in pos[start:]:
            if west: p[0]=-p[0]
            if north: p[1]=-p[1]
        for f in faces[first:]:
            if len(f)!=3: continue
            a,b,c=(pos[v] for v in f)
            assert (b[0]-a[0])*(c[1]-a[1])>(b[1]-a[1])*(c[0]-a[0])
    count=sum(len(f)-2 for f in faces[first:])
    print('JC_JIAODUN courses=9 added=',count,flush=True)
    return count

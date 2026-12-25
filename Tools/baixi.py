"""Shape the six existing inner court cypress tiles. Run on JinCi_Detail.blend."""
import json
from math import cos, sin
from pathlib import Path
from random import Random
import sys
import bpy
from mathutils import Vector as V
import numpy as np

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
import grove_source as g

flags=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
xizhen=flags==['--xizhen']
langbai=xizhen or '--langbai' in flags
shushao=flags==['--shushao']
zhongbai=shushao or flags==['--zhongbai']
taibai=flags==['--taibai']
linglan=flags==['--linglan']
yinlin='--yinlin' in flags
lingcui=flags==['--lingcui']
cengbai=lingcui or '--cengbai' in flags
assert not (cengbai and yinlin)
dongbai=cengbai or yinlin or '--dongbai' in flags
yunbai='--yunbai' in flags
assert not (yunbai and dongbai)
cezhi='--cezhi' in flags
west=cezhi or '--west' in flags
out=root/('Saved/Cengbai/mesh' if cengbai else 'Saved/Yinlin/mesh' if yinlin else 'Saved/Dongbai/mesh' if dongbai else 'Saved/Yunbai/mesh' if yunbai else 'Saved/Cezhi/mesh' if cezhi else 'Saved/Xibai/mesh' if west else 'Saved/Baixi')
if langbai:
    assert xizhen or flags==['--langbai']
    out=root/('Saved/Xizhen/mesh' if xizhen else 'Saved/Langbai/mesh')
if zhongbai:
    out=root/('Saved/Shushao/mesh' if shushao else 'Saved/Zhongbai/mesh')
if linglan:
    out=root/'Saved/Linglan/mesh'
if taibai:
    out=root/'Saved/Taibai/mesh'
if lingcui:
    out=root/'Saved/Lingcui/mesh'
out.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='DESELECT')
manifest={}
rng=Random(297571)
pick=rng.uniform


class Mesh:
    def __init__(self):
        self.verts=[]
        self.faces=[]
        self.uv=[]
        self.colors=[]
        self.slots=[]

    def add(self,verts,faces,coords=None,rgba=None):
        start=len(self.verts)
        self.verts.extend(verts)
        for f in faces:
            self.faces.append(tuple(start+i for i in f))
            if coords is not None:
                self.uv.extend(coords[i] for i in f)
                self.colors.extend(rgba[i] for i in f)
                self.slots.append(1)

    def export(self,name,shade):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts,[],self.faces)
        mesh.update()
        assert not mesh.validate(verbose=True),name
        mesh.calc_loop_triangles()
        mesh.materials.append(g.src.materials[0])
        layer=mesh.uv_layers.new(name='Surface')
        if shade:
            # Planar UVs avoid invalid tangent bases on the opaque shadow mesh.
            for f in mesh.polygons:
                k=max(range(3),key=lambda i:abs(f.normal[i]))
                for j in f.loop_indices:
                    v=mesh.vertices[mesh.loops[j].vertex_index].co
                    layer.data[j].uv=(v[(k+1)%3]/400.,v[(k+2)%3]/400.)
        else:
            mesh.materials.append(g.src.materials[1])
            assert len(self.uv)==len(mesh.loops)==len(self.colors)
            assert len(self.slots)==len(mesh.polygons)
            mesh.polygons.foreach_set('material_index',np.array(self.slots,np.int32))
            layer.data.foreach_set('uv',np.array(self.uv,np.float32).ravel())
            attr=mesh.color_attributes.new(name='Col',type='BYTE_COLOR',domain='CORNER')
            attr.data.foreach_set('color',np.array(self.colors,np.float32).ravel())
            mesh.polygons.foreach_set('use_smooth',np.ones(len(self.faces),np.bool_))
            mesh.set_sharp_from_angle(angle=1.14)
        obj=bpy.data.objects.new(name,mesh)
        bpy.context.scene.collection.objects.link(obj)
        bpy.context.view_layer.objects.active=obj
        obj.select_set(True)
        assert bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,
            object_types={'MESH'},axis_forward='-Y',axis_up='Z',colors_type='LINEAR',
            mesh_smooth_type='FACE',use_triangles=True)=={'FINISHED'}
        obj.select_set(False)
        return len(mesh.loop_triangles)


def wood(p,q,live,shade):
    # Preserve original bark, grain and colour. Cast from the trunk and
    # the 24 main boughs while omitting thin terminal twigs.
    mapping={}
    for f in range(q.start,q.stop):
        if g.materials[f]: continue
        s=slice(g.starts[f],g.starts[f+1])
        face=[]
        for v in g.loops[s]:
            if v not in mapping:
                mapping[v]=len(live.verts)
                live.verts.append(g.points[v])
            face.append(mapping[v])
        live.faces.append(tuple(face))
        live.uv.extend(g.uv[s])
        live.colors.extend(g.colors[s])
        live.slots.append(0)
    if shade is None: return len(mapping)
    # The source trunk has 11 rings of nine vertices. Use the same centre
    # line and radius on six rings; crowns cover the uppermost stem.
    rings=g.points[p.start:p.start+99].reshape(11,9,3)[::2,::2]
    sides=rings.shape[1]
    shade.add(rings.reshape(-1,3),[(i*sides+j,i*sides+(j+1)%sides,
        (i+1)*sides+(j+1)%sides,(i+1)*sides+j) for i in range(5) for j in range(sides)])
    # After the nine-sided trunk come 24 five-sided boughs with four
    # woody forks each. Preserve the elbow when reducing each to a prism.
    for pos in range(p.start+99,p.stop,143):
        limb=g.points[pos:pos+15].reshape(3,5,3)[:,[0,2,3]]
        shade.add(limb.reshape(-1,3),[(i*3+j,i*3+(j+1)%3,(i+1)*3+(j+1)%3,(i+1)*3+j)
                                      for i in range(2) for j in range(3)])
    return len(mapping)


def sprays(live,face,origin,chord,w,n,span,bend,roll,lift,side,rgb,branch,second,width):
    # The main wood stripe in T_BaiyinScales is off-centre at the two forks.
    # Sample it on the ridgeline, leaving each side free to fold and curl.
    rand=Random(43877+int(face)).uniform
    verts,uv,colors=[],[],[]
    length=chord.length
    f=chord.normalized()
    tint=V((rand(.94,1.14),rand(1.,1.16),rand(.98,1.20)))
    colour=V([a*b for a,b in zip(rgb,tint)])
    if xizhen:
        # Vary whole boughs together. The four secondary shoots below share
        # the two joints and their wind weights with the tapered spine.
        pocket=.5+.5*sin(.016*origin.x-.009*origin.y+.008*origin.z)
        span*=.54+.18*pocket
        width*=.56+.22*pocket
        roll+=side*rand(.17,.64)
        bend+=rand(-.18,.18)
        lift+=rand(-.09,.07)
        colour=V((colour.x*(.76+.33*pocket),colour.y*(.82+.25*pocket),colour.z*(1.12-.11*pocket)))
    narrow=span*rand(.52,.69)
    twist=roll+side*rand(.18,.54)
    for t,u,v,half in [(0.,.5,.014,.24),(.33,.488,.34,.50),(.64,.476,.62,.40),(1.,.462,.94,.18)]:
        axis=origin+chord*t+n*(length*lift*sin(t*3.14159))+w*(span*bend*t*t)
        angle=twist*t
        arm=w*cos(angle)+n*sin(angle)
        for sign in (-1,0,1):
            drop=abs(sign)*narrow*half*rand(.28,.64)
            verts.append(axis+arm*(sign*narrow*half)-n*drop)
            uv.append((u if not sign else .5+sign*half,v))
            colors.append((*(colour*(.68+.48*t+.045*sign)),t*t))
    live.add(verts,[(i,i+1,i+4,i+3) for i in (0,1,3,4,6,7)],uv,colors)

    def fork(index,direction,size,breadth,tilt):
        start=verts[index]
        tip=start+direction*size
        edge=direction.cross(n).normalized()
        up=edge.cross(direction).normalized()
        edge=edge*cos(tilt)+up*sin(tilt)
        ridge=direction.cross(edge).normalized()
        mid=start.lerp(tip,rand(.38,.51))+ridge*breadth*rand(.18,.36)
        left=mid-edge*(breadth*.50)-ridge*(breadth*rand(.13,.27))
        right=mid+edge*(breadth*.50)-ridge*(breadth*rand(.17,.3))
        weight=colors[index][-1]
        free=rand(.76,.99)
        middle=weight+.42*(free-weight)
        points=[start,left,mid,right,tip]
        assert abs((mid-start).dot((left-start).cross(tip-start)))>.0001,face
        live.add(points,[(0,1,2),(0,2,3),(1,4,2),(2,4,3)],
                 [(.5,.014),(0.,.405),(.487,.405),(1.,.405),(.46,.93)],
                 [colors[index],(*(colour*.92),middle),(*(colour*1.06),middle),
                  (*(colour*.99),middle),(*(colour*1.24),free)])
    fork(4,branch,second,width*.72,side*rand(.62,1.22))
    opposite=(f*rand(.51,.85)-w*side*rand(.42,.81)+n*rand(.24,.79)).normalized()
    fork(4,opposite,length*rand(.42,.62),span*rand(.28,.42),-side*rand(.4,1.1))
    high=(f*.73+w*rand(-.47,.47)-n*rand(.43,.87)).normalized()
    fork(7,high,length*rand(.29,.45),span*rand(.18,.31),rand(-1.4,1.4))

    if xizhen:
        # Stagger left/right whorls and pitch out of the old fan plane.
        for joint,reach in ((4,.53),(7,.34)):
            for hand in (-1.,1.):
                twig=(f*rand(.54,1.)+w*hand*rand(.45,1.02)+n*rand(-.89,.79)).normalized()
                fork(joint,twig,length*reach*rand(.72,1.19),span*rand(.15,.34),hand*rand(.47,1.39))
    if taibai:
        for hand in (-1.,1.):
            spur=(f*.78+w*hand*.76+n*rand(-.45,.47)).normalized()
            fork(7,spur,length*rand(.25,.42),span*rand(.15,.24),hand*rand(.55,1.34))


def sprout(live,shade,face,layered=False,compact=False):
    # Each original leaf is two folded quads. Blender stores their vertices
    # in the reverse of UE winding. Recover the true axis between both rims;
    # the old centre fold was offset below the woody fork.
    a=g.starts[face]
    ids=g.loops[a:a+8]
    assert tuple(ids-ids.min())==(3,4,1,0,4,5,2,1)
    tip,base,right,far=(V(g.points[ids[i]]) for i in (0,3,5,6))
    origin=(base+far)*.5
    chord=(tip+right)*.5-origin
    wing=far-base
    f=chord.normalized()
    w=wing.normalized()
    n=f.cross(w).normalized()
    if n.z<0: n.negate()
    length=chord.length
    scale=min(wing.length,length*1.24)
    span=scale*pick(.79,1.02)
    roll=pick(-.47,.47)
    bend=pick(-.12,.12)
    lift=pick(.035,.16)
    side=1 if pick(0,1)<.5 else -1
    rgb=V(g.colors[a,:3])
    if taibai:
        rng_tip=Random(int(face)//8+23971).uniform
        sun=.5+.5*cos(.006*origin.x+.005*origin.z-.008*origin.y)
        span*=rng_tip(.74,.94)
        roll+=rng_tip(-.44,.44)
        lift+=rng_tip(-.07,.091)
        tint=.68+.28*sun
        rgb=V((rgb.x*tint*(.76+.22*sun),rgb.y*tint,rgb.z*tint*(1.26-.22*sun)))
    if zhongbai:
        # Break the dense green wall behind the bell. The whole bough
        # shares the same local shade, individual sprays turn across it.
        fork=Random(int(face)//8+228301)
        sun=.5+.5*cos(.004*origin.x+.007*origin.z+.003*origin.y)
        span*=fork.uniform(.72,.92) if not layered else fork.uniform(.78,.98)
        roll+=fork.uniform(-.31,.31)
        lift+=fork.uniform(-.056,.058)
        tint=.70+.30*sun+(.17 if layered else 0.)
        rgb=V((rgb.x*tint*(.87+.26*sun),rgb.y*tint,rgb.z*tint*(1.18-.13*sun)))
        if shushao:
            # Vary whole boughs together so gaps and light follow the crown.
            pocket=.5+.5*cos(.012*origin.x-.006*origin.y+.009*origin.z)
            span*=.72+.21*pocket
            roll+=side*fork.uniform(.19,.51)
            lift+=fork.uniform(-.05,.09)
            light=.5+.5*sin(.008*origin.z-.005*origin.y+.003*origin.x)
            rgb=V((rgb.x*(.85+.43*light),rgb.y*(.92+.23*light),rgb.z*(1.14-.17*light)))

    # UVs clip the empty corners while keeping the central vein anchored.
    # The bend changes direction towards the tip. Alpha is a root-to-tip
    # mobility weight shared by the lateral branch at the junction.
    verts,st,rgba=[],[],[]
    for t,u in [(0.,.28),(.33,.5),(.68,.45),(1.,.25)]:
        spine=origin+chord*t+n*(length*lift*sin(t*3.14159))+w*(span*bend*t*t)
        arm=w*cos(t*roll)+n*sin(t*roll)
        if t==.33: joint=spine
        for sign in (-1,0,1):
            drop=(.044+.094*t)*span*abs(sign)
            verts.append(spine+arm*(sign*span*u)-n*drop)
            st.append((.5+sign*u,.014+.98*t))
            rgba.append((*(rgb*(.64+.41*t+.05*sign)),t*t))
    if compact and shushao:
        # The narrow tip needs one point. Spend the other two triangles
        # on a folded lateral shoot with a raised central vein.
        keep=(0,1,2,3,4,5,10)
        live.add([verts[i] for i in keep],[(0,1,4,3),(1,2,5,4),(3,4,6),(4,5,6)],
                 [st[i] for i in keep],[rgba[i] for i in keep])
    elif compact:
        # Keep both folds and the exact joint used by the lateral spur.
        # Only the intermediate ring between that joint and the tip is omitted.
        keep=(0,1,2,3,4,5,9,10,11)
        live.add([verts[i] for i in keep],[(j,j+1,j+4,j+3) for j in (0,1,3,4)],
                 [st[i] for i in keep],[rgba[i] for i in keep])
    elif not layered:
        live.add(verts,[(j,j+1,j+4,j+3) for j in (0,1,3,4,6,7)],st,rgba)

    # A rolled second fan leaves the midrib at a real angle rather than
    # sharing its plane. Pin its base to the same vertex during wind motion.
    branch=(f*.74+w*side*pick(.41,.77)+n*pick(-.75,.67)).normalized()
    cross=branch.cross(w*side+n*.48).normalized()
    axial=branch.cross(cross).normalized()
    arm=(cross*.81+axial*.586)
    second=length*pick(.49,.73)
    width=span*pick(.45,.74)
    if layered:
        sprays(live,face,origin,chord,w,n,span,bend,roll,lift,side,rgb,branch,second,width)
        return
    endpt=joint+branch*second
    mid=joint.lerp(endpt,.51)+axial*(.093*second)
    if shushao:
        ridge=branch.cross(arm).normalized()
        left=mid-arm*(width*.54)-ridge*(width*.21)
        right=mid+arm*(width*.42)-ridge*(width*.28)
        # Retain the exact vertex colour and mobility at the branch fork.
        live.add([joint,left,mid,right,endpt],[(0,1,2),(0,2,3),(1,4,2),(2,4,3)],
                 [(.5,.014),(.02,.405),(.487,.405),(.98,.405),(.46,.94)],
                 [rgba[4],(*(rgb*.79),.42),(*(rgb*1.13),.42),(*(rgb*.96),.42),(*(rgb*1.19),.92)])
        return
    points=[joint,mid-arm*(width*.51),mid+arm*(width*.51),endpt]
    live.add(points,[(0,1,2),(2,1,3)],[(.5,.005),(0.,.49),(1.,.49),(.5,.995)],
             [(*(rgb*gain),weight) for gain,weight in ((.67,.33**2),(.82,.42),(.91,.42),(1.12,.92))])

    if shade is None: return
    # Broken drop shadows retain a gap under the lowest sprays. Each fan
    # casts a narrow tapered silhouette with a separate, angled spur.
    shade.add([origin+chord*.04,joint-w*(span*.235),joint+w*(span*.204),
               origin+chord*.946,mid+arm*(width*.275),endpt,mid-arm*(width*.24),joint],
              [(0,1,2),(2,1,3),(4,5,6),(6,7,4)])


for key,pieces in sorted(g.groups.items()):
    if taibai:
        if key!='Court_2_1': continue
        # Rank sprays by distance to the full walking segment in UE space.
        # Keep the existing Linglan offset, including its Y convention.
        ranked=[]
        stems=[]
        for p,q,_ in pieces:
            shift=g.terrace_offset(g.points[p.start:p.start+9].mean(axis=0))
            delta=V(shift) if shift is not None else V((0.,0.,0.))
            leaves=np.flatnonzero(g.materials[q])+q.start
            assert len(leaves)==768 and np.all(leaves[1::2]==leaves[::2]+1)
            stems.append((p,q,delta,leaves[::2]))
            for face in leaves[::2]:
                a=g.starts[face]
                x,y,z=g.points[g.loops[a:a+8]].mean(axis=0)+np.asarray(delta)
                distance=(x-min(3530,max(2180,x)))**2+(y+2330)**2+2*(z-1540)**2
                ranked.append((distance,face))
        assert len(stems)==10 and sum(d.length>0 for _,_,d,_ in stems)==1
        detailed={face for _,face in sorted(ranked)[:640]}
        live=Mesh()
        for p,q,delta,faces in stems:
            first=len(live.verts)
            wood(p,q,live,None)
            for face in faces:
                sprout(live,None,face,layered=face in detailed,compact=face not in detailed)
            if delta.length>0:
                live.verts[first:]=[V(v)+delta for v in live.verts[first:]]
        v=np.asarray(live.verts)*(1,-1,1)
        assert np.isfinite(v).all() and np.isfinite(live.colors).all()
        assert not ((v[:,0]>=1500)&(v[:,0]<=3980)&(v[:,1]>=1780)&(v[:,1]<=2880)).any()
        name='SM_Taibai'
        triangles=live.export(name,False)
        assert triangles==19700+640*32+3200*10
        manifest[name]=dict(trees=10,folded=640,compact=3200,triangles=triangles,
                            slots=['Bark','Spray'],bounds=[v.min(0).tolist(),v.max(0).tolist()])
        print('JC_TAIBAI_BAKE',manifest[name],flush=True)
        continue
    if langbai or zhongbai:
        if zhongbai and key!='Court_1_1': continue
        if xizhen and key!='Court_0_0': continue
        if langbai and key not in ('Court_0_0','Court_1_0'): continue
        # Coordinates here are still Blender Y, positive on the south bank.
        live=Mesh()
        trees=folds=short=0
        for p,q,_ in pieces:
            x,y,_=g.points[p.start:p.start+9].mean(axis=0)
            if key=='Court_0_0' and (x<-3740 or y<3500): continue
            trees+=1
            wood(p,q,live,None)
            leaves=np.flatnonzero(g.materials[q])+q.start
            assert len(leaves)==768 and np.all(leaves[1::2]==leaves[::2]+1)
            for face in leaves[::2]:
                # Preserve the attachment, shift detail towards reachable
                # branches below the upper crown and facing the gallery.
                _,by,bz=g.points[g.loops[g.starts[face]:g.starts[face]+8]].mean(axis=0)
                if zhongbai:
                    # North is negative Y here. At the height of the upper
                    # deck put raised spurs on the branches facing the player.
                    front=by>y+(136 if y< -4900 else -35) and 814<bz<1660
                else:
                    front=y<4800 and by<y+40 and 535<bz<1900
                sprout(live,None,face,layered=front,compact=not front)
                folds+=int(front)
                short+=int(not front)
        name=('SM_Xizhen_' if xizhen else 'SM_Shushao_' if shushao else 'SM_Zhongbai_' if zhongbai else 'SM_Langbai_')+key[6:]
        triangles=live.export(name,False)
        assert trees==(7 if zhongbai else 4 if key=='Court_0_0' else 8) and folds+short==384*trees
        assert triangles==trees*1970+(40 if xizhen else 24)*folds+10*short
        assert triangles<(7700 if xizhen else 7346)*trees
        if xizhen:
            assert folds==239 and triangles==30410
        v=np.asarray(live.verts)*(1,-1,1)
        assert np.isfinite(v).all() and np.isfinite(live.colors).all()
        manifest[name]=dict(trees=trees,folded=folds,compact=short,triangles=triangles,
                            slots=['Bark','Spray'],bounds=[v.min(0).tolist(),v.max(0).tolist()])
        print('JC_XIZHEN_BAKE' if xizhen else 'JC_SHUSHAO_BAKE' if shushao else 'JC_ZHONGBAI_BAKE' if zhongbai else 'JC_LANGBAI_BAKE',name,manifest[name],flush=True)
        continue
    if yunbai or dongbai:
        if key in (('Ridge_E0','Ridge_E1') if dongbai else ('West_0','West_1')):
            import yunbai as outer
            manifest.update(outer.build(key,pieces,Mesh(),wood,sprout,yinlin,cengbai,lingcui))
        continue
    if not key.startswith('Court_'): continue
    if west and not key.startswith('Court_0_'): continue
    live,shade=Mesh(),Mesh()
    # Assign complete trees without changing the original seeded growth order.
    sectors=[Mesh() for _ in range(3)] if west else []
    counts=[0]*3
    shoots=wood_count=0
    for p,q,_ in pieces:
        if west:
            x,y,_=g.points[p.start:p.start+9].mean(axis=0)
            sector=0 if abs(y)<3500 else 1 if x<-3740 else 2
            live=sectors[sector]
            counts[sector]+=1
        if linglan:
            start_live,start_shade=len(live.verts),len(shade.verts)
        wood_count+=wood(p,q,live,shade)
        leaves=np.flatnonzero(g.materials[q])+q.start
        assert len(leaves)==768 and np.all(leaves[1::2]==leaves[::2]+1)
        for face in leaves[::2]:
            sprout(live,shade,face,cezhi and sector==0)
            shoots+=1
        if linglan and key=='Court_2_1':
            # Match the trunk base, not an ordinal in the source mesh.
            base=g.points[p.start:p.start+9].mean(axis=0)
            shift=g.terrace_offset(base)
            if shift is not None:
                for batch,first in ((live,start_live),(shade,start_shade)):
                    delta=V(shift)
                    batch.verts[first:]=[V(v)+delta for v in batch.verts[first:]]
                print('JC_LINGLAN_ROOT',base*(1,-1,1),flush=True)
    suffix=key[6:]
    if linglan:
        # Generate all preceding sprays to preserve their random sequence.
        if suffix!='2_1': continue
        assert len(pieces)==10
        for batch,shadow,n in ((live,False,'SM_Linglan'),(shade,True,'SM_LinglanShade')):
            v=np.asarray(batch.verts)*(1,-1,1)
            overlap=(v[:,0]>=1500)&(v[:,0]<=3980)&(v[:,1]>=1780)&(v[:,1]<=2880)
            assert not overlap.any(),(n,int(overlap.sum()))
            count=batch.export(n,shadow)
            assert count==(18740 if shadow else 73460)
            manifest[n]=dict(trees=10,triangles=count,slots=['Bark'] if shadow else ['Bark','Spray'],
                             bounds=[v.min(axis=0).tolist(),v.max(axis=0).tolist()])
            print('JC_LINGLAN_BAKE',n,manifest[n],flush=True)
        continue
    if west:
        assert sum(counts)==len(pieces) and min(counts)>0
        for i,part in enumerate(sectors):
            if cezhi and i: continue
            name=f'SM_Cezhi_{suffix}' if cezhi else f'SM_Xibai_{suffix}_{i}'
            count=part.export(name,False)
            assert count==(11186 if cezhi else 7346)*counts[i]
            v=np.asarray(part.verts)*(1,-1,1)
            manifest[name]=dict(trees=counts[i],triangles=count,slots=['Bark','Spray'],
                                bounds=[v.min(axis=0).tolist(),v.max(axis=0).tolist()])
            print('JC_CEZHI_BAKE' if cezhi else 'JC_XIBAI_BAKE',name,manifest[name],flush=True)
        continue
    bright=live.export('SM_Baixi_'+suffix,False)
    dark=shade.export('SM_BaixiShade_'+suffix,True)
    manifest[suffix]=dict(trees=len(pieces),shoots=shoots,wood=wood_count,visible=bright,shade=dark)
    print('JC_BAIXI_BAKE',suffix,manifest[suffix],flush=True)
if linglan or taibai or lingcui:
    assert len(manifest)==(2 if linglan else 1)
    (out/'parts.json').write_text(json.dumps(manifest,indent=2)+'\n')
else:
    assert len(manifest)==(1 if xizhen or zhongbai else 4 if yinlin else 2 if langbai or dongbai or yunbai or cezhi else 6)
    assert sum(x['trees'] for x in manifest.values())==(4 if xizhen else 7 if zhongbai else 12 if langbai else 63 if dongbai else 18 if yunbai else 8 if cezhi else 33 if west else 71)
    (out/('parts.json' if zhongbai or langbai or dongbai or yunbai or west else 'tiles.json')).write_text(json.dumps(manifest,indent=2)+'\n')

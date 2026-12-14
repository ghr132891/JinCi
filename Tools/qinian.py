"""Shengmu Hall, north side. Curved cypress pair, in UE world centimetres.
blender -b --factory-startup --python-exit-code 1 -P Tools/qinian.py
-- --publish only when creating the editable source for the first time.
"""
from pathlib import Path
from random import Random
from math import sin,cos,tau,pi
from mathutils.bvhtree import BVHTree
import bpy
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import pilgrim_shapes as geo
from yuzhao import Stonework
from mathutils import Vector as V

Z=V((0,0,1))
uv={}
def radial(a):
    return V((cos(a),sin(a),0))

def curve(points,radii,count):
    ps=list(map(V,points))
    assert len(ps)==len(radii)
    for i in range(len(ps)-1):
        a,b,c,d=ps[max(i-1,0)],ps[i],ps[i+1],ps[min(i+2,len(ps)-1)]
        for k in range(count):
            t=k/count
            yield b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*(b-c)+d-a))),radii[i]*(1-t)+radii[i+1]*t
    yield ps[-1],radii[-1]

def timber(nodes,radii,phase,n=12,steps=3,gain=1.,bleach=False):
    """Parallel transport frames with continuous circumferential UVs.
    Broad lobes and fine fissures travel different distances down the trunk.
    """
    path,r=zip(*curve(nodes,radii,steps))
    base=V((1,0,0)) if abs((path[1]-path[0]).normalized().x)<.85 else V((0,1,0))
    dist=0.
    verts,faces,colors,coords=[],[],[],[]
    wide=n>=36
    tile=max(1,round(tau*r[len(r)//3]/86))
    vs=[]
    for i,p in enumerate(path):
        if i: dist+=(p-path[i-1]).length
        t=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
        v=t.cross(base).normalized()
        base=v.cross(t).normalized()
        d=dist*.012
        vs.append(dist/116+phase)
        for j in range(n):
            a=tau*j/n
            b=a+.092*d+.112*sin(d*.69+phase)+.038*sin(a*3+d)
            f1=sin(a*5+phase+1.23*sin(.62*d)+.69*sin(3*a+d))
            f2=cos(a*9-.5*sin(.6*d+phase)+.49*sin(3*a+phase))
            groove=pow(.5+.5*sin(14*a+.68*sin(d*1.52+3*a)+phase),4)
            flake=sin(29*a+phase+d*1.07)
            swell=1+.086*f1+.052*f2-.094*groove+.021*flake
            if not wide:swell=1+.049*f1+.032*f2
            pos=p+(base*cos(b)+v*(.91*sin(b)))*swell*r[i]
            verts.append(pos)
            sun=.95+.11*f1+.11*f2-.23*groove+.071*flake+.05*sin(.057*dist+phase)
            hue=geo.colour('AD8463' if wide else '937155')
            # Lighter strips of bare sapwood on old limbs and lichen near soil.
            bare=.5+.5*cos(2*a+.26*sin(d*.92)+phase)
            if bleach or (wide and bare>.97 and 290<pos.z<865 and sin(a+phase)>.05):
                hue=geo.colour('C9A788')
            if pos.z<250+33*sin(3*a+phase) and cos(4*a+phase+.7*d)>.18:
                hue=geo.colour('747047')
            occl=.52+.48*min(1.,max(0.,(pos.z-149.)/78))
            colors.append(geo.value(hue,sun*gain*occl))
    offset=len(geo.faces)
    scale=tile/n
    for k in range(len(path)-1):
        for j in range(n):
            a,b=k*n+j,k*n+(j+1)%n
            faces.append((a,b,b+n,a+n))
            u0,u1=scale*j+phase,scale*(j+1)+phase
            coords.append([(u0,vs[k]),(u1,vs[k]),(u1,vs[k+1]),(u0,vs[k+1])])
    for k in (0,len(path)-1):
        ring=list(range(k*n,k*n+n))
        if not k:ring.reverse()
        faces.append(ring)
    geo.add(verts,faces,geo.colour('938068'),'Rind')
    # Store smooth occlusion at each corner, including both sides of UV seams.
    for idx,face in enumerate(faces):
        palette={tuple(verts[i]):colors[i] for i in face}
        geo.paints[offset+idx]=(lambda x,y,z,p=palette:p[(x,y,z)],'Rind')
        if idx<len(coords):uv[offset+idx]=coords[idx]
    return path

def scar(g,pos,axis,w,h,seed,surface=None):
    # A hollow old branch scar. Concentric lips stand proud of the split wood.
    out=V(axis).normalized()
    u=Z.cross(out).normalized()
    v=out.cross(u)
    old=None
    for k,(rad,depth,tint) in enumerate([(1.25,-.41,'765039'),(1.04,.08,'926B4C'),
                       (.89,.23,'B89067'),(.72,.18,'966849'),(.65,.045,'523A28'),
                       (.46,-.02,'39291E'),(.26,-.015,'281F16'),(.03,-.01,'231C15')]):
        loop=[]
        for j in range(23):
            a=j*tau/23
            s=rad*(1+.103*sin(3*a+seed)+.053*cos(6*a-seed))
            anchor=V(pos)+w*u*(s*cos(a)+.19*s*sin(a))+v*h*s*sin(a)
            if surface:
                hit=surface.ray_cast(anchor+out*65,-out,128)[0]
                assert hit is not None
                anchor=hit+out*(2.1+.042*w+3.2*max(0.,1-rad))
            loop.append(anchor+out*(depth+.022*sin(3*a+seed))*w)
        if old:
            g.add(old+loop,[(j,(j+1)%23,(j+1)%23+23,j+23) for j in range(23)],tint,'Rind')
        old=loop
    g.add(old,[tuple(range(23))],'211B17','Rind')

def bole(g):
    r=Random(6813)
    # Root coordinates match the original garden model. The lower elbow
    # spans an open arch before settling against the straighter second tree.
    elder=timber([(4670,4350,86),(4670,4317,210),(4652,4233,328),
                  (4569,4030,463),(4560,3810,538),(4604,3600,603),
                  (4621,3390,718),(4551,3197,831),(4465,3070,1050),
                  (4453,2901,1220),(4549,2818,1351),(4510,2790,1534),(4484,2731,1713)],
                 [166,131,104,90,82,80,76,64,51,40,36,22,6],1.31,92,8)
    young=timber([(4642,3290,91),(4641,3294,208),(4687,3334,391),(4709,3364,620),
                  (4724,3394,760),(4776,3503,985),(4855,3417,1180),(4807,3302,1500)],
                 [93,74,52,46,39,30,21,6],3.91,57,7,.81)
    surface=BVHTree.FromPolygons(geo.verts,geo.faces)
    for center,factor in ((V((4668,4321,160)),1.),(V((4642,3290,160)),.64)):
        for k in range(10):
            a=.22+k*tau/10+r.uniform(-.12,.12)
            forward=radial(a)*factor
            cross=Z.cross(forward)
            end=center+forward*r.uniform(239,339)+cross*r.uniform(-57,69)
            end.z=141
            start=center+forward*24+Z*factor*r.uniform(69,130)-V((9,54,0))*factor
            one=center+forward*r.uniform(99,136)+cross*r.uniform(-26,21)+Z*factor*r.uniform(18,48)
            two=one.lerp(end,.46)+cross*r.uniform(-48,44)
            two.z=r.uniform(158,177)
            timber([start,one,two,end,end+forward*52-Z*8],[factor*x for x in (30,33,19,9,1)],a,15,4,.87)
            q=two.lerp(end,.36)
            timber([two,q+cross*43,q+cross*90+forward*66-Z*22],[12*factor,6*factor,.8],a,8,3,.83)
    # Old stubs and dead forks are deliberately sparse on the near side.
    timber([elder[24],(4489,4020,504),(4417,4031,581),(4390,4090,608)],
           [36,27,19,11],.9,25,4,1.,True)
    timber([(4424,4026,575),(4391,3988,609),(4363,3980,665)],[11,8,2.4],4,11,3,.91,True)
    timber([elder[42],(4593,3591,697),(4552,3655,763),(4556,3739,828),(4513,3777,833)],
           [27,21,14,9,3.4],5,20,3,.83,True)
    scar(g,(4388,4091,609),(-.61,.72,.34),9,10,.7)
    scar(g,(4479,3801,545),(-1,.08,.22),21,30,.7,surface)
    scar(g,(4547,4220,337),(-1,-.24,.22),18,31,1.9,surface)
    scar(g,(4621,3350,398),(-1,-.16,.06),12,18,.2,surface)
    tips=[]
    # Wide asymmetric forks, left open below the arch and toward the eaves.
    for chain,start,stop,density in [(elder,40,95,24),(young,22,48,13)]:
        for k in range(density):
            f=k/(density-1)
            origin=chain[round(start+(stop-start)*f)]
            phi=2.39996*k+r.uniform(-.48,.45)+(.64 if chain==young else .11)
            ray,sw=radial(phi),radial(phi+pi/2)
            span=r.uniform(332,590)*(1-.38*f)
            end=origin+ray*span+Z*r.uniform(71,195)
            end.x=min(max(4190,end.x),5390)
            end.y=min(max(2540,end.y),4620)
            end.z=max(800,end.z)
            knee=origin.lerp(end,.44)+sw*r.uniform(-59,69)+Z*r.uniform(-64,51)
            elbow=origin.lerp(end,.73)+sw*r.uniform(-37,51)+Z*r.uniform(-44,52)
            w=(1-.62*f)*r.uniform(17,31)
            ax=timber([origin,knee,elbow,end],[w,.66*w,.39*w,3.2],phi,10,3,.9)
            if k in (0,7):
                timber([ax[6],ax[7]+sw*43+Z*28,ax[8]+sw*86+Z*37],[6,4,1.3],phi,6,2,.9,True)
                continue
            tips.append((end,phi,r.uniform(.86,1.24)))
            for i in (4,6,8):
                a=phi+r.uniform(.5,1.62)*(-1 if i==6 else 1)
                head=ax[i]+radial(a)*r.uniform(99,208)+Z*r.uniform(57,166)
                head.x=max(4170,min(head.x,5420))
                head.y=max(2510,min(head.y,4670))
                head.z=min(1820,max(759,head.z))
                g.tube([ax[i],ax[i].lerp(head,.49)-Z*r.uniform(7,41),head],
                       [8.7,5.2,1.3],'78543B','Rind',6)
                tips.append((head,a,r.uniform(.72,1.19)))
    # A secondary fork rising from the exposed elbow. Leave breathing
    # room around the bleached stump and the small opening below it.
    branch=timber([elder[33],(4692,3750,687),(4735,4018,788),(4653,4276,841),
                   (4694,4535,965)],[32,25,21,14,3.1],1.83,15,4,.94)
    for j in range(4,17):
        a=.78+(-1 if j%2 else 1)*r.uniform(.55,1.76)
        end=branch[j]+radial(a)*r.uniform(114,225)+Z*r.uniform(74,209)
        end.y=min(end.y,4580)
        end.z=max(755.,end.z)
        knee=branch[j].lerp(end,.46)-Z*18
        knee.z=max(752.,knee.z)
        timber([branch[j],knee,end],[12,7,1.3],a,8,2,.84)
        tips.append((end,a,r.uniform(.73,1.)))
        tips.append((knee,a+.79,.67))
    return tips

def hummock(g):
    r=Random(626)
    for cx,cy,scale in [(4670,4350,1.),(4640,3280,.8)]:
        layers=[]
        for z,width in [(139,362),(154,263),(169,175),(182,89)]:
            row=[]
            for k in range(49):
                a=k*tau/49
                reach=width*scale*(1+.112*sin(7*a)+.083*sin(3*a+.5)+r.uniform(-.05,.05))
                row.append((cx+cos(a)*reach,cy+sin(a)*reach,z+r.uniform(-3,3)))
            layers.append(row)
        for idx in range(3):
            colors=[r.choice(('454029','514C32','5B4D34','514832','584C36')) for _ in range(49)]
            g.add(layers[idx]+layers[idx+1],[(k,(k+1)%49,(k+1)%49+49,k+49) for k in range(49)],
                  lambda k:colors[k],'Earth')
        # Snap undergrowth to the hummock. Small stones sit partly in
        # the earth, with the lowest rim broken up by grass and fallen tips.
        patch=BVHTree.FromPolygons(geo.verts,geo.faces)
        def soil(a,d):
            p=V((cx,cy,300))+radial(a)*d*scale
            hit=patch.ray_cast(p,-Z,192)[0]
            p.z=max(150.,hit.z if hit else 150.)
            return p
        loose=Random(cx+cy)
        for j in range(94):
            a=loose.uniform(0,tau)
            p=soil(a,loose.uniform(192,318))
            if j%3==0:
                g.ell(p-Z*1.4,(loose.uniform(5,15),loose.uniform(4,10),loose.uniform(3,7)),
                      loose.choice(('938869','847A6C','776750','6E7647')),'Earth',6,3)
            for k in range(4):
                phi=loose.uniform(0,tau)
                ray=radial(phi)
                u=Z.cross(ray)*loose.uniform(.5,1.4)
                tip=p+ray*loose.uniform(8,22)+Z*loose.uniform(3,12)
                half=p.lerp(tip,.54)+Z*3
                g.add([p-Z,half-u,tip,half+u],[(0,1,2,3)],
                      loose.choice(('827037','7D893B','C6A365','6F8439','B3A560')),'Sedge')
        for j in range(12):
            a=loose.uniform(0,tau)
            p=soil(a,loose.uniform(182,263))-Z
            for k in range(4):
                ang=a+k*2.4
                axis=radial(ang)
                side=Z.cross(axis)
                reach=loose.uniform(26,57)
                stem=[p+axis*(reach*t)+Z*(reach*(1.14*t-.78*t*t)) for t in (0,.2,.4,.6,.8,1)]
                g.tube(stem,[.51,.44,.32,.22,.15,.1],'627139','Earth',3)
                for l in range(1,6):
                    root=stem[l]
                    for s in (-1,1):
                        w=(7-l)*reach*.064
                        tip=root+(axis*.49+side*s)*w+Z*.25*w
                        half=root.lerp(tip,.45)+Z*1.7
                        g.add([root,half-axis*w*.18,tip,half+axis*w*.18],[(0,1,2,3)],
                              loose.choice(('75823E','667A38','8C9949','94A652')),'Sedge')
        for i in range(114):
            a=r.uniform(0,tau)
            d=r.uniform(118,283)
            p=soil(a,d)-Z*1.7
            if i%4==0:
                g.ell(p,(r.uniform(11,29),r.uniform(10,25),r.uniform(6,15)),
                      r.choice(('797352','566036','494B29','645C48')),'Earth',8,4)
            else:
                for k in range(7):
                    phi=r.uniform(0,tau)
                    point=p+radial(phi)*r.uniform(15,31)+Z*r.uniform(12,47)
                    v=radial(phi+pi*.5)*r.uniform(.89,2.74)
                    mid=p.lerp(point,.55)+Z*7
                    g.add([p,mid-v,mid+Z*2,mid+v,point],
                          [(0,1,2),(2,3,0),(2,1,4),(3,2,4)],
                          r.choice(('687838','8D8D44','596433','5C733C','98924A')),'Sedge')

def studio():
    # Attach the original project's packed images after export. No local
    # Saved/ textures or paths are needed when opening the standalone blend.
    images={}
    with bpy.data.libraries.load(str(geo.root/'Art/JinCi_Detail.blend'),link=False) as (src,dst):
        dst.images=[name for name in src.images if name.startswith(('T_Bark_C.','T_Bark_N.','T_Spray.'))]
    for img in dst.images:
        assert img.packed_file
        images[img.name.split('.')[0]]=img
    for key in ('Rind','Spray'):
        mat=geo.slots[key]
        tree=mat.node_tree
        def add(kind,x,y):
            n=tree.nodes.new('ShaderNode'+kind)
            n.location=(x,y)
            return n
        def link(a,i,b,j):
            tree.links.new(a.outputs[i],b.inputs[j])
        bs=tree.nodes.get('Principled BSDF')
        vc=next(n for n in tree.nodes if n.type=='VERTEX_COLOR')
        vc.location=(-1120,490)
        base=add('TexImage',-1120,293)
        base.image=images['T_Spray' if key=='Spray' else 'T_Bark_C']
        mix=add('MixRGB',-606,275)
        mix.blend_type='MULTIPLY'
        mix.inputs[0].default_value=.67 if key=='Spray' else 1.
        link(vc,'Color',mix,1)
        link(base,'Color',mix,2)
        link(mix,'Color',bs,'Base Color')
        if key=='Spray':
            mat.surface_render_method='DITHERED'
            link(base,'Alpha',bs,'Alpha')
            bs.inputs['Roughness'].default_value=.78
        else:
            link(base,'Alpha',bs,'Roughness')
            normal=add('TexImage',-1120,-152)
            normal.image=images['T_Bark_N']
            inv=add('VectorMath',-782,-210)
            inv.operation='MULTIPLY_ADD'
            inv.inputs[1].default_value=(1.,-1.,1.)
            inv.inputs[2].default_value=(0.,1.,0.)
            nm=add('NormalMap',-502,-188)
            nm.inputs['Strength'].default_value=.81
            link(normal,'Color',inv,0)
            link(inv,'Vector',nm,'Color')
            link(nm,'Normal',bs,'Normal')
    s=geo.scene
    s.world=bpy.data.worlds.new('Courtyard skylight')
    s.world.color=(.58,.70,.85)
    bpy.ops.object.light_add(type='SUN',location=(2750,-1550,3050))
    sun=bpy.context.object
    sun.data.energy=4.9
    sun.data.angle=.026
    sun.data.color=(1.,.807,.609)
    sun.rotation_euler=V((.779,-.525,-.342)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add(location=(2010,-3370,732))
    s.camera=bpy.context.object
    s.camera.data.angle=1.38
    s.camera.data.clip_end=20000
    s.camera.rotation_euler=(V((4600,-3590,1060))-s.camera.location).to_track_quat('-Z','Y').to_euler()
    s.cycles.transparent_max_bounces=24
    s.cycles.samples=32
    s.render.resolution_x,s.render.resolution_y=1600,1000
    bpy.ops.object.select_all(action='DESELECT')

if __name__=='__main__':
    import qinian_fronds
    out=geo.root/'Saved/QiNian/mesh'
    out.mkdir(parents=True,exist_ok=True)
    master=geo.root/'Art/JinCi_Qinian.blend' if '--publish' in sys.argv else out/'study.blend'
    if '--publish' in sys.argv and master.exists():raise FileExistsError(master)
    for name in ('Rind','Twig','Spray','Earth','Sedge'):
        mat=geo.slots['Silk'].copy()
        mat.name=name
        geo.slots[name]=mat
    g=Stonework()
    geo.joint('QinianBole',(0,0,0))
    tips=bole(g)
    print('JC_BAIFAN',len(tips))
    geo.joint('QinianSprays',(0,0,0))
    qinian_fronds.build(g,tips)
    geo.joint('QinianEarth',(0,0,0))
    hummock(g)
    info,objects=geo.export_meshes('SM_',out,sharp_angle=.94,
                                  corner_uv=lambda part,i:uv.get(i) if part=='QinianBole' else qinian_fronds.uv.get(i) if part=='QinianSprays' else None)
    studio()
    for a in bpy.context.screen.areas:
        if a.type=='VIEW_3D':
            s=a.spaces.active
            s.overlay.show_floor=False
            s.shading.color_type='VERTEX'
            s.shading.type='MATERIAL'
            s.overlay.show_overlays=False
            s.clip_end=20000
            s.region_3d.view_location=(4600,-3570,854)
            s.region_3d.view_distance=3360
            s.region_3d.view_rotation=V((1,-.29,-.15)).to_track_quat('-Z','Y')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True)
    print('JC_QINIAN_SOURCE',sum(m['triangles'] for m in info.values()),master)

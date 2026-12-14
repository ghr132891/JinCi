"""Author editable UE material graphs. No editor renderer required."""
import sys
from pathlib import Path
import unreal as u
sys.path.insert(0,str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
from surface_import import root, al, folder, tools, detail
mel=u.MaterialEditingLibrary
M=folder+'/Materials'
def node(kind,x,y,**kw):
    n=mel.create_material_expression(mat,getattr(u,'MaterialExpression'+kind),x,y)
    for k,v in kw.items():n.set_editor_property(k,v)
    return n
def wire(a,b,pin,channel=''):
    assert mel.connect_material_expressions(a,channel,b,pin),(a,b,pin,mel.get_material_expression_input_names(b))
def output(a,pin,channel=''):
    assert mel.connect_material_property(a,channel,getattr(u.MaterialProperty,'MP_'+pin))
def code(title,source,x,y,width=3,**inputs):
    args=[]
    for k in inputs:
        a=u.CustomInput()
        a.set_editor_property('input_name',k)
        args.append(a)
    n=node('Custom',x,y,description=title,code=source,inputs=args,
           output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(width)))
    for k,t in inputs.items():
        if isinstance(t,tuple):wire(t[0],n,k,t[1])
        else:wire(t,n,k)
    return n
def sample(name,x,y,uv=None):
    location=folder
    if detail and name not in ('Spray','Court','Bark_C','Bark_N'):location='/Game/Courtyard'
    tex=u.load_asset(location+'/Textures/T_'+name)
    assert tex,name
    mode='NORMAL' if name.endswith('_N') else 'LINEAR_COLOR' if name.endswith('_C') else 'COLOR'
    n=node('TextureSample',x,y,texture=tex,sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+mode))
    if uv:wire(uv,n,'UVs')
    return n
def scalar(value,pin,y):
    output(node('Constant',-240,y,r=value),pin)
def start(name):
    global mat
    label='M_'+name
    if al.does_asset_exist(M+'/'+label):
        mat=u.load_asset(M+'/'+label)
        mel.delete_all_material_expressions(mat)
    else:mat=tools.create_asset(label,M,u.Material,u.MaterialFactoryNew())
    mat.set_editor_property('two_sided',name!='Spring')
def finish():
    assert al.save_loaded_asset(mat,False)
    u.log('JC_MATERIAL '+mat.get_name())
def water():
    start('Spring')
    pos=node('WorldPosition',-2060,-110)
    view=node('CameraVectorWS',-2060,120)
    time=node('Time',-2060,380)
    a=code('Broad current','return P.xy/1020 + Sec*float2(.011,-.004);',-1750,-450,2,P=pos,Sec=time)
    b=code('Cross ripples','return float2(P.x+P.y,P.y-P.x)/557 + Sec*float2(-.017,.013);',-1750,420,2,P=pos,Sec=time)
    A=sample('Spring_N',-1440,-450,a)
    B=sample('Spring_N',-1440,420,b)
    normal=code('Wind on the spring','return normalize(float3(Fine.xy*.19+Broad.xy*.35,1));',-1150,360,Fine=B,Broad=A)
    output(normal,'NORMAL')
    # Intersect a reflected ray with the rectangular shore and project onto the captured hemisphere.
    uv=code('Pond parallax',"""
float3 ray=reflect(-Eye,normalize(float3(Wave.xy*.58,1)));
float2 dist=(float2(3390,3510)-sign(ray.xy)*P.xy)/max(abs(ray.xy),.0001);
float3 hit=P+min(dist.x,dist.y)*ray;
return float2(.5+atan2(hit.y,hit.x)*.15915494,1-atan2(max(1.,hit.z-134.),max(1.,length(hit.xy)))*.63661977);
""",-910,-460,2,P=pos,Eye=view,Wave=normal)
    env=sample('Court',-650,-440,uv)
    reflection=code('Grazing reflection',"""
float ndv=saturate(dot(Eye,Wave));
float fres=.16+.49*pow(1-ndv,3.);
float bank=saturate((P.z+120)/245.);
return Panorama*float3(.72,.94,.98)*fres*bank;
""",-325,-370,Panorama=env,Eye=view,Wave=normal,P=pos)
    output(reflection,'EMISSIVE_COLOR')
    base=code('Mineral green',"""
float edge=smoothstep(2550,3020,max(abs(P.x),abs(P.y)));
return lerp(float3(.008,.038,.033),float3(.033,.085,.056),edge)*(.96+Wave.y*1.6);
""",-460,-50,Wave=normal,P=pos)
    output(base,'BASE_COLOR')
    scalar(.16,'ROUGHNESS',280)
    scalar(.028,'SPECULAR',430)
    finish()
def plants():
    start('Spray')
    mat.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
    mat.set_editor_property('opacity_mask_clip_value',.34)
    tex=sample('Spray',-1040,-310)
    vc=node('VertexColor',-1040,98)
    c=code('Cypress sprays','return LeafTint.rgb*Sprig.rgb*float3(1.18,1.04,2.49);',-540,-190,LeafTint=vc,Sprig=tex)
    output(c,'BASE_COLOR')
    output(tex,'OPACITY_MASK','A')
    output(code('Light transmission','return C*.162;',-290,260,C=c),'EMISSIVE_COLOR')
    scalar(.77,'ROUGHNESS',80)
    finish()
    start('Ridge')
    output(code('Aerial perspective','return C.rgb*float3(1.54,1.13,1.26);',-352,-65,C=node('VertexColor',-690,-65)),'BASE_COLOR')
    output(code('Mountain mist','return float3(.081,.105,.14)*smoothstep(8700.,27400.,P.x);',-327,230,P=node('WorldPosition',-680,218)),'EMISSIVE_COLOR')
    scalar(.91,'ROUGHNESS',85)
    finish()
    start('Leaf')
    output(node('VertexColor',-450,-70),'BASE_COLOR')
    scalar(.81,'ROUGHNESS',100)
    finish()

def solids():
    # World projection for gameplay primitives, local UVs for the carved meshes.
    types={'Limestone':('Limestone','Pigment.rgb*float3(1.12,1.18,1.27)'),
           'Timber':('Timber','Pigment.rgb*1.13'),
           'Lacquer':('Lacquer','Pigment.rgb*1.59'),
           'Scroll':('Scroll','float3(.72,1.23,1.46)'),
           'Gilt':('Glaze','Pigment.rgb*1.5'),
           'Earthen':('Earthen','Pigment.rgb*1.49'),
           'Glaze':('Glaze','Pigment.rgb*float3(1.45,1.08,.91)'),
           'Plaster':('Limestone','float3(.69,.627,.516)'),
           'Bank':('Limestone','float3(.51,.48,.43)'),
           'Silt':('Silt','float3(.71,.76,.71)'),
           'Coping':('Earthen','float3(.11,.129,.138)'),
           'Posts':('Lacquer','float3(.34,.072,.038)'),
           'Boards':('Timber','float3(.21,.081,.045)')}
    if detail:
        types.update(Earthen=('Earthen','Pigment.rgb*float3(1.05,1.13,1.26)'),
                     Carved=('Timber','Pigment.rgb*float3(.84,.862,.882)'),
                     Bark=('Bark','Pigment.rgb*float3(1.11,1.18,1.24)'),
                     Fringe=('Timber','Pigment.rgb*1.64'))
    for name,(kind,tint) in types.items():
        start(name)
        world=name in ('Plaster','Bank','Silt','Coping','Posts','Boards')
        pos=node('WorldPosition',-1670,-70)
        if world:
            uv=code('Surface projection',"""
float3 a=abs(normalize(cross(ddx(P),ddy(P))));
float2 q=a.z>.55?P.xy:float2(a.x>a.y?P.y:P.x,-P.z);
return q/214.;
""",-1350,420,2,P=pos)
        else:uv=node('TextureCoordinate',-1320,405)
        sample1=sample(kind+'_C',-970,-345,uv)
        normal=sample(kind+'_N',-620,540,uv)
        output(normal,'NORMAL')
        src='float3 base=Grain.rgb*('+tint+');\n'
        src+="""
float air=sin(dot(P.xy,float2(.0053,.0037))+P.z*.0092)+.57*sin(P.x*.017-P.y*.008+P.z*.004);
base*=.96+.078*air;
"""
        if kind=='Limestone':
            src+="""
float stain=Large.r*.6+Grain.r*.4;
base=base*.54+Large.rgb*.23*base/max(.16,Grain.r)+base*.23*.54/max(.17,Grain.r);
float damp=1-smoothstep(-180.,116.,P.z+air*39.+(stain-.48)*335.);
float alga=saturate(damp*.51+air*.147+(.49-stain)*1.64-.23);
base*=lerp(float3(1,1,1),float3(.59,.63,.64),damp);
base=lerp(base,base*float3(.48,.71,.36),alga);
"""
        if name in ('Bank','Plaster'):
            src+="""
float2 m=Plane*214./float2(114.,49.);
m.x+=.5*fmod(abs(floor(m.y)),2.);
float2 gap=abs(frac(m+.5)-.5)*float2(114.,49.);
float seam=min(gap.x,gap.y);
float joint=1-smoothstep(.32,1.48,seam);
float salt=.88+.12*sin(dot(floor(m),float2(71.13,39.77)));
"""
            if name=='Bank':src+='base*=salt*(1-joint*.62);'
            else:src+='base*=lerp(1.,salt*(1-joint*.49),1-smoothstep(174.,356.,P.z+65.*air));'
        if kind=='Lacquer':src+='base*=.94+.06*saturate((P.z-140.)/140.);'
        args=dict(P=pos,Grain=sample1)
        if kind=='Limestone':
            large_uv=code('Mineral layers','return float2(.265*UV.x+.178*UV.y,-.178*UV.x+.265*UV.y);',-1250,-710,2,UV=uv)
            args['Large']=sample('Limestone_C',-929,-740,large_uv)
        if 'Pigment' in tint:args['Pigment']=node('VertexColor',-946,168)
        if name in ('Plaster','Bank'):args['Plane']=uv
        rgb=code('Exposure and waterline',src+'\nreturn saturate(base);',-520,-230,**args)
        if detail and not world:
            # Alpha stores short-range visibility from the joined mesh, preserving larger sun shadows.
            vert=node('VertexColor',-934,390)
            vv=code('Crevice visibility','return clamp(A,.27,1.);',-595,369,1,A=(vert,'A'))
            output(vv,'AMBIENT_OCCLUSION')
            base=code('Weather in recesses','return C*(.51+.49*V);',-239,-248,C=rgb,V=vv)
            output(base,'BASE_COLOR')
            if kind in ('Timber','Lacquer','Scroll','Glaze','Bark','Earthen'):
                bounce=code('Diffuse light returned by the court',
                            'return C*float3(.148,.154,.167)*V;',-248,502,C=base,V=vv)
                output(bounce,'EMISSIVE_COLOR')
        else:
            output(rgb,'BASE_COLOR')
        if kind=='Limestone':
            rough=code('Wet stone','return lerp(.31,R,smoothstep(57.,161.,P.z));',-310,75,1,
                       P=pos,R=(sample1,'A'))
            output(rough,'ROUGHNESS')
        else:output(sample1,'ROUGHNESS','A')
        if name=='Gilt':scalar(.38,'METALLIC',255)
        finish()
    if detail:lanterns()

def lanterns():
    start('Silk')
    p=node('WorldPosition',-1400,0)
    eye=node('CameraVectorWS',-1430,265)
    face=node('PixelNormalWS',-1460,-260)
    # A slub weave with a darker double hem. The warm core suggests transmission through silk.
    c=code('Lac and saffron on woven silk', '''float h=(P.z-642.)/39.;
float3 centre=float3(3060.,sign(P.y)*(abs(P.y)<800?564.:abs(P.y)<1280?1042.:1520.),642.);
float az=atan2(P.y-centre.y,P.x-centre.x);
float weave=.024*sin(9.*P.z)*sin(391.*az);
float pleats=.86-.12*cos(20.*az)-.045*cos(40.*az);
float band=1.-.49*smoothstep(.76,.92,abs(h));
return lerp(float3(.63,.071,.018),float3(.37,.015,.004),saturate(.8*h*h))*(pleats+weave)*band;''',-955,-174,P=p)
    output(c,'BASE_COLOR')
    glow=code('Soft light behind the ribs','''float h=(P.z-642.)/42.;
float rim=abs(dot(N,Eye));
return C*float3(.8,1.37,1.16)*(.27+.73*rim)*saturate(1-h*h);''',-477,256,C=c,N=face,Eye=eye,P=p)
    output(glow,'EMISSIVE_COLOR')
    scalar(.68,'ROUGHNESS',-25)
    scalar(.17,'SPECULAR',120)
    finish()

if __name__=='__main__':
    water()
    plants()
    solids()

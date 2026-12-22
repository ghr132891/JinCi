"""Four converging runnels in the exposed YuZhao bed. Read-only unless missing."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0,str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import surface_materials as g


def build(layout=None,*,arch=False,tracks=False,pools=False,stair=False):
    assert g.detail,'Use -JinCiDetail for the courtyard panorama'
    edition='Qianhen' if layout is not None else 'Zemai'
    reflection='return lerp(trail,surface,Sheet);'
    if arch:
        assert layout is not None
        from gongying import reflection
        edition='Gongying'
    g.M='/Game/'+edition
    if tracks:
        assert arch
        edition='Nizong'
    if pools:
        assert tracks
        from chihen import bank,glint
        edition='Chihen'
        marker='[branch] if (support*wet>.001)'
        assert reflection.count(marker)==1
        reflection=reflection.replace(marker,glint+marker)
    if stair:
        assert pools
        import jieyi
        edition='Jieyi'
        bank+=jieyi.bank
        reflection=reflection.replace(marker,jieyi.glint+marker)
    g.start(edition+'Bed')
    g.mat.set_editor_property('two_sided',False)
    pos=g.node('WorldPosition',-2190,-176)
    level=g.node('ScalarParameter',-1850,-1046,parameter_name='Waterline',default_value=125.)
    eye=g.node('CameraVectorWS',-1570,775)
    time=g.node('Time',-2190,636)
    uv=g.code('Bed in centimetres','return P.xy/214.;',-1880,-372,2,P=pos)
    macro=g.code('Rotated sediment banks','return float2(.19*UV.x+.11*UV.y,.19*UV.y-.11*UV.x);',
                 -1610,-772,2,UV=uv)
    fine=g.sample('Silt_C',-1340,-339,uv)
    broad=g.sample('Silt_C',-1339,-752,macro)
    norm=g.sample('Silt_N',-1340,12,uv)
    drift=g.code('Short capillary ripples','return P.xy/271.+float2(.018,-.010)*Sec;',
                 -1834,422,2,P=pos,Sec=time)
    wave=g.sample('Spring_N',-1350,387,drift)
    # The two axes cross between the bridge piers. The residual film breaks
    # around high grains. Its footprint is fixed even while surface ripples move.
    extra={}
    runoff_inputs={}
    if layout is not None:
        coords=g.code('60 m court footprint','return P.xy/6000.+.5;',-1850,-1460,2,P=pos)
        packed=g.node('TextureSample',-1420,-1350,texture=layout,
                      sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        g.wire(coords,packed,'UVs')
        extra=dict(Field=packed,Contact=(packed,'A'))
        runoff_inputs=dict(Field=packed)
        course="""
float rim=Field.r*512.-192.+lo*102.+grit*20.;
float pit=Field.g*2.-1.;
"""
        lag='(Field.b*2.-1.)'
    else:
        course="""
float2 drift=sin(p.xx*float2(.0052,.0064)+float2(.31,-.72))*float2(87.,72.);
float2 bend=sin(p.xx*float2(.014,.012)+p.yy*.003)*26.;
float2 course=p.yy-p.xx*float2(.76,-.86)-drift-bend;
float d=min(abs(course.x),abs(course.y))*.78;
float span=75.+27.*sin(.012*p.y+.0041*p.x)+21.*cos(p.x*.0075-p.y*.013);
float rim=d-span+lo*102.+grit*20.;
float pit=sin(.008*p.x+.006*p.y);
"""
        lag='sin(.0061*P.x-.0047*P.y)'
    shade="""
// Attenuate the wet glint under the pebbles and clustered roots.
film*=1.-.72*Contact;
base*=1.-.44*Contact;
""" if layout is not None else ''
    if pools:
        shade+=bank
    bed=g.code('Four shallows, exposed gravel and damp banks',"""
float2 p=P.xy;
float lo=(Large.g-.17)*2.7+(L-.43)*.61;
float grit=(Grain.g-.17)*1.9+(R-.43)*.68;
"""+course+"""
float reach=1.-smoothstep(2400.,2980.,max(abs(p.x),abs(p.y))+lo*220.);
float pocket=1.-smoothstep(-.54,-.24,lo+.12*pit);
float water=max(1.-smoothstep(-17.,4.,rim),pocket*.79)*reach;
float pebbles=smoothstep(.46,.67,R+Grain.g*.19);
float film=water*(1.-.79*pebbles);
float bank=1.-smoothstep(5.,105.,abs(rim));
float damp=max(water,(1.-smoothstep(-12.,125.,rim))*.85)*reach;
float3 base=Grain.rgb*float3(.71,.76,.71)*clamp(.99+lo*.59,.62,1.31);
base*=lerp(float3(1.,1.,1.),float3(.63,.74,.72),damp);
base+=float3(.078,.065,.042)*bank*reach*pebbles;
"""+shade+"""
float3 channel=base*float3(.38,.65,.72)+float3(.013,.051,.052);
return float4(lerp(base,channel,film),film);
""",-956,-430,4,P=pos,Grain=fine,R=(fine,'A'),Large=broad,L=(broad,'A'),**extra)
    # The engine's opaque pond passes below the flat bed in a single frame.
    # Delay drainage locally until the smaller hollows have released the film.
    runoff=g.code('Last sheet of water',"""
float height=32.+clamp((.17-Large.g)*191.+(.43-L)*62.+(.41-R)*38.,-25.,44.);
height+=12.*"""+lag+"""+14.*Bed.a;
return 1.-smoothstep(max(0.,height-20.),height+32.,-700.-Level);
""",-885,-868,1,P=pos,Level=level,Large=broad,L=(broad,'A'),R=(fine,'A'),Bed=bed,**runoff_inputs)
    marks={}
    roughness='return lerp(clamp(.14+R,.29,.84),.143,max(Bed.a,Sheet));'
    normal='return normalize(lerp(G,float3(.27*W.xy,1.),max(Bed.a,Sheet)));'
    if tracks:
        from nizong import stamps
        impact,bed=stamps(g,u,pos,bed,runoff,fine)
        marks=dict(Mark=impact)
        roughness='return lerp(clamp(.14+R,.29,.84),.143,max(max(Bed.a,Sheet),Mark.z*.84));'
        normal='return normalize(lerp(G,float3(.27*W.xy,1.),max(Bed.a,Sheet))+float3(Mark.xy,0.));'
    g.output(g.code('Bed colour','return lerp(Bed.rgb,float3(.027,.082,.073),Sheet);',
                    -465,-567,Bed=bed,Sheet=runoff),'BASE_COLOR')
    g.output(g.code('Wet film',roughness,
                    -442,-308,1,R=(fine,'A'),Bed=bed,Sheet=runoff,**marks),'ROUGHNESS')
    n=g.code('Stone and wave normals',normal,
             -813,67,G=norm,W=wave,Bed=bed,Sheet=runoff,**marks)
    g.output(n,'NORMAL')
    ray=g.code('Broken sky','float3 v=reflect(-V,N); return float2(.5+atan2(v.y,v.x)*.15915494,1.-asin(saturate(v.z))*.63661977);',
               -927,476,2,N=n,V=eye)
    sky=g.sample('Court',-611,511,ray)
    g.output(g.code('Light through the bridge',"""
// Where the reflected ray meets the bridge underside, shade the sky.
float3 v=reflect(-V,N);
float2 hit=abs(P.xy+v.xy*max(0.,-133.-P.z)/max(.06,v.z));
float openSky=smoothstep(232.,391.,min(hit.x,hit.y));
float fresnel=pow(1.-saturate(dot(V,N)),3.);
float reflectance=(.18+.61*fresnel)*lerp(.15,1.,openSky);
float3 trail=Bed.a*Bed.a*(float3(.006,.022,.026)+Sky*float3(.67,.88,.93)*reflectance);
float3 surface=float3(.009,.035,.032)+Sky*float3(.40,.60,.53)*(.028+.18*fresnel);
"""+reflection,-274,409,P=pos,V=eye,N=n,Sky=sky,Bed=bed,Sheet=runoff,
                    **({'Level':level} if arch else {})),'EMISSIVE_COLOR')
    g.scalar(.34,'SPECULAR',220)
    g.finish()


def install(apply):
    path='/Game/Zemai/M_ZemaiBed'
    if not g.al.does_asset_exist(path):
        assert apply,path
        build()
    mat=u.load_asset(path)
    assert isinstance(mat,u.Material) and not mat.get_editor_property('two_sided')
    nodes=g.mel.get_material_expressions(mat)
    assert any(isinstance(node,u.MaterialExpressionScalarParameter) and
               str(node.get_editor_property('parameter_name'))=='Waterline' for node in nodes)
    textures={node.get_editor_property('texture').get_name() for node in nodes
              if isinstance(node,u.MaterialExpressionTextureSample)}
    assert textures=={'T_Silt_C','T_Silt_N','T_Court','T_Spring_N'},textures
    assert u.load_asset('/Game/Detail/Materials/M_Silt')
    u.log(f'JC_ZEMAI_ASSET apply={int(apply)} textures={len(textures)}')


if __name__=='__main__':
    install('-jincizemaiapply' in u.SystemLibrary.get_command_line().lower())

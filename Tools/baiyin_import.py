"""UE 5.9, -JinCiDetail -JinCiBaiyinApply creates absent cypress assets.
Without the apply flag, check the saved mesh, slots, shading and collision.
"""
from pathlib import Path
import sys
import unreal as u

root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0, str(root/'Tools'))
from mesh_io import check_sculpture, sculpture_manifest
import surface_materials as g

folder = '/Game/Baiyin'
foliage = next(getattr(u.MaterialShadingModel,k) for k in dir(u.MaterialShadingModel)
               if k.replace('_','').upper() == 'MSMTWOSIDEDFOLIAGE')


def scales(apply):
    key = 'T_BaiyinScales'
    path = folder+'/'+key
    if not g.al.does_asset_exist(path):
        assert apply, path
        from baiyin_scales import bake
        source = root/'Saved/Baiyin'/(key+'.png')
        bake(source)
        task = u.AssetImportTask()
        for k,v in dict(filename=str(source),destination_path=folder,automated=True,
                        save=False,replace_existing=False).items():
            task.set_editor_property(k,v)
        g.tools.import_asset_tasks([task])
        tex = task.get_objects()[0]
        tex.set_editor_property('srgb',False)
        tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
        for axis in ('address_x','address_y'):
            tex.set_editor_property(axis,u.TextureAddress.TA_CLAMP)
        assert g.al.save_loaded_asset(tex,False)
    tex = g.al.load_asset(path)
    assert tex and not tex.get_editor_property('srgb')
    assert tex.get_editor_property('compression_settings')==u.TextureCompressionSettings.TC_MASKS
    assert all(tex.get_editor_property(a)==u.TextureAddress.TA_CLAMP for a in ('address_x','address_y'))
    return tex


def spray(uv, dye, pos, mask, grove):
    g.mat.set_editor_property('two_sided', True)
    g.mat.set_editor_property('shading_model',foliage)
    g.mat.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
    g.mat.set_editor_property('opacity_mask_clip_value',.36)
    tip = g.node('TextureSample', -1290,-578,texture=mask,
                 sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    # Avoid solid, rectangular distant tips. Taper the finest scales away
    # before an entire small branch can collapse into the last mip.
    g.output(g.code('Coverage of scale-bearing shoots',"""
float t=saturate(1.-UV.y);
float feather=1.-smoothstep(.23,.54,abs(UV.x-.5)+t*.106);
float distanceFade=smoothstep(.038,.23,max(fwidth(UV.x),fwidth(UV.y)));
return Opacity+.093*distanceFade*(feather-.27);
""",-741,-694,1,UV=uv,Opacity=(tip,'A')),'OPACITY_MASK')
    light = g.code('Blue-green shaded shoots and warm young scales',"""
float t=saturate(1.-UV.y);
float3 p=P.xyz;
float mottling=.5+.5*sin(.033*p.x+.047*p.y+.027*p.z)*cos(.021*p.x-.061*p.z);
float gain=.32+1.34*Scales.g+.19*(Scales.b-.5);
float age=saturate((Scales.g-.44)*2.);
float3 shade=lerp(float3(.86,.89,.93),float3(1.13,1.035,.79),.73*t+.27*age);
float3 leaf=Dye.rgb*shade*gain*(.82+.33*mottling);
float3 stem=float3(.122,.079,.038)*(.39+Scales.g+.36*Scales.b);
return saturate(lerp(leaf,stem,.88*Scales.r));
""",-764,-390,UV=uv,P=pos,Dye=dye,Scales=tip)
    g.output(light,'BASE_COLOR')
    g.output(g.code('Thick stem and thinner, translucent scale tips',"""
float tip=saturate(1.-UV.y);
return C.rgb*float3(.86,.91,.51)*(.42+.57*tip)*(1.-.87*Scales.r);
""",-351,-340,C=light,UV=uv,Scales=tip),'SUBSURFACE_COLOR')
    g.output(g.code('Soft sky fill under neighbouring branches',"""
return C.rgb*float3(.32,.33,.34)*(.81+.23*(1.-UV.y))*(1.-.67*Scales.r);
""" if grove else """
return C.rgb*float3(.245,.286,.33)*(.81+.23*(1.-UV.y))*(1.-.67*Scales.r);
""",-366,-85,C=light,UV=uv,Scales=tip),'EMISSIVE_COLOR')
    g.scalar(.734,'ROUGHNESS',175)
    g.scalar(.176,'SPECULAR',343)


def rind(uv,dye,pos):
    # The UV frame turns with the grain. Keep coarse ridges legible from
    # the path, overlay the shorter cracks only on close views of the trunk.
    bark = g.sample('Bark_C',-1256,-469)
    n = g.sample('Bark_N',-1256,127)
    micro = g.code('Fibre direction',"""
return UV*float2(3.42,2.53)+float2(UV.y*.161,.03);
""",-1638,-833,2,UV=uv)
    detail = g.sample('Bark_C',-1256,-816,micro)
    slope = g.sample('Bark_N',-1256,453,micro)
    g.output(g.code('Furrows, splintered ridges and damp root flare',"""
float3 p=P.xyz*.039;
float pockets=sin(p.x-.77*p.z+sin(.83*p.y))*cos(p.y+.17*p.z);
float fleck=sin(dot(p,float3(4.87,-2.38,3.21))+2.1*cos(p.y*3.7-p.x));
float damp=1.-smoothstep(33.,347.,P.z+23.*pockets);
float moss=smoothstep(.42,.84,pockets+.24*fleck+Crack.g-Crack.r)*(.19+.76*damp);
float pore=saturate(.48+2.3*(Crack.g-.43));
float3 wood=Dye.rgb*Coarse.rgb*float3(1.28,1.21,1.15);
wood*=.68+.57*pore+.08*pockets;
float grey=dot(wood,float3(.27,.59,.14));
wood=lerp(wood,grey.xxx,.25);
return lerp(wood,grey*float3(.76,1.26,.58),moss)*lerp(1.,.64,damp);
""",-675,-378,P=pos,Coarse=bark,Crack=detail,Dye=dye),'BASE_COLOR')
    g.output(g.code('Layered bark relief',"""
float nearWeight=1.-smoothstep(.34,2.1,length(fwidth(P.xyz)));
return normalize(float3(A.xy*.82+B.xy*(.39*nearWeight),max(.31,A.z)));
""",-686,244,A=n,B=slope,P=pos),'NORMAL')
    g.output(g.code('Dry fibres over damp bark',"""
return clamp(.737+.19*(Grain.g-.41)+.062*smoothstep(0.,248.,P.z),.54,.92);
""",-337,-35,1,P=pos,Grain=detail),'ROUGHNESS')
    g.scalar(.21,'SPECULAR',260)


def wind(uv, kind):
    # Mature woody joints and the bases of their sprays share one continuous
    # world-space field. On small procedural trees only the tips move.
    motion = """
float3 p=World.xyz;
float phase=Clock*1.56+dot(p.xy,float2(.017,-.014))+.008*p.z;
float gust=sin(phase)+.32*sin(phase*1.61+.022*p.y);
float crown=smoothstep(3820.,5120.,p.z);
float3 sway=float3(.74*gust,.44*gust,.164*cos(phase))*crown*2.85;
"""
    inputs = dict(World=g.node('WorldPosition',-1450,814), Clock=g.node('Time',-1450,1100))
    if kind != 'Rind':
        motion += """
float tip=saturate(1.-UV.y);
float flutter=.37*sin(phase*2.04+.053*p.x-.029*p.z);
float3 flick=float3(.82*gust+flutter,.48*gust,.24*cos(phase)+flutter)*tip*tip;
"""
        motion += 'return flick;' if kind=='Grove' else 'return sway+flick;'
        inputs['UV']=uv
    else:
        motion += 'return sway;'
    g.output(g.code('Bough sway and tip motion',motion,-609,805,**inputs),'WORLD_POSITION_OFFSET')


def finish(kind,mask,apply):
    label='M_Baiyin'+kind
    path=folder+'/'+label
    if not g.al.does_asset_exist(path):
        assert apply,path
        g.mat=g.tools.create_asset(label,folder,u.Material,u.MaterialFactoryNew())
        uv=g.node('TextureCoordinate',-2030,-452)
        dye=g.node('VertexColor',-1610,-119)
        if kind=='Rind':
            rind(uv,dye,g.node('LocalPosition',-1630,286))
        else:
            spray(uv,dye,g.node('WorldPosition',-1620,268),mask,kind=='Grove')
        wind(uv,kind)
        assert g.al.save_loaded_asset(g.mat,False)
    material=g.al.load_asset(path)
    assert material and material.get_editor_property('two_sided')==(kind!='Rind')
    if kind!='Rind':
        assert material.get_editor_property('blend_mode')==u.BlendMode.BLEND_MASKED
        assert material.get_editor_property('shading_model')==foliage
    return material


def install(apply):
    assert g.detail
    src=root/'Saved/Baiyin/mesh'
    name='BaiyinCypress'
    info=sculpture_manifest(src,folder,[name],apply)
    mask=scales(apply)
    mats={key:finish(key,mask,apply) for key in ('Rind','Spray','Grove')}
    check_sculpture(src,folder,[name],mats,info,apply,'JC_BAIYIN_CYPRESS')
    mesh=g.al.load_asset(folder+'/SM_'+name)
    assert mesh.get_num_sections(0)==2
    assert {str(m.material_slot_name) for m in mesh.static_materials}=={'Rind','Spray'}
    assert mesh.get_num_triangles(0)==69038
    box=mesh.get_bounding_box()
    assert abs(box.min.z)<.2 and abs(box.max.z-1600)<.2
    geom=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
    for k in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
        assert not geom.get_editor_property(k)
    u.log(f'JC_BAIYIN_CYPRESS_OK apply={int(apply)} foliage=2 collision=0')


if __name__=='__main__':
    install('-jincibaiyinapply' in u.SystemLibrary.get_command_line().lower())

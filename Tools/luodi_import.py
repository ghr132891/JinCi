"""Road ginkgo: one pose texel per fan. Keep the north tiles unchanged."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0,str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import surface_materials as g
from tingqiu_import import colour

motion="""
float4 pose=Texture2DSampleLevel(Flight,FlightSampler,Index.xy,0.);
float c=cos(pose.w),s=sin(pose.w);
float2 d=Arm.xy;
float2 turn=float2(c*d.x-s*d.y,s*d.x+c*d.y)-d;
float tip=saturate(UV.y);
float gust=sin(Seed.x+Sec*1.7)*.5+.5;
float roll=sin(Seed.y+pose.z*.47)*min(pose.z*.085,.68);
float3 delta=float3(pose.xy+turn,pose.z+roll*(tip-.38)*5.);
return delta+float3(.07,.11,.17)*tip*tip*gust;
"""
if __name__=='__main__':
    g.M='/Game/Tingwa'
    path=g.M+'/M_LuodiFan'
    model=next(getattr(u.MaterialShadingModel,k) for k in dir(u.MaterialShadingModel)
               if k.replace('_','').upper()=='MSMTWOSIDEDFOLIAGE')
    if not g.al.does_asset_exist(path):
        assert '-jinciluodiapply' in u.SystemLibrary.get_command_line().lower().split()
        g.start('LuodiFan')
        g.mat.set_editor_property('shading_model',model)
        uv,index,seed,arm=[g.node('TextureCoordinate',-1790,-460+i*215,coordinate_index=i) for i in range(4)]
        dye=g.node('VertexColor',-1790,-760)
        sec=g.node('Time',-1770,508)
        table=g.node('TextureObjectParameter',-1710,690,parameter_name='LeafFlight',
                     texture=u.load_asset('/Game/Courtyard/Textures/T_Limestone_C'),
                     sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        fan=g.code('Fan veins and dry margins',colour,-991,-495,UV=uv,Seed=seed,Dye=dye)
        g.output(fan,'BASE_COLOR')
        g.output(g.code('Golden transmission','return RGB*float3(.42,.36,.17);',-490,-121,RGB=fan),'SUBSURFACE_COLOR')
        g.scalar(.73,'ROUGHNESS',132)
        g.scalar(.18,'SPECULAR',271)
        g.output(g.code('Road leaf flight',motion,-860,611,UV=uv,Seed=seed,Index=index,Arm=arm,
                        Sec=sec,Flight=table),'WORLD_POSITION_OFFSET')
        g.finish()
    mat=u.load_asset(path)
    assert mat.get_editor_property('two_sided') and mat.get_editor_property('shading_model')==model
    nodes=g.mel.get_material_expressions(mat)
    assert 'LeafFlight' in map(str,g.mel.get_texture_parameter_names(mat))
    assert {colour,motion}<={n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom)}
    for prop in ('BASE_COLOR','WORLD_POSITION_OFFSET','SUBSURFACE_COLOR','ROUGHNESS'):
        assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+prop))
    u.log('JC_LUODI_MATERIAL '+mat.get_name())

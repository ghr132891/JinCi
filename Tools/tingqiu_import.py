"""North listening tiles. Six foot contacts move the curled fallen ginkgo fans."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0,str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import surface_materials as g

colour="""
float edge=smoothstep(.78,.99,UV.y);
float crease=cos(UV.x*38.+UV.y*.97)*.5+.5;
float stem=1.-smoothstep(.0,.036,abs(UV.x));
float vein=pow(crease,9.)*(1.-smoothstep(.06,.6,fwidth(UV.x)*38.));
float mottled=sin(UV.x*11.+Seed.x)*cos(UV.y*21.+Seed.y);
float blot=smoothstep(.67,.89,mottled)*(.25+.6*edge);
float3 dry=lerp(Dye.rgb,Dye.rgb*float3(.64,.31,.11),blot);
return dry*(.87+.22*vein+.14*stem+.085*crease)*(1.-.15*edge);
"""
motion="""
float3 steps[6]={Step0.rgb,Step1.rgb,Step2.rgb,Step3.rgb,Step4.rgb,Step5.rgb};
float best=0.;
float2 dir=float2(0.,0.);
[unroll] for(int k=0;k<6;k++){
    float2 d=Anchor.xy-steps[k].xy;
    float r2=dot(d,d);
    float amp=steps[k].z*(1.-smoothstep(480.,6300.,r2));
    if (amp>best){best=amp;dir=d*rsqrt(max(1.,r2));}
}
float gust=sin(Seed.x+Sec*1.7)*.5+.5;
float tip=saturate(UV.y);
float rise=best*(.68+.32*sin(Seed.y+best*2.));
float2 shift=dir*(rise*(4.+tip*3.))+float2(.07,.11)*tip*tip*gust;
return float3(shift,rise*(1.3+tip*(8.1+1.7*cos(Seed.x)))+.17*tip*tip*gust);
"""
if __name__=='__main__':
    g.M='/Game/Tingwa'
    path=g.M+'/M_TingqiuFan'
    model=next(getattr(u.MaterialShadingModel,k) for k in dir(u.MaterialShadingModel)
               if k.replace('_','').upper()=='MSMTWOSIDEDFOLIAGE')
    if not g.al.does_asset_exist(path):
        assert '-jincitingqiuapply' in u.SystemLibrary.get_command_line().lower().split()
        g.start('TingqiuFan')
        g.mat.set_editor_property('shading_model',model)
        uv,anchor,seed=[g.node('TextureCoordinate',-1790,-460+i*215,coordinate_index=i) for i in range(3)]
        dye=g.node('VertexColor',-1790,-760)
        sec=g.node('Time',-1770,240)
        kicks={f'Step{i}':g.node('VectorParameter',-1710,421+180*i,parameter_name=f'Step{i}',
                                default_value=u.LinearColor(0.,0.,0.,0.)) for i in range(6)}
        fan=g.code('Fan veins and dry margins',colour,-991,-495,UV=uv,Seed=seed,Dye=dye)
        g.output(fan,'BASE_COLOR')
        g.output(g.code('Golden transmission','return RGB*float3(.42,.36,.17);',-490,-121,RGB=fan),'SUBSURFACE_COLOR')
        g.scalar(.73,'ROUGHNESS',132)
        g.scalar(.18,'SPECULAR',271)
        g.output(g.code('Tile impulse and tip curl',motion,-860,611,UV=uv,Seed=seed,Anchor=anchor,
                        Sec=sec,**kicks),'WORLD_POSITION_OFFSET')
        g.finish()
    mat=u.load_asset(path)
    assert mat.get_editor_property('two_sided') and mat.get_editor_property('shading_model')==model
    nodes=g.mel.get_material_expressions(mat)
    params={str(n.get_editor_property('parameter_name')) for n in nodes if isinstance(n,u.MaterialExpressionVectorParameter)}
    assert params=={f'Step{i}' for i in range(6)}
    assert {colour,motion}<={n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom)}
    for prop in ('BASE_COLOR','WORLD_POSITION_OFFSET','SUBSURFACE_COLOR','ROUGHNESS'):
        assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+prop))
    u.log('JC_TINGQIU_MATERIAL '+mat.get_name())

"""Yingling: intersect the disturbed reflection ray with the moving paper puppet."""
from pathlib import Path
import sys
import unreal as u

root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0, str(root / 'Tools'))
import jianbo_water as theatre
from jianbo_water import g

# The original puppet is 8.84 cm deep and 195 cm tall. Use a two-sided
# midplane for its reflection only. Its local +Y points to screen left on
# the front view. The 208 cm bake includes transparent margins on all sides.
PAPER = """
float3 n=normalize(cross(PaperY,PaperZ));
float3 wr=reflect(-Eye,normalize(float3(Wave.xy*.67,Wave.z)));
float den=dot(wr,n);
float travel=dot(Origin-P,n)*(den<0.?-1.:1.)/max(.001,abs(den));
float3 at=P-Origin+wr*travel;
float2 card=float2(dot(at,PaperY),dot(at,PaperZ)-97.5);
float visible=smoothstep(.023,.13,abs(den))*step(0.,travel)*step(.001,wr.z);
[branch] if (visible>0. && all(abs(card)<104.)) {
    float2 st=.5+float2(den<0.?-card.x:card.x,-card.y)/208.;
    float detail=clamp(.66+log2(max(1.,Wave.w*2.46+.006*travel)),.75,4.);
    float4 costume;
    if (den<0.) costume=Texture2DSampleLevel(FrontPrint,FrontPrintSampler,st,detail);
    else costume=Texture2DSampleLevel(BackPrint,BackPrintSampler,st,detail);
    float ink=visible*costume.a*(1.-smoothstep(2.2,6.,Wave.w)*.17);
    env=lerp(env,costume.rgb*float3(1.28,1.49,1.46),ink*.93);
}
"""
DOME = theatre.DOME.replace('float2 gap=Box.zw-abs(q);', PAPER+'float2 gap=Box.zw-abs(q);')
assert PAPER in DOME
FOLDER = '/Game/Yingling'


def plate(side, apply):
    label='T_Yingling'+side
    name=FOLDER+'/'+label
    if not g.al.does_asset_exist(name):
        assert apply, name
        task=u.AssetImportTask()
        for key,value in dict(filename=str(root/'Saved/Yingling'/(label+'.png')), destination_path=FOLDER,
                              automated=True, replace_existing=False, save=False).items():
            task.set_editor_property(key,value)
        g.tools.import_asset_tasks([task])
        tex=u.load_asset(name)
        tex.set_editor_property('srgb',True)
        for axis in ('address_x','address_y'):
            tex.set_editor_property(axis,u.TextureAddress.TA_CLAMP)
        assert g.al.save_loaded_asset(tex,False)
    tex=u.load_asset(name)
    assert tex and tex.get_editor_property('srgb') and not tex.get_editor_property('compression_no_alpha')
    assert tex.blueprint_get_size_x()==512 and tex.blueprint_get_size_y()==512
    return tex


def install(apply, *, folder=FOLDER, label='YinglingWater', wave=theatre.WAVE, bed=theatre.BED, dome=DOME, lesson=False,
            ray=theatre.RAY, animated_bed=False, bank=None, imprint=False, roughness=None, specular=.047, rebuild=False):
    assert g.detail
    faces=[plate(side,apply) for side in ('Face','Back')]
    def reflection(param):
        def bind(i):
            return g.node('TextureObject',-2360,-1060-i*300,texture=faces[i],
                          sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
        pins=dict(FrontPrint=bind(0), BackPrint=bind(1),
                          Origin=param('PaperFoot',-1030,(-19800.,0.,3611.,0.)),
                          PaperY=param('PaperY',-1340,(0.,-1.,0.,0.)),
                          PaperZ=param('PaperZ',-1650,(0.,0.,1.,0.)))
        if bank is not None:
            pins['Bank']=g.node('TextureObject',-2360,-1770,texture=bank,
                                sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
            pins['Sec']=g.node('Time',-2310,-2070)
        return dome,pins
    path=folder+'/M_'+label
    if rebuild or not g.al.does_asset_exist(path):
        assert apply, path
        theatre.build(u.load_asset('/Game/Jianbo/T_JianboDome'),folder=folder,
                      label=label,reflection=reflection,wave_code=wave,bed_code=bed,lesson=lesson,
                      ray_code=ray,animated_bed=animated_bed,imprint=imprint,roughness=roughness,specular=specular)
    mat=u.load_asset(path)
    assert mat and not mat.get_editor_property('two_sided') and not mat.get_editor_property('tangent_space_normal')
    expected={'Apron','StepA','StepB','PaperFoot','PaperY','PaperZ'}
    if lesson:
        expected.add('LessonPulse')
    if imprint:
        expected.add('PrintWave')
    assert set(map(str,g.mel.get_vector_parameter_names(mat)))==expected
    nodes=g.mel.get_material_expressions(mat)
    sources={n.get_editor_property('code').strip() for n in nodes if isinstance(n,u.MaterialExpressionCustom)}
    assert all(text.strip() in sources for text in (wave, bed, dome, ray))
    if roughness:
        node=g.mel.get_material_property_input_node(mat,u.MaterialProperty.MP_ROUGHNESS)
        assert node.get_editor_property('code').strip()==roughness.strip()
        scalar=g.mel.get_material_property_input_node(mat,u.MaterialProperty.MP_SPECULAR)
        assert abs(scalar.get_editor_property('r')-specular)<1e-5
    assets={n.get_editor_property('texture').get_name() for n in nodes
            if isinstance(n,(u.MaterialExpressionTextureSample,u.MaterialExpressionTextureObject))}
    textures={'T_JianboDome','T_Silt_C','T_Spring_N','T_YinglingFace','T_YinglingBack'}
    if bank is not None:
        textures.add(bank.get_name())
        sky=next(n for n in nodes if isinstance(n,u.MaterialExpressionCustom)
                 and n.get_editor_property('code').strip()==dome.strip())
        inputs=g.mel.get_inputs_for_material_expression(mat,sky)
        assert any(isinstance(n,u.MaterialExpressionTextureObject) and n.get_editor_property('texture')==bank
                   for n in inputs) and any(isinstance(n,u.MaterialExpressionTime) for n in inputs)
    assert assets==textures
    u.log(f'JC_{folder.split("/")[-1].upper()}_WATER apply={int(apply)} graph={len(nodes)} textures={len(assets)}')


if __name__=='__main__':
    install('-jinciyinglingapply' in u.SystemLibrary.get_command_line().lower().split())

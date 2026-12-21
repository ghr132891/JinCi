"""Create the fish pond spray only when missing. Inspect the saved graph on every run."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0,str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import surface_materials as g

source="""
float3 R=reflect(-Eye,N);
float edge=pow(1.-saturate(abs(dot(Eye,N))),3.);
float sky=smoothstep(-.46,.79,R.z);
float sun=pow(saturate(dot(R,normalize(float3(.55,.30,.78)))),48.);
float3 light=lerp(float3(.042,.104,.084),float3(.46,.65,.82),sky);
float3 pearl=lerp(light,float3(.65,.82,.86),Tint.g*.80);
float3 glint=float3(1.,.93,.73)*sun*2.2+edge*float3(.28,.38,.46);
return float4(pearl+glint,Tint.r*saturate(.20+.38*edge+.45*Tint.g+.52*sun));
"""
if __name__=='__main__':
    g.M='/Game/Yingbo'
    path=g.M+'/M_FeimoSplash'
    if not g.al.does_asset_exist(path):
        assert '-jincifeimoapply' in u.SystemLibrary.get_command_line().lower().split()
        g.start('FeimoSplash')
        g.mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
        g.mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        eye=g.node('CameraVectorWS',-1480,20)
        normal=g.node('PixelNormalWS',-1480,260)
        colour=g.node('VertexColor',-1480,510)
        film=g.code('Sky reflection and aerated rims',source,-1010,170,4,Eye=eye,N=normal,Tint=colour)
        g.output(g.code('Spray colour','return Film.rgb;',-352,70,Film=film),'EMISSIVE_COLOR')
        g.output(g.code('Film density','return Film.a;',-352,430,1,Film=film),'OPACITY')
        g.finish()
    mat=u.load_asset(path)
    assert mat.get_editor_property('two_sided')
    assert mat.get_editor_property('blend_mode')==u.BlendMode.BLEND_TRANSLUCENT
    assert mat.get_editor_property('shading_model')==u.MaterialShadingModel.MSM_UNLIT
    assert any(n.get_editor_property('code')==source for n in g.mel.get_material_expressions(mat)
               if isinstance(n,u.MaterialExpressionCustom))
    for prop in ('EMISSIVE_COLOR','OPACITY'):
        assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+prop))
    u.log('JC_FEIMO_MATERIAL '+mat.get_name())

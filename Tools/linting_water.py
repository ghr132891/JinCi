"""Build the nine shallow pools' waterline in UE 5.9.

-JinCiDetail -run=pythonscript -script=".../Tools/linting_water.py"
Add -JinCiLintingApply to create the missing material. Existing assets are read only.
"""
from functools import partial
from pathlib import Path
import sys
from types import SimpleNamespace


# TempleWalk::Pool puts the centres of the 43 cm wide coping stones on
# PoolBox. Superpose the two banks independently at a corner, avoiding
# the diagonal discontinuity of a nearest-edge normal. Suppress fine waves
# when a pixel covers several centimetres at grazing angles.
_RIPPLES = """
float2 inward=-sign(q);
float2 edgeDist=max(0.,toBank-21.5);
float2 shelter=1.-smoothstep(2.,153.,edgeDist);
float2 coastPhase=.041*P.yx*inward;
float2 lap=sin(.098*edgeDist-2.1*Sec+coastPhase);
float2 slope=.008*lap*shelter;
[branch] if(D.x<69. && detail>0.)
{
    float2 returning=sin(.37*edgeDist+2.58*Sec+coastPhase*.52+2.8*B.yx);
    float2 broken=saturate(.52+1.9*A.xy+.37*lap);
    slope+=.010*returning*broken*detail*(1.-smoothstep(3.,69.,edgeDist));
    // A shallow concave lip, limited to the first few centimetres.
    slope+=.033*detail*(1.-smoothstep(.15,2.25,edgeDist));
}
normalSlope+=slope*inward;
"""


# Intersect the reflected ray with the *inside* of the actual trim.
# M_Coping projects T_Earthen_C in world space onto vertical faces at
# 214 cm per repeat. Reuse that UV at the hit, including the world Z offset.
# The narrow jade band occurs only on the two Y-facing walls.
_COPING = """
float3 slate=float3(.052,.062,.061);
[branch] if(rim>0. && Wave.w<9.)
{
    float3 hit=P.xyz+min(span.x,span.y)*R.xyz;
    float2 stoneUV=float2(span.x<span.y?hit.y:hit.x,-hit.z)/214.;
    float stoneMip=clamp(log2(max(.25,Wave.w)*4.8),1.,5.4);
    float3 faceGrain=Texture2DSampleLevel(Stone,StoneSampler,stoneUV,stoneMip).rgb;
    float seam=1.-smoothstep(.15,.47,faceGrain.g);
    float damp=1.-smoothstep(3.2,10.4,z-1.7*seam);
    float3 reflectedStone=faceGrain*float3(.11,.129,.138);
    reflectedStone*=1.-.34*damp-.22*seam;
    slate=lerp(reflectedStone,slate,smoothstep(4.,9.,Wave.w));
}
slate+=strip*float3(.013,.052,.034);
float2 shoreDist=Box.zw-abs(P.xy-Box.xy)-21.5;
float wetWidth=1.35+8.*Wave.x-4.*Wave.y;
float wetLine=(1.-smoothstep(.05,max(.35,wetWidth)+.6*Wave.w,min(shoreDist.x,shoreDist.y)))
              *(1.-smoothstep(.72,5.,Wave.w));
return float4(lerp(c,slate,rim)*(1.-.48*wetLine),max(rim,wetLine));
"""


# pigments.py packs higher roughness into T_Silt_C.a over the little
# stones. Reuse the existing refracted sample so highlights and shadows
# drift together, with no additional bed lookup.
_BED = """
float strand=1.-smoothstep(28.,177.,D.x+28.*low);
float gravel=smoothstep(.27,.68,Sediment+.84*(grain-.16));
float3 pebbles=lerp(float3(.022,.075,.060),float3(.135,.189,.115),gravel);
float clearWater=strand*ndv*(.53+.25*ndv);
water=lerp(water,pebbles,clearWater);
bed+=clearWater*(.19*gravel+.22*caustic-.07);
float recess=1.-smoothstep(1.,19.+9.*gravel,D.x);
contact*=1.-recess*(.46-.19*gravel);
"""


def make_water(apply, *, edition='Linting', wakes=None, reflected_ray=None, pad_contact=None):
    import unreal as u
    sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
    import surface_materials as graph
    import quanting_water
    import baiyin_water

    folder, name = '/Game/'+edition, edition+'Water'
    path = folder+'/M_'+name
    atlas = u.load_asset('/Game/Baiyin/T_BaiyinCypress')
    stone = u.load_asset('/Game/Courtyard/Textures/T_Earthen_C')
    assert isinstance(atlas, u.Texture2D) and atlas.get_editor_property('srgb')
    assert isinstance(stone, u.Texture2D) and not stone.get_editor_property('srgb')
    if not graph.al.does_asset_exist(path):
        assert apply, path
        previous = graph.M, graph.folder, getattr(graph, 'mat', None)
        try:
            graph.M, graph.folder = folder, '/Game/Courtyard'
            graph.start(name)
            graph.mat.set_editor_property('two_sided', False)
            graph.mat.set_editor_property('tangent_space_normal', False)
            trim = graph.node('TextureObject', -1510, -224, texture=stone,
                              sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
            shore = SimpleNamespace(ripples=_RIPPLES, coping=_COPING, bed=_BED, stone=trim)
            # Only this build uses the new inputs. Reuse the complete Baiyin
            # reflection graph without modifying either module's functions.
            pools = SimpleNamespace(_pools=partial(quanting_water._pools, shore=shore,
                                                   wakes=wakes, reflected_ray=reflected_ray, pad_contact=pad_contact))
            baiyin_water._build(graph, pools, atlas)
            graph.finish()
        finally:
            graph.M, graph.folder, graph.mat = previous
    mat = u.load_asset(path)
    assert isinstance(mat, u.Material)
    assert not mat.get_editor_property('two_sided')
    assert not mat.get_editor_property('tangent_space_normal')
    assert mat.get_editor_property('blend_mode') == u.BlendMode.BLEND_OPAQUE
    assert 'PoolBox' in map(str, graph.mel.get_vector_parameter_names(mat))
    assert 'Reeds' in map(str, graph.mel.get_scalar_parameter_names(mat))
    nodes = graph.mel.get_material_expressions(mat)
    textures = {n.get_editor_property('texture').get_name() for n in nodes
                if isinstance(n, (u.MaterialExpressionTextureObject, u.MaterialExpressionTextureSample))}
    assert {'T_Earthen_C','T_BaiyinCypress','T_Spring_N','T_Court','T_Silt_C'} <= textures, textures
    sources = [n.get_editor_property('code') for n in nodes if isinstance(n, u.MaterialExpressionCustom)]
    for marker in ('edgeDist','stoneUV','wetLine','clearWater'):
        assert any(marker in code for code in sources), marker
    for expected in (wakes, reflected_ray, pad_contact):
        if expected:
            assert any(expected.strip() in code for code in sources)
    u.log('JC_%s_WATER apply=%d mat=%s atlas=%s coping=%s textures=%d' %
          (edition.upper(), apply, mat.get_path_name(), atlas.get_name(), stone.get_name(), len(textures)))
    return mat


if __name__ == '__main__':
    import unreal as u
    make_water('-jincilintingapply' in u.SystemLibrary.get_command_line().lower())

"""Cast brass for the three connected outlines of 归. Dimensions are in cm."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
from wenjin_water import FOLDER, g

# Stationary top at 3618.53. The lip picks up the strongest glints while the
# bottom 5 mm collects residue where the bronze meets the wet mineral surface.
ALLOY = """
float z=P.z-3616.5;
float relief=smoothstep(.05,1.40,z);
float lip=smoothstep(.55,1.66,z)*(1.-smoothstep(1.70,2.03,z));
float polish=saturate(.41+1.92*(Fine.g-.19)+2.31*(Scale.r-.16)+.29*lip);
float crust=smoothstep(.68,1.02,1.-polish+.29*(1.-relief));
float3 metal=lerp(float3(.235,.108,.033),float3(.73,.445,.168),polish);
float3 oxide=lerp(float3(.047,.049,.029),float3(.056,.147,.108),saturate(3.5*Fine.g));
float3 colour=lerp(metal,oxide,crust)*lerp(.38,1.,relief);
float rough=saturate(.57-.23*polish+.18*crust+.07*(1.-relief));
return float4(colour,rough);
"""
GRAIN = "return UV*100./13.;"
SCALE = "return float2(.8*UV.x-.6*UV.y,.6*UV.x+.8*UV.y)*100./52.;"
PITS = "return normalize(float3(N.xy*.17,N.z));"


def build(apply):
    label='ZhuziBrass'
    path=FOLDER+'/M_'+label
    if not g.al.does_asset_exist(path):
        assert apply, path
        g.M=FOLDER
        g.folder='/Game/Courtyard'
        g.start(label)
        g.mat.set_editor_property('two_sided',False)
        uv=g.node('TextureCoordinate',-2310,235)
        p=g.node('WorldPosition',-1680,-330)
        small=g.code('Unrolled bevel',GRAIN,-1990,100,2,UV=uv)
        broad=g.code('Oxide islands',SCALE,-1990,545,2,UV=uv)
        fine=g.sample('Silt_C',-1530,95,small)
        scale=g.sample('Silt_C',-1530,526,broad)
        normal=g.sample('Silt_N',-1530,956,small)
        alloy=g.code('Worn lip and recessed patina',ALLOY,-1080,-230,4,P=p,Fine=fine,Scale=scale)
        g.output(g.code('Alloy colour','return A.rgb;',-532,-185,A=alloy),'BASE_COLOR')
        g.output(g.code('Pitting roughness','return A.w;',-532,125,1,A=alloy),'ROUGHNESS')
        g.output(g.code('Exposed brass','return saturate(1.29-1.62*A.w);',-532,415,1,A=alloy),'METALLIC')
        g.output(g.code('Small pits',PITS,-532,950,N=normal),'NORMAL')
        g.scalar(.42,'SPECULAR',675)
        g.finish()
    mat=u.load_asset(path)
    assert mat and not mat.get_editor_property('two_sided')
    nodes=g.mel.get_material_expressions(mat)
    code=[n.get_editor_property('code').strip() for n in nodes if isinstance(n,u.MaterialExpressionCustom)]
    assert all(code.count(source.strip())==1 for source in (ALLOY,GRAIN,SCALE,PITS))
    assert sorted(n.get_editor_property('texture').get_name() for n in nodes
                  if isinstance(n,u.MaterialExpressionTextureSample))==['T_Silt_C','T_Silt_C','T_Silt_N']
    for prop in ('BASE_COLOR','NORMAL','ROUGHNESS','METALLIC','SPECULAR'):
        assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+prop))
    assert not g.mel.get_material_property_input_node(mat,u.MaterialProperty.MP_EMISSIVE_COLOR)
    u.log(f'JC_ZHUZI_BRASS apply={int(apply)} nodes={len(nodes)} samples=3 emissive=0')


if __name__=='__main__':
    build('-jincizhuziapply' in u.SystemLibrary.get_command_line().lower().split())

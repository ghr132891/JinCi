"""Create only the west gallery spray override. Leave shared cypress assets untouched."""
import sys
from pathlib import Path
import unreal as u

sys.path.insert(0,str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import baixi_import as b
import surface_materials as g

# Retain the original coverage compensation for distant branches. Between
# 12 and 60 pixels tall, gradually open the gaps between overlapping scales.
coverage="""
float tip=saturate(1.-UV.y);
float edge=abs(UV.x-.5)+tip*.113;
float width=max(fwidth(UV.x),fwidth(UV.y));
float fade=smoothstep(.025,.24,width);
float nearBranch=1.-smoothstep(.016,.084,width);
return Cover+.124*fade*(.73-smoothstep(.18,.54,edge))-nearBranch*(.095+.074*tip);
"""
colour="""
float tip=saturate(1.-UV.y);
float height=saturate((P.z-370.)/1900.);
float sky=.82+.19*height+.14*tip;
float age=saturate(1.25*(Scale.g-.35)+.21*tip);
float3 wax=lerp(float3(.209,.285,.325),float3(.346,.37,.265),age);
float3 leaf=Dye.rgb*wax*sky*(.31+1.17*Scale.g+.52*(Scale.b-.5));
float3 twig=float3(.101,.062,.029)*(.58+.48*Scale.g);
return lerp(leaf,twig,.94*Scale.r);
"""

cmd=u.SystemLibrary.get_command_line().lower().split()
apply='-jincizhenyeapply' in cmd
assert apply != ('-jincizhenyecheck' in cmd)
g.M='/Game/Zhenye'
path=g.M+'/M_Zhenye'
fresh=not g.al.does_asset_exist(path)
if fresh:
    assert apply,path
    g.start('Zhenye')
    b.needles(coverage,colour)
    g.finish()
mat=u.load_asset(path)
assert mat.get_editor_property('two_sided')
assert mat.get_editor_property('blend_mode')==u.BlendMode.BLEND_MASKED
assert mat.get_editor_property('shading_model')==b.foliage
assert abs(mat.get_editor_property('opacity_mask_clip_value')-.337)<.0001
nodes=g.mel.get_material_expressions(mat)
functions=[n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom)]
assert len(functions)==5 and all(f in functions for f in (coverage,colour,b.wind))
tex,=[n.get_editor_property('texture') for n in nodes if isinstance(n,u.MaterialExpressionTextureSample)]
assert tex==u.load_asset('/Game/Baiyin/T_BaiyinScales')
assert u.load_asset('/Game/Xizhen/SM_Xizhen_0_0').get_material(1)==u.load_asset('/Game/Baixi/M_BaixiTips')
u.log(f'JC_ZHENYE_READY fresh={int(fresh)} material={path} texture={tex.get_name()} samples=1')

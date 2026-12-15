"""Build Qiye from the existing grass material. Keep Qinglu intact for A/B runs."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / "Tools"))
import surface_materials as g

# Living leaves have positive U. Only the dry lamina uses -0.9..-0.1,
# with V running along the midrib. Take derivatives before divergent flow.
dry = """
float2 footprint=fwidth(UV.xy);
if (UV.x>-.95 && UV.x<0.) {
    float x=(UV.x+.5)*2.5;
    float a=abs(x);
    float t=UV.y;
    float w=footprint.x*2.5;
    float ribSize=.031+.043*(1.-t);
    float ridge=(1.-smoothstep(0.,ribSize+w,a))*ribSize/(ribSize+w);
    float phase=6.7*(t-a*(.115+.087*t)-.031*a*a)+.21*x;
    float band=abs(frac(phase+.5)-.5);
    float filterWidth=6.7*footprint.y+1.9*w;
    float veins=(1.-smoothstep(.0,.05+filterWidth,band))*.05/(.05+filterWidth);
    float fade=1.-smoothstep(.091,.42,filterWidth);
    float edge=smoothstep(.64,.98,a+.63*grain);
    float blotch=smoothstep(.038,.143,grain+.7*loose+.036*edge);
    float3 amber=c*(1.03+1.19*grain+.51*loose)*lerp(float3(1.,1.,1.),float3(.66,.49,.33),edge);
    amber*=1.-.32*blotch;
    float light=(.84*ridge+.53*veins*fade*(1.-.5*edge))*(1.-smoothstep(.086,.36,w));
    return saturate(amber*(1.+float3(.81,1.16,1.09)*light)+float3(.08,.048,.013)*light);
}
"""

path = "/Game/Qiye/M_QiyeLeaf"
apply = "-jinciqiyeapply" in u.SystemLibrary.get_command_line().lower().split()
if not g.al.does_asset_exist(path):
    assert apply, path
    mat = g.al.duplicate_asset("/Game/Qinglu/M_QingluGrass", path)
    assert mat and mat.get_path_name().startswith(path + ".")
    changed = 0
    for node in g.mel.get_material_expressions(mat):
        if not isinstance(node, u.MaterialExpressionCustom):
            continue
        src = node.get_editor_property("code")
        if "float3 living=" in src:
            pos = src.index("if (UV.x>=0.)")
            src = src[:pos] + dry + src[pos:]
        elif "float ripple=.146" in src:
            src = "if (UV.x<0.) return float3(0.,0.,0.);\n" + src
        else:
            continue
        node.set_editor_property("code", src)
        changed += 1
    assert changed == 2, changed
    assert g.al.save_loaded_asset(mat, False)

mat = u.load_asset(path)
assert mat and mat.get_editor_property("two_sided")
assert "TWOSIDEDFOLIAGE" in str(mat.get_editor_property("shading_model")).replace("_", "").upper()
nodes = g.mel.get_material_expressions(mat)
expressions = [n.get_editor_property("code") for n in nodes if isinstance(n, u.MaterialExpressionCustom)]
assert sum(dry in code and "float3 living=" in code for code in expressions) == 1
assert sum("if (UV.x<0.) return float3(0.,0.,0.);" in code and "float ripple=" in code for code in expressions) == 1
u.log(f"JC_QIYE_LEAF apply={int(apply)} graph={len(nodes)} mat={mat.get_path_name()}")

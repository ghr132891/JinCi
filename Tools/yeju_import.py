"""Extend Puying in an isolated material. UV1 carries the common stem phase and bend weight."""
from pathlib import Path
import sys
import unreal as u
sys.path.insert(0,str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import surface_materials as g

wind="""// Yeju: petals follow their receptacle, the foot remains pinned.
if (Stem.x>1.) {
    float q=1.56*Seconds+Stem.x-10.;
    float sway=sin(q)+.26*sin(1.71*q+.58);
    return float3(.96*sway,.56*sway+.14*sin(q*1.35),-.088*sway*sway)*Stem.y;
}
"""
veins="""// Branch veins grow from the central rib towards each tooth.
float branch=6.2831853*(5.4*t-1.32*abs(s)-.17*s*s+.16*s+.11*sin(7.*t));
float ridge=saturate(cos(branch));
float secondary=ridge*ridge*ridge*(1.-abs(s))*(1.-smoothstep(1.1,3.2,fwidth(branch)));
if (Stem.x>1.) {
    veins=.18+.96*secondary+.06*veins;
    rib=saturate(rib*1.78);
}
"""
petals="""// Longitudinal ribs run outwards along each ray.
if (UV.x==-4. && UV.y< -5.5) {
    float lateral=UV.y+6.5;
    float flute=lateral*31.4;
    float fineVein=cos(flute)*(1.-smoothstep(.68,2.8,fwidth(flute)));
    float rim=abs(lateral)*2.;
    float3 striae=float3(1.04,.92,.81)*(.965+.056*fineVein+.18*rim*rim);
    return saturate(c*striae*(1.+grain*.27+loose*.19));
}
"""
path='/Game/Yeju/M_YejuLeaf'
def breeze(mat):
    nodes=[n for n in g.mel.get_material_expressions(mat)
           if isinstance(n,u.MaterialExpressionCustom) and 'float ripple=.146' in n.get_editor_property('code')]
    assert len(nodes)==1,len(nodes)
    return nodes[0]

if not g.al.does_asset_exist(path):
    assert '-jinciyejuapply' in u.SystemLibrary.get_command_line().lower().split()
    g.mat=g.al.duplicate_asset('/Game/Puying/M_PuyingLeaf',path)
    assert g.mat and g.mat.get_path_name().startswith(path+'.')
    node=breeze(g.mat)
    fields=list(node.get_editor_property('inputs'))
    assert {'Seconds','P','UV'} <= {str(i.get_editor_property('input_name')) for i in fields}
    stem=u.CustomInput()
    stem.set_editor_property('input_name','Stem')
    node.set_editor_property('inputs',fields+[stem])
    g.wire(g.node('TextureCoordinate',-1080,1280,coordinate_index=1),node,'Stem')
    node.set_editor_property('code',wind+node.get_editor_property('code'))
    assert g.al.save_loaded_asset(g.mat,False)
mat=u.load_asset(path)
def part(token):
    nodes=[n for n in g.mel.get_material_expressions(mat)
           if isinstance(n,u.MaterialExpressionCustom) and token in n.get_editor_property('code')]
    assert len(nodes)==1,token
    return nodes[0]
ribs=part('float fibres=3.14159')
colour=part('float3 living=')
if '-jinciyejuapply' in u.SystemLibrary.get_command_line().lower().split():
    g.mat=mat
    if veins not in ribs.get_editor_property('code'):
        uv=next(n for n in g.mel.get_material_expressions(mat)
                if isinstance(n,u.MaterialExpressionTextureCoordinate) and n.get_editor_property('coordinate_index')==1)
        stem=u.CustomInput()
        stem.set_editor_property('input_name','Stem')
        ribs.set_editor_property('inputs',list(ribs.get_editor_property('inputs'))+[stem])
        g.wire(uv,ribs,'Stem')
        token='float rim=smoothstep(.76'
        ribs.set_editor_property('code',ribs.get_editor_property('code').replace(token,veins+token,1))
    if petals not in colour.get_editor_property('code'):
        token='if (UV.x< -3.5) {'
        colour.set_editor_property('code',colour.get_editor_property('code').replace(token,petals+token,1))
    assert g.al.save_loaded_asset(mat,False)
assert veins in ribs.get_editor_property('code')
assert petals in colour.get_editor_property('code')
assert len(g.mel.get_inputs_for_material_expression(mat,ribs))==len(ribs.get_editor_property('inputs'))
node=breeze(mat)
assert node.get_editor_property('code').startswith(wind)
assert mat.get_editor_property('two_sided')
assert 'TWOSIDEDFOLIAGE' in str(mat.get_editor_property('shading_model')).replace('_','').upper()
fields=node.get_editor_property('inputs')
assert str(fields[-1].get_editor_property('input_name'))=='Stem'
assert len(g.mel.get_inputs_for_material_expression(mat,node))==len(fields)
u.log(f'JC_YEJU_ASSET material={mat.get_name()} inputs={len(fields)}')

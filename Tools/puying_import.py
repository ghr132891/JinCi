"""Author the water plants' cuticle, plumes and rooted wind on a Qiye copy."""
from pathlib import Path
import sys
import unreal as u
sys.path.insert(0,str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import surface_materials as g

# U ranges 2..3 (folded blade), 4..5 (stalk), 6..7 (seed head).
# V is the rooted wind mask, shared by the stem and head at their junction.
wet="""
if (UV.x>1.5) {
    float h=1.-UV.y;
    float u=UV.x-2.*floor(.5*UV.x);
    if (UV.x>5.5) {
        float shadow=.88+.58*grain+.49*loose;
        float down=saturate(1.45*grain+.92*loose+.15);
        return saturate(c*shadow+down*float3(.092,.053,.018));
    }
    if (UV.x>3.5)
        return saturate(c*(.84+.27*h+.18*grain+.055*cos(37.699*u)));
    float wetness=1.-smoothstep(.03,.27,h);
    float rib=Ribs.x;
    float side=Ribs.z;
    float3 pale=float3(.078,.075,.029)*(rib+.75*side)*(.5+.5*h);
    float3 blade=c*(.87+.28*h+.65*grain+.18*loose+.24*(Ribs.y-.38));
    return saturate((blade+pale)*lerp(float3(1.,1.,1.),float3(.61,.69,.58),wetness));
}
"""
wind="""
if (UV.x>1.5) {
    float anchored=smoothstep(.12,1.,w);
    float echo=sin(.83*phase+.013*P.y);
    float bend=anchored*(1.45*wave+.51*echo);
    float edge=(UV.x<3.5 ? (UV.x-2.5)*.29 : 0.)*sin(phase*2.24);
    return float3(bend+.34*edge*anchored,.63*bend,.21*anchored*cos(phase));
}
"""

def revise(src):
    if 'float3 living=' in src:
        return src.replace('if (UV.x>=0.) {',wet+'if (UV.x>=0.) {',1)
    if 'float ripple=.146' in src:
        return src.replace('float ripple=.146',wind+'float ripple=.146')
    if 'float fibres=3.14159' in src:
        return src.replace('float2 st=saturate(UV.xy);','''float2 st=saturate(UV.xy);
if (UV.x>1.5) st.x=UV.x-2.*floor(.5*UV.x);''')
    if 'float thickness=' in src:
        return '''if (UV.x>5.5) return Tint.rgb*float3(.16,.072,.026);
if (UV.x>3.5) return Tint.rgb*.17;
if (UV.x>1.5) return Tint.rgb*float3(1.19,1.12,.73)*(.29+.47*(1.-UV.y)+.15*Ribs.z-.18*Ribs.x);
'''+src
    if 'return .73-' in src:
        return '''if (UV.x>5.5) return .92;
if (UV.x>3.5) return .64;
if (UV.x>1.5) return .42+.24*smoothstep(.02,.33,1.-UV.y)-.06*Ribs.y;
'''+src
    if 'stone=step(-3.5' in src:
        return '''if (UV.x>5.5) return normalize(float3(Micro.xy*.82,1.));
if (UV.x>3.5) return normalize(float3(Micro.xy*.19,1.));
'''+src
    if '.035*UV.x' in src:
        return '''if (UV.x>5.5) return float2(.47*(UV.x-6.),4.37*UV.y);
if (UV.x>1.5) return float2(.084*(UV.x-2.),.43*UV.y)+float2(.28,.61);
'''+src
    return src


flags=u.SystemLibrary.get_command_line().lower().split()
path='/Game/Puying/M_PuyingLeaf'
if not g.al.does_asset_exist(path):
    assert '-jincipuyingapply' in flags
    mat=g.al.duplicate_asset('/Game/Qiye/M_QiyeLeaf',path)
    assert mat and mat.get_path_name().startswith(path+'.')
    edits=0
    for node in g.mel.get_material_expressions(mat):
        if isinstance(node,u.MaterialExpressionCustom):
            src=node.get_editor_property('code')
            result=revise(src)
            if result!=src:
                node.set_editor_property('code',result)
                edits+=1
    assert edits==7,edits
    assert g.al.save_loaded_asset(mat,False)
mat=u.load_asset(path)
assert mat and mat.get_editor_property('two_sided')
assert 'TWOSIDEDFOLIAGE' in str(mat.get_editor_property('shading_model')).replace('_','').upper()
codes=[n.get_editor_property('code') for n in g.mel.get_material_expressions(mat)
       if isinstance(n,u.MaterialExpressionCustom)]
for marker in (wind,wet,'UV.x>5.5) return .92','if (UV.x>1.5) st.x=','Micro.xy*.82',
               '.47*(UV.x-6.)','Tint.rgb*float3(1.19','float3 amber='):
    assert sum(marker in src for src in codes)==1,marker
u.log(f'JC_PUYING_ASSET mat={mat.get_name()} custom={len(codes)}')

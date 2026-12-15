"""Qinglu grass on approach ground batches. Keep Quanting available for comparison."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0,str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import surface_materials as g

# Grass veins run longitudinally, unlike the branching veins on broad leaves.
# Derivative filtering fades them before their spacing falls below a pixel.
ribs="""
float2 st=saturate(UV.xy);
float s=st.x*2.-1.;
float t=1.-st.y;
float width=2.*fwidth(st.x);
float fade=1.-smoothstep(.039,.235,width);
float ribWidth=.027+.034*st.y;
float rib=fade*(1.-smoothstep(.0,ribWidth+width,abs(s)))*ribWidth/(ribWidth+width);
float fibres=3.14159*(8.5*s+.56*sin(2.61*t+.7*s));
float veins=(.5+.5*cos(fibres))*(1.-smoothstep(.62,3.1,fwidth(fibres)))*fade;
float rim=smoothstep(.76,.992,abs(s))*fade;
return float4(rib,veins,rim,clamp(17.*s,-1.,1.)*(rib*.21-rim*.082));
"""

grass="""
    float tip=saturate(1.-UV.y);
    float yellow=saturate(1.9*(c.r-c.g)+.42);
    float3 growth=lerp(float3(.55,.72,.73),float3(.94,1.03,.84),smoothstep(.0,.88,tip));
    float3 fibres=float3(.27,.22,.12)*Ribs.x+float3(.123,.108,.079)*(Ribs.y-.25);
    float3 living=c*growth*(1.+.32*grain+fibres+Ribs.z*float3(.12,.092,.034));
    float dry=smoothstep(.88,1.,tip)*(.10+.36*yellow);
    return saturate(lerp(living,living*float3(1.34,.92,.64),dry));
"""

loam="""
    float moss=smoothstep(-.16,.089,grain*.62+loose+(c.g-c.r)*1.45);
    float3 humus=c*float3(.93,.85,.71);
    float3 cushion=c.g*float3(.74,1.11,.52);
    return saturate(lerp(humus,cushion,moss)*(.49+.51*aggregate)*(.83+.32*loose));
"""

def revised(src):
    if 'float angle=t*46.' in src:
        return ribs
    if 'float3 blade=c*age' in src:
        i=src.index('if (UV.x>=0.) {')+len('if (UV.x>=0.) {')
        src=src[:i]+grass+src[src.index('}',i):]
        i=src.index('if (UV.x< -2.5) {')+len('if (UV.x< -2.5) {')
        return src[:i]+loam+src[src.index('}',i):]
    if 'float thickness=.32' in src:
        return src.replace('.32+.35*saturate(1.-UV.y)+.16*Ribs.z-.14*Ribs.x',
                           '.27+.47*smoothstep(.04,.91,1.-UV.y)+.18*Ribs.z-.16*Ribs.x')
    if 'return .58+.095' in src:
        return src.replace('.58+.095*abs(UV.x*2.-1.)+.07*Ribs.x',
                           '.73-.073*Ribs.y+.047*abs(UV.x*2.-1.)+.031*Ribs.x')
    if 'return UV.x>=0. ? .28' in src:
        return src.replace('.28 : .145','.197 : .145')
    if 'float phase=Seconds*1.56' in src:
        return src.replace('return float3(.66*wave,.41*wave,.14*cos(phase))*w*w;', """
float ripple=.146*sin(phase*2.36+dot(P.xy,float2(.046,.052)));
return float3(.62*wave+ripple*w,.39*wave-.66*ripple*w,.124*cos(phase))*w*w;
""")
    return src


path='/Game/Qinglu/M_QingluGrass'
apply='-jinciqingluapply' in u.SystemLibrary.get_command_line().lower().split()
if not g.al.does_asset_exist(path):
    assert apply,path
    mat=g.al.duplicate_asset('/Game/Quanting/M_QuantingLeaf',path)
    assert mat and mat.get_path_name().startswith(path+'.')
    changed=0
    for node in g.mel.get_material_expressions(mat):
        if isinstance(node,u.MaterialExpressionCustom):
            src=node.get_editor_property('code')
            new=revised(src)
            if new!=src:
                node.set_editor_property('code',new)
                changed+=1
    assert changed==6,changed
    assert g.al.save_loaded_asset(mat,False)
mat=u.load_asset(path)
assert mat and mat.get_editor_property('two_sided')
assert 'TWOSIDEDFOLIAGE' in str(mat.get_editor_property('shading_model')).replace('_','').upper()
nodes=g.mel.get_material_expressions(mat)
text='\n'.join(n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom))
for phrase in ('float fibres=','float3 living=','float3 cushion=','.27+.47*smoothstep',
               '.73-.073*Ribs.y','.197 : .145','float ripple=.146'):
    assert phrase in text,phrase
u.log(f'JC_QINGLU_GRASS apply={int(apply)} graph={len(nodes)} mat={mat.get_path_name()}')

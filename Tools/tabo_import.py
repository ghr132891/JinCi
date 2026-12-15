"""Build only the active wake variant. Reuse Dilu, shore and lily responses."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import dilu
import surface_materials as g
import yihe_water
from taiting_import import bank_parameters

names=('Landing','StrideA','StrideB','StrideC')
def inputs():
    params={}
    for i,name in enumerate(names):
        node=g.node('VectorParameter',-3780,1240+i*320,parameter_name=name,
                    default_value=u.LinearColor(0.,0.,-1.,0.))
        params[name]=g.code(name+' position, age and amplitude','return float4(EventXYZ,Gain);',
                            -3340,1240+i*320,4,EventXYZ=node,Gain=(node,'A'))
    return params

# Centimetres, seconds. The first crest outruns a train of finer waves.
# A slight local drift and the two underlying normals break the symmetry.
def response(name):
    return """
{
    float4 strike="""+name+""";
    float life= strike.z;
    float2 offset=P.xy-strike.xy-float2(5.,-3.)*life;
    float rr=dot(offset,offset);
    [branch] if(life>=0. && life<1.2 && rr<34000.)
    {
        float rad=sqrt(max(.0001,rr));
        float2 outward=offset/max(1.5,rad);
        float advance=(87.+22.*min(1.,strike.w))*life+12.*sqrt(life);
        float distortion=dot(outward,swell*.8+crossFlow*.55);
        float delta=rad-advance+min(3.,.028*rad)*distortion;
        float span=delta>0. ? 10.+3.*life : 16.+30.*life;
        float band=1.-smoothstep(.05,1.,abs(delta)/span);
        float train=sin(delta*(.36-.072*life)-.0038*delta*delta);
        float gate=smoothstep(.0,.062,life)*(1.-smoothstep(.48,1.20,life));
        float decay=rsqrt(1.+.074*rad);
        float capillary=1.-smoothstep(2.8,8.,footprint);
        float crest=band*train*decay*gate*capillary*(1.-.89*Leaf.r);
        slope+=outward*(.276*strike.w*crest);
    }
}
"""

tide=bank_parameters()
tide.slope+=dilu.packet()+''.join(response(name) for name in names)
tide.wake_inputs=inputs
apply='-jincitaboapply' in u.SystemLibrary.get_command_line().lower().split()
water=yihe_water.make_water(apply,folder='/Game/Tabo',name='TaboWater',tide=tide,shore='Taiting')
nodes=g.mel.get_material_expressions(water)
assert {str(n.get_editor_property('parameter_name')) for n in nodes
        if isinstance(n,u.MaterialExpressionVectorParameter)}==set(names)
assert any(tide.slope in n.get_editor_property('code') for n in nodes
           if isinstance(n,u.MaterialExpressionCustom))
u.log(f'JC_TABO_ASSET material={water.get_name()} events={len(names)}')

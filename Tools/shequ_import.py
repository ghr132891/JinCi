"""Build the first crossing with its drifting leaves, and the two silty crossings."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0,str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import surface_materials as g
from piaoxing_water import custom
import huilan_water
import chengli_water
import suhen_water

wake="""
float2 xy=float2(P.x-Channel.x,P.y);
float span=length(fwidth(P.xy));
float attenuation=(1.-smoothstep(1.7,5.8,span))*smoothstep(.4,9.,Channel.y-abs(xy.x));
float3 signal=0.;
// The stationary meniscus follows each shin even after the wake has decayed.
[branch] if (attenuation>0. && BootL.z+BootR.z>0.)
{
    float3 ankles[2]={BootL,BootR};
    [unroll] for(int j=0;j<2;++j)
    {
        float2 a=xy-ankles[j].xy;
        float d=sqrt(dot(a,a)+.25);
        float margin=d-9.4+.58*cos(a.y*.6+a.x*.33);
        float rim=exp2(-.23*margin*margin);
        float drift=exp2(-.013*dot(a-float2(0.,5.),a-float2(0.,5.)));
        signal.xy+=a/d*(.33*rim-.055*drift)*ankles[j].z;
        signal.z+=(.46*rim+.19*drift)*ankles[j].z;
    }
}
[branch] if (attenuation>0. && (StepA.w+StepB.w+StepC.w)>0.)
{
    float4 hits[3]={StepA,StepB,StepC};
    [unroll] for(int i=0;i<3;++i)
    {
        float4 hit=hits[i];
        float age=hit.z;
        float2 p=xy-hit.xy-float2(0.,19.*age);
        [branch] if(hit.w>0. && dot(p,p)<26569.)
        {
            float radius=6.+age*(176.-40.*age);
            float fade=hit.w*(1.-smoothstep(.42,1.14,age));
            float2 q=p*float2(1.04,.96);
            float r=sqrt(dot(q,q)+.4);
            float rough=.77*sin(.158*p.x+.113*p.y-4.1*age)+.55*sin(.29*p.y-.087*p.x+2.8*age);
            float front=r-radius+rough;
            float band=exp2(-.009*front*front);
            float tail=exp2(-.0048*(front+15.)*(front+15.));
            float slope=sin(front*.46)*band+.49*sin(.54*front+.6)*tail;
            float strength=fade*rsqrt(.55+.040*radius);
            signal.xy+=q/r*(.46*strength*slope);
            float bubbles=saturate(.39+.53*rough+.33*cos(.81*q.x-.63*q.y+age*6.));
            signal.z+=strength*(.19+.61*bubbles)*(.3*band+exp2(-.18*front*front)+.22*tail);
            // Return a weaker pulse off the nearest sloping lip.
            float2 back=float2(2.*sign(hit.x)*Channel.y-xy.x-hit.x,p.y);
            float d=sqrt(dot(back,back)+.4);
            float echo=d-radius+rough*.55;
            signal.xy+=float2(-back.x,back.y)/d*(.15*step(1.,abs(hit.x))*strength*sin(.43*echo)*exp2(-.006*echo*echo));
        }
    }
}
return signal*attenuation;
"""


def build(source,path,wave):
    old=u.load_asset(source)
    expected=[n.get_editor_property('code').strip() for n in custom(old)]
    light=chengli_water.light.strip()
    edits={wave.strip():wave.strip().replace('slope*=lerp','slope+=Ford.xy;\nslope*=lerp'),
           light:light.replace('return reflected*tint*fres','return float3(.15,.224,.232)*Ford.z+reflected*tint*fres')}
    for a,b in edits.items():
        assert expected.count(a)==1 and b!=a
        expected[expected.index(a)]=b
    assert suhen_water._INK.strip() in expected
    expected+= [wake.strip()]+['return float4(XYA,Gain);']*3
    tags=('StepA','StepB','StepC')
    if not g.al.does_asset_exist(path):
        assert '-jincishequapply' in u.SystemLibrary.get_command_line().lower().split()
        mat=g.mat=g.al.duplicate_asset(source,path)
        assert mat and mat!=old
        pos,=[n for n in g.mel.get_material_expressions(mat) if isinstance(n,u.MaterialExpressionWorldPosition)]
        channel,=[n for n in custom(mat) if 'return float4(Info,Load);' in n.get_editor_property('code')]
        steps={}
        for i,tag in enumerate(tags):
            v=g.node('VectorParameter',-4200,1250+270*i,parameter_name=tag,
                     default_value=u.LinearColor(0.,0.,0.,0.))
            steps[tag]=g.code(tag,'return float4(XYA,Gain);',-3750,1250+270*i,4,XYA=v,Gain=(v,'A'))
        for i,tag in enumerate(('BootL','BootR')):
            steps[tag]=g.node('VectorParameter',-3750,2120+260*i,parameter_name=tag,
                              default_value=u.LinearColor(0.,0.,0.,0.))
        pulse=g.code('Boot wake, drift and bank return',wake,-3210,1320,3,P=pos,Channel=channel,**steps)
        for n in custom(mat):
            key=n.get_editor_property('code').strip()
            if key in edits:
                pin=u.CustomInput()
                pin.set_editor_property('input_name','Ford')
                n.set_editor_property('inputs',list(n.get_editor_property('inputs'))+[pin])
                n.set_editor_property('code',edits[key])
                g.wire(pulse,n,'Ford')
        assert g.al.save_loaded_asset(mat,False)
    mat=u.load_asset(path)
    assert sorted(n.get_editor_property('code').strip() for n in custom(mat))==sorted(expected)
    assert set(tags+('Channel','BootL','BootR'))<=set(map(str,g.mel.get_vector_parameter_names(mat)))
    pulse,=[n for n in custom(mat) if n.get_editor_property('code')==wake]
    for n in custom(mat):
        if n.get_editor_property('code') in edits.values():
            assert pulse in g.mel.get_inputs_for_material_expression(mat,n)
    u.log(f'JC_SHEQU_MATERIAL {mat.get_name()} nodes={len(expected)} steps=3')


if __name__=='__main__':
    build('/Game/Piaoxing/M_HuilanWater','/Game/Piaoxing/M_ShequFanWater',huilan_water.wave)
    build('/Game/Chengli/M_ChengliWater','/Game/Chengli/M_ShequWater',suhen_water._WAVE)

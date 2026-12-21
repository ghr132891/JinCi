"""Near-field water response around the player at the fish pond stairways."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0,str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import surface_materials as g

source="""
// UV is in local centimetres, P is the world-space water position.
float2 q=UV.xy;
float2 ab=abs(P.xy);
float basin=1.-smoothstep(2997.,3000.,max(ab.x,ab.y));
float stair=(1.-smoothstep(3246.,3250.,ab.x))*(1.-smoothstep(416.,420.,ab.y));
float fade=max(basin,stair)*(1.-smoothstep(131.,174.,length(q)));
float2 fwd=Keel.xy;
float2 side=float2(-fwd.y,fwd.x);
float clock=Keel.z;
float scale=Keel.w;
float speed=Flow.z;
float2 travel=Flow.xy;
float facing=dot(q,travel)*rsqrt(max(dot(q,q),1.));
float2 p=float2(dot(q,fwd),dot(q,side));
float2 r=p/float2(.76,1.);
float L=length(r);
float a=atan2(r.y,r.x+.0001);
float chop=sin(a*5.+clock*4.)*.64+cos(a*9.-clock*3.)*.44+sin(a*14.+clock*6.)*.21;
float d=L-(14.+11.*scale+chop);
float3 water=float3(.009,.035,.035);
float2 slope=float2(0.,0.);
float front=smoothstep(-.45,1.,facing)*speed;
float bow=d-(1.+front*5.);
float wet=saturate(.48+.52*scale);
float shade=(1.-smoothstep(1.,16.,d))*wet;
float lip=(1.-smoothstep(.6,3.3,abs(bow)))*(.36+.56*front)*wet;
float2 radial=q*rsqrt(max(dot(q,q),1.));
slope+=radial*(sin(bow*.68)*exp(-abs(bow)*.135)*(.33+.58*front));
float eddy=sin(d*.51-clock*4.-.9*chop)*exp(-abs(d-11.)*.060);
slope+=radial*eddy*(.094+.09*speed)*wet;
// The bow turns immediately but the last five displaced crests remain
// in world space. Fading expanding arcs survive a stop or reversal.
float4 hits[5]={Trace0,Trace1,Trace2,Trace3,Trace4};
float crest=0.;
[unroll] for (int i=0;i<5;i++){
    float4 h=hits[i];
    float2 delta=P.xy-h.xy;
    float dist=length(delta);
    float2 dir=delta/max(1.,dist);
    float t=h.z;
    float k=h.w*(1.-smoothstep(.08,.57,t));
    float arc=dist-(18.+t*96.+1.2*sin(dot(delta,float2(.057,.099))+t*4.));
    float spread=1.-smoothstep(3.,18.,abs(arc));
    float wave=spread*sin(.36*arc);
    slope+=dir*(.25*k*wave);
    crest+=k*spread*max(0.,wave);
}
float3 N=normalize(float3(-slope,1.));
float3 R=reflect(-Eye,N);
float sky=smoothstep(.04,.83,R.z);
float glint=pow(saturate(dot(R,normalize(float3(.55,.30,.78)))),42.);
float fragment=.5+.5*sin(a*22.+clock*6.+chop*4.);
float fizz=lip*(.21+.79*fragment)*(.29+.71*front);
float light=saturate(length(slope)*1.48+.17*crest+fizz);
float3 pearl=lerp(float3(.035,.088,.082),float3(.48,.71,.81),sky);
float3 col=lerp(water,pearl,light)+float3(1.,.96,.82)*(fizz*.46+glint*light);
float alpha=saturate(.61*shade+.54*light+fizz*.56+.09*abs(eddy)*wet);
return float4(col,alpha*fade*Flow.w);
"""
if __name__=='__main__':
    g.M='/Game/Yingbo'
    path=g.M+'/M_FenshuiEdge'
    tags=['Keel','Flow']+[f'Trace{i}' for i in range(5)]
    if not g.al.does_asset_exist(path):
        assert '-jincifenshuiapply' in u.SystemLibrary.get_command_line().lower().split()
        g.start('FenshuiEdge')
        g.mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
        g.mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        params={}
        for i,tag in enumerate(tags):
            v=g.node('VectorParameter',-2160,410+224*i,parameter_name=tag,
                     default_value=u.LinearColor(0.,0.,0.,0.))
            params[tag]=g.code(tag,'return float4(Data,Gain);',-1710,410+224*i,4,Data=v,Gain=(v,'A'))
        film=g.code('Contact shadow, bow and receding waves',source,-990,245,4,
                    Eye=g.node('CameraVectorWS',-1480,-332),P=g.node('WorldPosition',-1480,-116),
                    UV=g.node('TextureCoordinate',-1480,112),**params)
        g.output(g.code('Surface glints','return Film.rgb;',-352,70,Film=film),'EMISSIVE_COLOR')
        g.output(g.code('Water edge','return Film.a;',-352,430,1,Film=film),'OPACITY')
        g.finish()
    mat=u.load_asset(path)
    assert mat.get_editor_property('two_sided')
    assert mat.get_editor_property('blend_mode')==u.BlendMode.BLEND_TRANSLUCENT
    assert mat.get_editor_property('shading_model')==u.MaterialShadingModel.MSM_UNLIT
    nodes=g.mel.get_material_expressions(mat)
    assert any(n.get_editor_property('code')==source for n in nodes if isinstance(n,u.MaterialExpressionCustom))
    assert {str(n.get_editor_property('parameter_name')) for n in nodes
            if isinstance(n,u.MaterialExpressionVectorParameter)}==set(tags)
    for prop in ('EMISSIVE_COLOR','OPACITY'):
        assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+prop))
    u.log('JC_FENSHUI_ASSET '+mat.get_name())

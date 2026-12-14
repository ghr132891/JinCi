"""Parallax reflection and two physical arrival times for the lower gallery."""
import unreal as u
import surface_materials as graph
from surface_materials import node, wire, code, sample, output, scalar


def load_bakes(src,folder,create):
    textures={}
    for layer in ('HallY','HallX','PostY','PostX'):
        name='T_Well'+layer
        path=folder+'/'+name
        if not graph.al.does_asset_exist(path):
            assert create and (src/(name+'.png')).is_file(),name
            task=u.AssetImportTask()
            for k,v in dict(filename=str(src/(name+'.png')),destination_path=folder,
                            automated=True,save=False,replace_existing=False).items():
                task.set_editor_property(k,v)
            graph.tools.import_asset_tasks([task])
            tex=task.get_objects()[0]
            for k in ('address_x','address_y'):
                tex.set_editor_property(k,u.TextureAddress.TA_CLAMP)
            tex.set_editor_property('srgb',True)
            assert graph.al.save_loaded_asset(tex,False)
        tex=u.load_asset(path)
        assert isinstance(tex,u.Texture2D) and tex.get_editor_property('srgb')
        assert all(tex.get_editor_property(k)==u.TextureAddress.TA_CLAMP for k in ('address_x','address_y'))
        textures[layer]=tex
    return textures


def pool(textures):
    # Normals are in world space. Keep the small gravity waves distinct from
    # the larger, short-lived impulses of the timber and the weight.
    graph.mat.set_editor_property('tangent_space_normal',False)
    p=node('WorldPosition',-4040,30)
    eye=node('CameraVectorWS',-3970,-307)
    t=node('Time',-4040,358)
    wake=node('VectorParameter',-3700,870,parameter_name='Wake',default_value=u.LinearColor(0.,0.,-1.,-1.))
    uv1=code('Deep current','return P.yx/float2(1590.,995.)+T*float2(.006,.009);',
             -3660,-130,2,P=p,T=t)
    uv2=code('Diffracted light','return float2(P.x-P.y,P.x+P.y)/736.+T*float2(.012,-.008);',
             -3660,240,2,P=p,T=t)
    a=sample('Spring_N',-3300,-140,uv1)
    b=sample('Spring_N',-3300,240,uv2)
    waves=code('Puppet entry and counterweight strike',"""
float2 off=P.xy-float2(2900.,3950.)-Pulse.xy;
float d=length(off);
float2 age=float2(Pulse.z,Second);
float2 delta=d-float2(108.,76.)-max(age,0.)*float2(329.,416.);
float2 power=step(0.,age)*(1.-smoothstep(.25,1.53,age))*float2(.45,1.);
float2 crest=power*exp(-abs(delta)*.019);
float2 phase=delta*float2(.091,.119);
float slope=dot(crest,cos(phase));
float foam=dot(crest,pow(.5+.5*sin(phase),float2(5.,5.)));
float plume=dot(power,exp(-max(age,0.)*6.))*exp(-.000053*d*d);
float2 q=abs(P.xy-float2(2900.,3950.));
float2 u=q-float2(q.x<400.?200.:600.,685.);
float2 v=q-float2(935.,q.y<185.?0.:370.);
float2 base=dot(u,u)<dot(v,v)?u:v;
float reach=length(base);
float drift=reach-66.+A.y*12.+B.x*9.;
float calm=exp(-.041*abs(drift));
float ripple=sin(.38*drift-1.49*T+sin(q.x*.071));
foam+=calm*(.11+.09*ripple)*saturate(.71+3.9*A.x);
float2 n=A.xy*.27+B.xy*.19+off/max(d,.001)*slope*.26;
n+=sign(P.xy-float2(2900.,3950.))*base/max(1.,reach)*ripple*calm*.16;
return float4(n,foam,plume);
""",-2760,358,4,P=p,T=t,A=a,B=b,Pulse=wake,Second=(wake,'A'))
    normal=code('Surface normal','return normalize(float3(N.xy,1));',-2020,875,N=waves)
    output(normal,'NORMAL')
    # For each of the two rectangular shells, trace the reflection ray
    # to its first side. Post RGB and opacity are sampled separately.
    ray=code('Rippled sightline',"""
return reflect(-Eye,normalize(float3(N.xy*.70,1)));
""",-2350,-398,Eye=eye,N=waves)
    projections={}
    samples={}
    for i,(layer,dims) in enumerate([('Hall','float2(1140.,890.)'),('Post','float2(935.,685.)')]):
        y=-1380+868*i
        projected=code(layer+' hit and side',"""
float2 q=P.xy-float2(2900.,3950.);
float2 box="""+dims+""";
float2 len=(box-sign(R.xy)*q)/max(.0001,abs(R.xy));
float3 hit=float3(q,-860.)+min(len.x,len.y)*R;
float face=step(len.x,len.y);
float inside=1.-smoothstep(0.,8.,max(abs(q.x)-box.x,abs(q.y)-box.y));
return float4(.5+lerp(hit.x/2640.,-hit.y/2140.,face),-hit.z/880.,face,inside);
""",-1860,y,4,P=p,R=ray)
        projections[layer]=projected
        uv=code(layer+' projection','return clamp(V.xy,.002,.998);',-1480,y,2,V=projected)
        for k,axis in enumerate('YX'):
            tex=node('TextureSample',-1150,y+k*398,texture=textures[layer+axis],
                     sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
            wire(uv,tex,'UVs')
            samples[layer+axis]=tex
    reflection=code('Near post silhouettes over the outer screen',"""
float3 wall=lerp(HY.rgb,HX.rgb,H.z);
float3 column=lerp(PY.rgb,PX.rgb,Q.z);
float alpha=lerp(AY,AX,Q.z)*Q.w;
float3 dim=float3(.006,.014,.022);
float3 high=lerp(wall,dim,1.-smoothstep(-.02,.089,H.y));
float3 light=lerp(high,column,alpha);
float ndv=saturate(dot(N,Eye));
float fres=.29+.76*pow(1.-ndv,2.5);
float glint=smoothstep(.12,.72,light.r-light.b*.26);
float3 cold=light*float3(.79,.75,.76)*fres;
float3 lamps=float3(1.,.42,.124)*glint*.53;
float sparkle=saturate(.47+W.x*4.+W.y*3.);
float foam=saturate(W.z*(.4+sparkle)+W.w*.61);
return cold+lamps+float3(.009,.034,.039)*(.72+sparkle*.56)+float3(.44,.77,.71)*foam;
""",-560,-381,Eye=eye,N=normal,W=waves,H=projections['Hall'],Q=projections['Post'],
        HY=samples['HallY'],HX=samples['HallX'],PY=samples['PostY'],PX=samples['PostX'],
        AY=(samples['PostY'],'A'),AX=(samples['PostX'],'A'))
    output(reflection,'EMISSIVE_COLOR')
    output(code('Deep jade',"""
float2 d=abs(P.xy-float2(2900.,3950.))/float2(1040.,790.);
float bank=smoothstep(.79,1.,max(d.x,d.y));
return lerp(float3(.006,.034,.038),float3(.026,.091,.068),bank)*(.91+W.y*1.3);
""",-483,431,P=p,W=waves),'BASE_COLOR')
    scalar(.215,'ROUGHNESS',860)
    scalar(.06,'SPECULAR',977)

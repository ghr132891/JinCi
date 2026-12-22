"""Jianbo. A shallow, walkable theatre mirror with a locally baked upper hemisphere."""
from pathlib import Path
import sys
import unreal as u

root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0, str(root / "Tools"))
import surface_materials as g

# Two decaying wave packets. Step.xy in centimetres relative to the apron,
# Step.z age in gameplay seconds, or negative when inactive.
WAVE = """
float2 delta=P.xy-Box.xy;
float2 gap=Box.zw-abs(delta);
float edge=max(0.,min(gap.x,gap.y));
float pixel=length(fwidth(P.xy));
float nearField=1.-smoothstep(1.,7.,pixel);
float2 slope=Broad.xy*.081+Fine.yx*(.025+.052*nearField);
float2 bank=sign(delta)*float2(step(gap.x,gap.y),step(gap.y,gap.x));
float fringe=1.-smoothstep(1.,34.,edge);
slope+=bank*fringe*(.053*exp(-.46*edge)+nearField*.011*sin(.48*edge+2.7*Sec+Fine.x));
float2 wakes=0.;
[unroll] for(int i=0;i<2;++i) {
    float3 pulse=i==0?StepA:StepB;
    float2 r=delta-pulse.xy;
    float d=length(r);
    float t=pulse.z;
    float offset=d-164.*t;
    float env=smoothstep(0.,.056,t)*(1.-smoothstep(.26,.93,t));
    float v=.088*env*exp(-.0023*offset*offset)*sin(.36*offset+.02*d);
    wakes+=r/max(2.,d)*v;
}
slope+=wakes*nearField;
slope*=lerp(.28,1.,nearField);
return float4(normalize(float3(slope,1.)),pixel);
"""

BED = """
float2 local=P.xy-Box.xy;
float2 gap=Box.zw-abs(local);
float edge=max(0.,min(gap.x,gap.y));
float depth=smoothstep(0.,87.,edge);
float facing=saturate(dot(Eye,Wave.xyz));
float2 tile=BedXY/float2(82.,56.);
tile.x+=.5*frac(.5*floor(tile.y))*2.;
float2 joint=abs(frac(tile+.5)-.5)*float2(82.,56.);
float feather=.43+.53*Wave.w;
float seam=(1.-smoothstep(.24,.24+feather,min(joint.x,joint.y)))*(1.-smoothstep(1.,5.,Wave.w));
float stain=saturate(.42+1.9*(Silt.g-.42)+.36*(Dust-.5));
float3 stone=lerp(float3(.065,.071,.055),float3(.193,.169,.11),stain);
stone*=1.-.41*seam;
float3 pool=lerp(stone,float3(.017,.086,.073),depth*(.63+.23*(1.-facing)));
float moss=(1.-smoothstep(4.,32.,edge))*smoothstep(.35,.67,stain);
pool=lerp(pool,float3(.053,.074,.031),.69*moss);
float lace=pow(saturate(1.-abs(19.*(Wave.x+.68*Wave.y))),5.);
return pool*(.28+.72*smoothstep(.0,14.,edge))*(.54+.46*facing+.16*lace*facing);
"""

DOME = """
// Project onto the stage facade or the side walls before looking up the
// direction relative to the capture point. The gate opens to a distant court.
float2 q=P.xy-Box.xy;
float3 r=reflect(-Eye,Wave.xyz);
r.z=max(.003,r.z);
float3 hit=(float3(r.x>0.?443.:6200.,2440.,571.)-float3(sign(r.xy)*q,0.))/max(abs(r),.0001);
float t=min(hit.z,min(hit.x,hit.y));
float3 local=float3(q,-6.1)+r*t;
float through=smoothstep(.0,.29,r.x)*(1.-smoothstep(556.,651.,abs(local.y)))
             *(1.-smoothstep(403.,535.,local.z));
float3 farRay=float3(q,-6.1)+r*min(hit.y,7800.);
float3 d=normalize(lerp(normalize(local),normalize(farRay),through));
float2 uv=float2(.5+atan2(d.y,d.x+.00001)*.159154943,
                 1.-atan2(max(0.,d.z),max(.0001,length(d.xy)))*.636619772);
float lod=clamp(1.04+log2(max(1.,Wave.w))+.58*abs(Wave.y)*12.,1.,5.);
float3 env=Texture2DSampleLevel(Dome,DomeSampler,uv,lod).rgb;
float2 gap=Box.zw-abs(q);
float edge=max(0.,min(gap.x,gap.y));
float dist=min((Box.z-sign(r.x)*q.x)/max(.0001,abs(r.x)),
               (Box.w-sign(r.y)*q.y)/max(.0001,abs(r.y)));
float rim=1.-smoothstep(.32,2.21,dist*r.z);
env=lerp(env,float3(.037,.041,.039),rim);
float v=1.-saturate(dot(Eye,Wave.xyz));
float fres=.042+.094*v+.74*pow(v,4.);
float shade=.38+.62*smoothstep(0.,12.,edge);
float contact=1.-smoothstep(.14,1.4,abs(edge-.78+Wave.x*6.));
float light=pow(saturate(.18+Wave.x*6.8-Wave.y*8.4),6.);
return env*float3(.93,1.03,1.06)*fres*shade + float3(.82,.96,.89)*(.021*contact+.038*light);
"""


RAY = """
float2 gap=Box.zw-abs(P.xy-Box.xy);
float3 dir=refract(-Eye,Wave.xyz,.7502);
return P.xy+(.5+11.*smoothstep(0.,88.,min(gap.x,gap.y)))*(dir.xy/max(.52,-dir.z)+2.7*Wave.xy);
"""


def build(tex, *, folder='/Game/Jianbo', label='JianboWater', reflection=None, wave_code=WAVE, bed_code=BED, lesson=False,
          ray_code=RAY, animated_bed=False, imprint=False, roughness=None, specular=.047):
    g.M=folder
    g.folder='/Game/Courtyard'
    g.start(label)
    g.mat.set_editor_property('two_sided',False)
    g.mat.set_editor_property('tangent_space_normal',False)
    p=g.node('WorldPosition',-3700,-330)
    eye=g.node('CameraVectorWS',-3700,-676)
    sec=g.node('Time',-3700,528)
    def param(name,y,values):
        return g.node('VectorParameter',-3700,y,parameter_name=name,default_value=u.LinearColor(*values))
    bounds=param('Apron',-75,(-19695.,0.,398.,504.))
    box=g.code('Apron centre and half extents','return float4(Info,Span);',-3330,-75,4,Info=bounds,Span=(bounds,'A'))
    def normal(label,expr,y):
        uv=g.code(label,'return '+expr+';',-3270,y,2,P=p,Sec=sec)
        return g.sample('Spring_N',-2870,y,uv)
    a=normal('Cross breeze','float2(P.x+Sec*8.,P.y-Sec*12.)/239.',330)
    b=normal('Broken ripples','float2(.79*P.y-.61*P.x+Sec*5.,.61*P.y+.79*P.x+Sec*9.)/81.',684)
    wave=g.code('Paving contact and footfalls',wave_code,-2410,285,4,P=p,Sec=sec,Box=box,Broad=a,Fine=b,
                StepA=param('StepA',952,(0.,0.,-1.,0.)),StepB=param('StepB',1275,(0.,0.,-1.,0.)),
                **({'Lesson':param('LessonPulse',1590,(0.,0.,-1.,0.))} if lesson else {}),
                **({'PrintWave':param('PrintWave',1880,(0.,0.,-1.,0.))} if imprint else {}))
    g.output(g.code('World surface normal','return Wave.xyz;',-550,952,Wave=wave),'NORMAL')
    xy=g.code('Ray to submerged stone',ray_code,-2050,350,2,P=p,Box=box,Wave=wave,Eye=eye)
    uv=g.code('Bed mineral scale','return Pos/101.;',-1730,658,2,Pos=xy)
    silt=g.sample('Silt_C',-1390,658,uv)
    g.output(g.code('Submerged flagstones',bed_code,-829,92,P=p,Box=box,Eye=eye,Wave=wave,BedXY=xy,
                    Silt=silt,Dust=(silt,'A'),**({'Sec':sec} if animated_bed else {})),'BASE_COLOR')
    dome=g.node('TextureObject',-1890,-745,texture=tex,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
    if reflection:
        source, extra = reflection(param)
    else:
        source, extra = DOME, {}
    g.output(g.code('Theatre and courtyard',source,-914,-651,P=p,Box=box,Eye=eye,Wave=wave,
                    Dome=dome,**extra),'EMISSIVE_COLOR')
    g.output(g.code('Ripple roughness',roughness or 'return .192+.062*smoothstep(.75,6.,Wave.w);',-550,559,1,Wave=wave),'ROUGHNESS')
    g.scalar(specular,'SPECULAR',739)
    g.finish()


if __name__=='__main__':
    apply='-jincijianboapply' in u.SystemLibrary.get_command_line().lower().split()
    folder='/Game/Jianbo'
    name=folder+'/T_JianboDome'
    path=folder+'/M_JianboWater'
    if apply and not g.al.does_asset_exist(name):
        task=u.AssetImportTask()
        for key,value in dict(filename=str(root/'Saved/Jianbo/T_JianboDome.png'),destination_path=folder,
                              automated=True,replace_existing=False,save=False).items():
            task.set_editor_property(key,value)
        g.tools.import_asset_tasks([task])
        tex=u.load_asset(name)
        tex.set_editor_property('srgb',True)
        tex.set_editor_property('address_y',u.TextureAddress.TA_CLAMP)
        tex.set_editor_property('address_x',u.TextureAddress.TA_WRAP)
        assert g.al.save_loaded_asset(tex,False)
    tex=u.load_asset(name)
    assert tex and tex.get_editor_property('srgb')
    assert tex.blueprint_get_size_x()==4096 and tex.blueprint_get_size_y()==1024
    if not g.al.does_asset_exist(path):
        assert apply,path
        build(tex)
    mat=u.load_asset(path)
    assert mat and not mat.get_editor_property('two_sided') and not mat.get_editor_property('tangent_space_normal')
    assert set(map(str,g.mel.get_vector_parameter_names(mat)))=={'Apron','StepA','StepB'}
    nodes=g.mel.get_material_expressions(mat)
    texts={n.get_editor_property('code').strip() for n in nodes if isinstance(n,u.MaterialExpressionCustom)}
    for snippet in (BED,WAVE,DOME):
        assert snippet.strip() in texts
    assets={n.get_editor_property('texture').get_name() for n in nodes
            if isinstance(n,(u.MaterialExpressionTextureSample,u.MaterialExpressionTextureObject))}
    assert assets=={'T_JianboDome','T_Silt_C','T_Spring_N'}
    u.log(f'JC_JIANBO_WATER apply={int(apply)} graph={len(nodes)} textures={len(assets)}')

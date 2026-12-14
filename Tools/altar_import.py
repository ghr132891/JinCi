"""Create only absent art under /Game/Altar. Omit -JinCiAltarApply for verification."""
from pathlib import Path
import sys
import unreal as u
flags=set(u.SystemLibrary.get_command_line().lower().split())
assert {'-jinciimportsanctum','-jincialtar'}<=flags
apply='-jincialtarapply' in flags
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as graph
from surface_materials import node,code,output,sample,scalar
from mesh_io import sculpture_manifest,check_sculpture

folder=graph.M='/Game/Altar'
src=root/'Saved/Altar/mesh'
names=['Altar'+part for part in ('Shrine','Bent','Lattice','Spill')]
info=sculpture_manifest(src,folder,names,apply)

def finishwork(key):
    c=node('VertexColor',-1600,-438)
    p=node('WorldPosition',-1600,83)
    if key=='Paper':
        output(code('Blue hour through hemp paper',"""
float3 q=P-float3(15000.,0.,7000.);
float fleck=cos(q.x*1.78+sin(q.z*.89))*cos(q.z*1.31)*.031;
float leaves=sin(q.x*.027+q.z*.033+sin(q.x*.039))+.56*cos(q.x*.053-q.z*.041);
float spread=.34+.42*smoothstep(374.,570.,q.z+leaves*25.);
return C.rgb*float3(.72,.89,1.02)*(spread+fleck)*(.87+.15*leaves)*(q.y>0.?2.37:1.79);
""",-467,-413,C=c,P=p),'EMISSIVE_COLOR')
        scalar(.014,'BASE_COLOR',68)
        scalar(.8,'ROUGHNESS',200)
        return
    kind=dict(Lacquer='Timber',Skin='Scroll',Silk='Lacquer',Bronze='Glaze')[key]
    grain='float2(.35,.21)' if key=='Lacquer' else 'float2(.44,.44)'
    uv=code('Cut grain','return UV*'+grain+';',-1648,425,2,UV=node('TextureCoordinate',-2000,392))
    pigment=sample(kind+'_C',-1266,379,uv)
    grain=sample(kind+'_N',-1266,776,uv)
    relief=.24 if key=='Silk' else .58
    output(code('Shallow cuts','return normalize(float3(G.xy*%s,1.));'%relief,-424,784,G=grain),'NORMAL')
    body="""
float3 q=P*.077;
float dust=.32*cos(q.x*.51+q.z+sin(q.y*.94))+.22*sin(q.y+q.x);
float patch=smoothstep(.28,.69,dust+.56*(G.g-.24));
float3 dye=C.rgb*(.81+.15*dust+.69*G.r);
"""
    if key=='Silk':
        body+="""
float2 st=P.yz*.64;
float filigree=abs(cos(st.x+cos(st.y*.7))+cos(st.y+sin(st.x*.53)));
float brocade=(1.-smoothstep(.07,.26,filigree))*(1.-smoothstep(.41,1.4,length(fwidth(st))));
return dye*(.82+.18*brocade);
"""
    elif key=='Bronze':
        body+='return lerp(dye,float3(.04,.128,.104),.63*patch);'
    else:
        body+='return dye*(1.-.25*patch);'
    color=code('Wood, gilt and mineral pigments',body,-845,-449,P=p,C=c,G=pigment)
    output(color,'BASE_COLOR')
    output(code('Bounce from the lanterns',"""
float3 w=P-float3(15000.,0.,7000.);
float alt=smoothstep(560.,757.,w.z);
float lamp=pow(.5+.5*cos((abs(w.y)-327.)*.0095),3.)*smoothstep(1100.,1370.,w.x);
return C.rgb*(float3(.087,.091,.095)+float3(.204,.223,.225)*alt+float3(.22,.115,.038)*lamp);
""",-470,-159,P=p,C=color),'EMISSIVE_COLOR')
    rough=dict(Lacquer=.49,Skin=.63,Silk=.72,Bronze=.32)[key]
    output(code('Wear','return saturate(%s+.23*G.g);'%rough,-417,227,1,G=pigment),'ROUGHNESS')
    scalar(.32,'SPECULAR',428)
    if key=='Bronze':scalar(.67,'METALLIC',601)

def paving():
    p=node('WorldPosition',-2100,-188)
    uv=code('Stone bedding','return P.xy/446.;',-1724,-188,2,P=p)
    chalk=sample('Limestone_C',-1414,46,uv)
    chip=sample('Limestone_N',-1414,436,uv)
    tone=code('Staggered flags and damp risers',"""
float3 q=P-float3(15000.,0.,7000.);
float row=q.y/83.+.5;
float2 band=float2(q.x/166.+.5*frac(floor(row)*.5)*2.,row);
float2 cell=floor(band);
float salt=frac(sin(dot(cell,float2(17.14,64.23)))*9451.);
float2 dist=abs(frac(band+.002*G.r)-.5);
float seam=min((.5-dist.x)*166.,(.5-dist.y)*83.);
float grout=smoothstep(.49,1.48,seam+.5*(G.r-.44));
float wet=1.-smoothstep(435.,684.,abs(q.y)+G.b*74.);
float3 grey=float3(.174,.201,.208)*(.5+.46*salt+.93*G.r);
return float4(grey*(.42+.58*grout)*(1.-.32*wet),.45+.23*G.g-.132*wet);
""",-989,-182,4,P=p,G=chalk)
    output(tone,'BASE_COLOR')
    output(code('Wet stone','return A.a;',-472,252,1,A=tone),'ROUGHNESS')
    output(code('Cleaved surface','return normalize(float3(G.xy*.54,1.));',-484,563,G=chip),'NORMAL')
    output(code('Window light across the steps',"""
float3 q=P-float3(15000.,0.,7000.);
float y=abs(q.y);
float away=1250.-y;
float x=q.x+away*.477;
float pane=abs(frac(x/340.)-.5)*340.;
float slit=1.-smoothstep(111.,154.,pane);
float lines=.69+.25*smoothstep(.018,.37,abs(frac(x/16.)-.5));
float pool=smoothstep(450.,604.,y)*(1.-smoothstep(851.,966.,y));
float edge=1.-smoothstep(1166.,1420.,abs(q.x));
float light=slit*pool*edge*lines*(q.y>0.?.89:.55);
return A.rgb*(float3(.032,.048,.057)+float3(.23,.44,.59)*light);
""",-502,-397,P=p,A=tone),'EMISSIVE_COLOR')
    scalar(.27,'SPECULAR',756)

def water(key):
    graph.mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    p=node('WorldPosition',-2263,-200)
    t=node('Time',-2263,264)
    eye=node('CameraVectorWS',-2263,521)
    if key=='Cascade':
        uv=code('Along the steps',"""
float3 q=P-float3(15000.,0.,7000.);
return float2(q.x/137.,(450.-abs(q.y)-q.z)/268.-T*.49);
""",-1915,-502,2,P=p,T=t)
        ripples=sample('Spring_N',-1480,-512,uv)
        output(code('Falling threads and foam',"""
float3 q=P-float3(15000.,0.,7000.);
float slide=(450.-abs(q.y))*.048-q.z*.065;
float eddy=cos(q.x*.21+sin(slide*1.31-T*1.56)+T*.46+1.42*Wave.y);
float churn=.46*sin(slide*1.3-4.1*T+q.x*.098)+.34*cos(q.x*.64-5.1*T+slide*5.1+eddy);
float fall=smoothstep(0.,1.,(450.-abs(q.y))*.021+Wave.x*.34);
float tip=smoothstep(-1.5,.9,slide+.65*eddy+.42*churn+Wave.x*2.);
float froth=smoothstep(.34,1.06,eddy+churn+2.*Wave.y)*(.16+.62*tip+.19*fall);
float3 normal=normalize(N+float3(Wave.x,Wave.y,.31*churn)*.74);
float edge=pow(saturate(1.-abs(dot(Eye,normal))),3.);
float3 body=lerp(float3(.016,.049,.070),float3(.051,.125,.152),fall)*(.73+.33*churn+.26*eddy+.48*Wave.y);
return body+float3(.189,.291,.308)*(froth+.33*edge+.51*tip)+C.rgb*.105+float3(.63,.76,.71)*pow(edge,5.)*.41;
""",-610,-210,P=p,T=t,Eye=eye,C=node('VertexColor',-1560,-784),N=node('PixelNormalWS',-1560,580),Wave=ripples),'EMISSIVE_COLOR')
        return
    a=code('Main flow','return P.xy/683.+T*float2(.026,-.013);',-1840,-472,2,P=p,T=t)
    b=code('Counterflow','return float2(P.x-P.y,P.x+P.y)/326.-T*float2(.013,.032);',-1840,500,2,P=p,T=t)
    waves=sample('Spring_N',-1460,-490,a)
    ripple=sample('Spring_N',-1460,536,b)
    tint='float3(.012,.029,.037)' if key=='InkPool' else 'float3(.027,.138,.145)'
    output(code('Window and lamp reflections',"""
float3 q=P-float3(15000.,0.,7000.);
float3 n=normalize(float3(A.xy*.51+B.xy*.224,1.));
float3 r=reflect(-Eye,n);
float2 d=(float2(1480.,1191.)-sign(r.xy)*q.xy)/max(abs(r.xy),.001);
float3 wall=q+r*max(0.,min(d.x,d.y));
float side=step(d.y,d.x);
float grid=lerp(wall.y/334.+.5,wall.x/340.,side);
float post=smoothstep(.265,.42,abs(frac(grid)-.5));
float paper=side*(1.-post)*smoothstep(326.,403.,wall.z)*(1.-smoothstep(559.,634.,wall.z));
float beam=.77-.28*cos(grid*6.283185);
float lantern=pow(saturate(.5-.5*cos(grid*6.283185)),15.)*exp(-abs(wall.z-446.)*.012);
float f=pow(1.-saturate(dot(n,Eye)),3.);
float at=clamp(-dot(q.xy,r.xy)/max(.001,dot(r.xy,r.xy)),0.,1600.);
float3 mark=q+r*at;
float idol=(1.-smoothstep(46.,186.,length(mark.xy)))*(1.-smoothstep(425.,571.,mark.z));
float gold=idol*smoothstep(186.,366.,mark.z)*(.62+.31*sin(mark.z*.085+7.*n.x));
float dist=length(q.xy);
float ripple=pow(saturate(.5+.5*cos(.106*dist+9.*n.x-2.61*T)),9.)*exp(-abs(dist-219.)*.013);
float3 depth="""+tint+"""*(.86+.67*n.y+.19*sin(q.x*.039+q.y*.022+T+12.*n.x));
float3 roof=float3(.045,.099,.122)*beam+float3(.122,.243,.28)*paper;
float3 candle=float3(1.,.39,.074)*(lantern*(.265+.57*f)*(1.-idol)+.194*gold);
return depth+roof*(.21+1.02*f)*(1.-idol)+candle+float3(.063,.16,.18)*ripple;
""",-681,-182,P=p,T=t,A=waves,B=ripple,Eye=eye),'EMISSIVE_COLOR')

def make(key):
    path=folder+'/M_'+key
    liquid=key in ('InkPool','ClearPool','Cascade')
    if not graph.al.does_asset_exist(path):
        assert apply,path
        graph.start(key)
        graph.mat.set_editor_property('two_sided',False)
        if not liquid:graph.mat.set_editor_property('used_with_instanced_static_meshes',True)
        if liquid:water(key)
        elif key=='Paving':paving()
        else:finishwork(key)
        graph.finish()
    mat=u.load_asset(path)
    assert isinstance(mat,u.Material) and not mat.get_editor_property('two_sided')
    if liquid:assert mat.get_editor_property('shading_model')==u.MaterialShadingModel.MSM_UNLIT
    else:assert mat.get_editor_property('used_with_instanced_static_meshes')
    return mat

mats={k:make(k) for k in ('Lacquer','Skin','Bronze','Silk','Paper','Cascade','Paving','InkPool','ClearPool')}
check_sculpture(src,folder,names,mats,info,apply,'JC_ALTAR_IMPORT')
u.log('JC_ALTAR_OK apply=%d'%int(apply))

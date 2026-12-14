"""Create absent Zhaoying assets or verify a complete installation."""
from pathlib import Path
import sys
import unreal as u

flags=set(u.SystemLibrary.get_command_line().lower().split())
assert {'-jinciimportsanctum','-jincizhaoying'}<=flags
apply='-jincizhaoyingapply' in flags
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as graph
from surface_materials import node,code,output,sample,scalar
from mesh_io import sculpture_manifest,check_sculpture

folder=graph.M='/Game/Zhaoying'
src=root/'Saved/Zhaoying/mesh'
names=['ZhaoyingBeam','ZhaoyingLamp']
info=sculpture_manifest(src,folder,names,apply)


def painted(key):
    c=node('VertexColor',-1800,-402)
    p=node('WorldPosition',-1800,43)
    if key=='Paper':
        # Amber silk fades at the two caps. The cord and ribs are real mesh.
        output(code('Silk at dusk',"""
float3 q=P-float3(15000.,0.,7000.);
float yarn=sin(6.4*q.z+sin(q.y*1.8))*cos(4.7*(q.x+q.y));
float focus=1.-smoothstep(.13,1.17,length(fwidth(q)));
float weight=.74+.18*sin(q.x*.007+q.y*.0035)+.086*focus*yarn;
float room=smoothstep(1060.,1230.,q.x);
return C.rgb*float3(1.08,1.29,1.15)*weight*(1.-room*.13);
""",-563,-439,C=c,P=p),'EMISSIVE_COLOR')
        scalar(.017,'BASE_COLOR',15)
        scalar(.73,'ROUGHNESS',255)
        return
    grain='Timber' if key=='Lacquer' else 'Glaze' if key=='Bronze' else 'Scroll'
    uv=code('Bay space',"""
float3 q=P-float3(15000.,0.,7000.);
float face=step(abs(q.x)-abs(q.y),266.);
return float2(lerp(q.y,q.x,face),q.z+.071*(q.x+q.y))/138.;
""",-1480,411,2,P=p)
    pigment=sample(grain+'_C',-1092,391,uv)
    relief=sample(grain+'_N',-1092,763,uv)
    output(code('Pigment ridges','return normalize(float3(G.xy*.39,1.));',-428,714,G=relief),'NORMAL')
    body="""
float3 q=P-float3(15000.,0.,7000.);
float a=sin(dot(q,float3(.091,.084,.143))+.92*sin(.154*q.z));
float b=sin(q.x*.28+.37*q.z)*cos(q.y*.091+.214*q.z+2.*a);
float stain=smoothstep(.141,.72,.24*a+.29*b+.9*(G.r-.28));
float3 dye=C.rgb*(.86+.54*G.r+.088*a);
"""
    if key=='Bronze':
        body+='return lerp(dye,float3(.068,.127,.116),.49*stain);'
    elif key=='Skin':
        body+='return lerp(dye,dye*float3(1.15,.73,.59),stain*.71);'
    else:
        body+='return dye*(1.-.26*stain);'
    tone=code('Aged mineral colour',body,-742,-455,P=p,C=c,G=pigment)
    output(tone,'BASE_COLOR')
    output(code('Soft light from the gallery',"""
float3 q=P-float3(15000.,0.,7000.);
float side=step(abs(q.x)-abs(q.y),266.);
float across=lerp(abs(q.y),abs(q.x),side);
float band=1.-smoothstep(18.,209.,min(abs(across-510.),abs(across-1190.)));
float sky=lerp(.18,.42,side);
float warm=band*(1.-smoothstep(618.,684.,q.z));
return C.rgb*(float3(.65,.84,.96)*sky+float3(.61,.32,.091)*warm);
""",-441,-92,C=tone,P=p),'EMISSIVE_COLOR')
    rough=dict(Lacquer=.51,Skin=.59,Silk=.71,Bronze=.345)[key]
    output(code('Fine wear','return saturate(%s+.21*G.g);'%rough,-466,343,1,G=pigment),'ROUGHNESS')
    scalar(.34,'SPECULAR',450)
    if key=='Bronze':scalar(.59,'METALLIC',590)


def paving():
    p=node('WorldPosition',-2124,-165)
    uv=code('Ashlar','return P.xy/430.;',-1798,46,2,P=p)
    chalk=sample('Limestone_C',-1424,31,uv)
    chip=sample('Limestone_N',-1424,451,uv)
    tone=code('Hewn flagstone',"""
float3 q=P-float3(15000.,0.,7000.);
float row=q.y/83.+.5;
float2 band=float2(q.x/166.+frac(floor(row)*.5),row);
float2 cell=floor(band);
float salt=frac(sin(dot(cell,float2(17.14,64.23)))*9451.);
float2 d=abs(frac(band+.004*(G.r-.31))-.5);
float seam=min((.5-d.x)*166.,(.5-d.y)*83.);
float gap=smoothstep(.34,1.43,seam+.71*(G.r-.43));
float water=1.-smoothstep(434.,738.,abs(q.y)+G.b*94.+sin(q.x*.038)*18.);
float3 tone=float3(.177,.197,.204)*(.57+.38*salt+.9*G.r);
return float4(tone*(.33+.67*gap)*(1.-.29*water),.48+.23*G.g-.16*water);
""",-1007,-186,4,P=p,G=chalk)
    output(tone,'BASE_COLOR')
    output(code('Tide polish','return A.a;',-533,254,1,A=tone),'ROUGHNESS')
    output(code('Stone pores','return normalize(float3(G.xy*.59,1.));',-457,571,G=chip),'NORMAL')
    output(code('Broken window light',"""
float3 q=P-float3(15000.,0.,7000.);
float y=abs(q.y);
float away=1210.-y;
float x=q.x+away*.432;
float pane=abs(frac(x/340.)-.5)*340.;
float windowMask=1.-smoothstep(93.,138.,pane);
float focus=1.-smoothstep(1.5,9.,fwidth(x));
float bars=smoothstep(.057,.221,abs(frac(x/16.5)-.5));
float shade=(.57+.43*bars)*focus+.71*(1.-focus);
float strip=smoothstep(433.,571.,y)*(1.-smoothstep(872.,1020.,y));
float falloff=1.-smoothstep(1093.,1361.,abs(q.x));
float leaves=.77+.13*cos(.043*x+.022*y)+.09*sin(.079*y-.051*x);
float value=windowMask*strip*falloff*shade*leaves*(q.y>0.?1.:.58);
return A.rgb*(float3(.032,.041,.044)+float3(.48,.72,.86)*value);
""",-506,-397,P=p,A=tone),'EMISSIVE_COLOR')
    scalar(.29,'SPECULAR',756)


def water(key):
    graph.mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    p=node('WorldPosition',-2290,-200)
    t=node('Time',-2290,260)
    eye=node('CameraVectorWS',-2290,512)
    a=code('Undertow','return P.xy/757.+T*float2(.024,-.014);',-1859,-477,2,P=p,T=t)
    b=code('Crossing wavelets','return float2(P.x-P.y,P.x+P.y)/350.-T*float2(.019,.029);',-1859,512,2,P=p,T=t)
    waves=sample('Spring_N',-1440,-472,a)
    ripple=sample('Spring_N',-1440,533,b)
    tint='float3(.009,.024,.033)' if key=='InkPool' else 'float3(.017,.109,.131)'
    # Intersect a reflected ray with the hall rectangle and a smaller
    # rectangle at the lamp rods. The moving character is not projected.
    output(code('Window bays and fourteen silk lights',"""
float3 q=P-float3(15000.,0.,7000.);
float3 n=normalize(float3(A.xy*.31+B.xy*.126,1.));
float3 r=reflect(-Eye,n);
float2 inv=1./max(abs(r.xy),.001);
float2 h=(float2(1477.,1199.)-sign(r.xy)*q.xy)*inv;
float3 wall=q+r*max(0.,min(h.x,h.y));
float side=step(h.y,h.x);
float across=lerp(wall.y,wall.x,side);
float grid=lerp(across/334.+.5,across/340.,side);
float post=smoothstep(.31,.451,abs(frac(grid)-.5));
float bars=lerp(1.,.72+.28*smoothstep(.055,.24,abs(frac(across/16.5)-.5)),1.-smoothstep(1.,17.,fwidth(across)));
float paper=side*(1.-post)*smoothstep(334.,405.,wall.z)*(1.-smoothstep(564.,636.,wall.z));
float2 u=(float2(1281.,1032.)-sign(r.xy)*q.xy)*inv;
float3 lamp=q+r*max(0.,min(u.x,u.y));
float flank=step(u.y,u.x);
float ax=abs(lerp(lamp.y,lamp.x,flank));
float nearBay=abs(ax-lerp(501.,510.,flank));
float outerBay=abs(ax-lerp(835.,1190.,flank));
float innerBay=step(nearBay,outerBay);
float end=lerp(.81,lerp(1.03,.91,step(0.,lamp.x)),innerBay);
float size=lerp(end,lerp(.84,1.02,innerBay),flank);
float gap=min(nearBay,outerBay);
float dz=lamp.z-(624.-105.*size);
float2 offset=float2(gap,dz)*float2(.029,.018)/size;
float d=dot(offset,offset);
float lantern=(.54*exp(-d)+.093*exp(-.11*d))*step(0.,min(u.x,u.y));
lantern*=saturate(flank+innerBay+step(lamp.x,0.));
float f=pow(1.-saturate(dot(n,Eye)),3.);
float at=clamp(-dot(q.xy,r.xy)/max(.001,dot(r.xy,r.xy)),0.,1840.);
float3 mark=q+r*at;
float radius=lerp(162.,67.,smoothstep(150.,432.,mark.z));
float idol=(1.-smoothstep(radius*.46,radius+32.,length(mark.xy)))*(1.-smoothstep(477.,545.,mark.z));
float gold=idol*smoothstep(200.,338.,mark.z)*(.63+.34*sin(mark.z*.09+6.*n.x));
float dist=length(q.xy);
float crest=pow(saturate(.5+.5*cos(.112*dist+9.*n.x-2.46*T)),9.)*exp(-abs(dist-216.)*.014);
float3 depth="""+tint+"""*(.86+.58*n.y+.15*sin(q.x*.038+q.y*.023+T+9.*n.x));
float3 roof=float3(.041,.071,.091)*(.87-.39*post)+float3(.172,.316,.364)*paper*bars;
float3 warm=float3(1.,.336,.081)*lantern*(.82+.62*f);
return depth+((.32+1.12*f)*roof+warm)*(1.-idol)+float3(.21,.129,.051)*gold+float3(.062,.154,.181)*crest;
""",-687,-166,P=p,T=t,A=waves,B=ripple,Eye=eye),'EMISSIVE_COLOR')


def make(key):
    path=folder+'/M_'+key
    liquid=key in ('InkPool','ClearPool')
    if not graph.al.does_asset_exist(path):
        assert apply,path
        graph.start(key)
        graph.mat.set_editor_property('two_sided',False)
        if not liquid:graph.mat.set_editor_property('used_with_instanced_static_meshes',True)
        if liquid:water(key)
        elif key=='Paving':paving()
        else:painted(key)
        graph.finish()
    mat=u.load_asset(path)
    assert isinstance(mat,u.Material) and not mat.get_editor_property('two_sided')
    if liquid:assert mat.get_editor_property('shading_model')==u.MaterialShadingModel.MSM_UNLIT
    else:assert mat.get_editor_property('used_with_instanced_static_meshes')
    return mat


mats={k:make(k) for k in ('Lacquer','Skin','Bronze','Silk','Paper','Paving','InkPool','ClearPool')}
check_sculpture(src,folder,names,mats,info,apply,'JC_ZHAOYING_IMPORT')
u.log('JC_ZHAOYING_OK apply=%d'%int(apply))

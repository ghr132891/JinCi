"""Create missing Qiguang stone and water assets or verify them read-only.
The ceiling, gilt idol and hall collision remain separate assemblies.
"""
from pathlib import Path
import sys
import unreal as u

flags=set(u.SystemLibrary.get_command_line().lower().split())
assert {'-jinciimportsanctum','-jinciqiguang'}<=flags
apply='-jinciqiguangapply' in flags
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as graph
from surface_materials import node,code,output,sample,scalar
from mesh_io import sculpture_manifest,check_sculpture

folder=graph.M='/Game/Qiguang'
src=root/'Saved/Qiguang/mesh'
names=['QiguangStep','QiguangLanding','QiguangBase','QiguangDado','QiguangPost']
info=sculpture_manifest(src,folder,names,apply)

# Cast the same eight bays across separate stone meshes. Widen the bars
# into a soft patch on distant surfaces to suppress crawling as the view moves.
WINDOW="""
float3 q=P-float3(15000.,0.,7000.);
float y=abs(q.y);
float x=q.x+(1210.-y)*.512-q.z*.322;
float pane=abs(frac(x/340.)-.5)*340.;
float gate=1.-smoothstep(99.,141.,pane);
float focus=1.-smoothstep(1.,9.,fwidth(x));
float bars=smoothstep(.05,.22,abs(frac((x+1.)/31.)-.5));
float shade=lerp(.72,.31+.69*bars,focus);
float drop=y+q.z*.94;
float strip=smoothstep(299.,520.,drop)*(1.-smoothstep(961.,1107.,drop));
float rail=1.-.66*exp(-abs(drop-707.)*.115)-.72*exp(-abs(drop-877.)*.095);
float falloff=1.-smoothstep(1063.,1370.,abs(q.x));
float leaves=.80+.095*cos(.041*x+.021*y)+.094*sin(.066*y-.071*x);
float light=gate*strip*falloff*shade*leaves*rail*(q.y>0.?1.:.59);
float warm=exp(-abs(abs(q.x)-510.)*.009-abs(y-1010.)*.008);
return A.rgb*(float3(.051,.064,.072)+float3(.65,.87,1.02)*light+float3(.31,.134,.041)*warm);
"""


def stone(paving):
    pos=node('WorldPosition',-2430,-136)
    uv=code('Dressed stone grain',"""
float3 q=P-float3(15000.,0.,7000.);
return (q.xy+q.z*float2(.44,1.23))/333.;
""",-2102,-210,2,P=pos)
    tint=sample('Limestone_C',-1806,-330,uv)
    pores=sample('Limestone_N',-1806,40,uv)
    common="""
float3 q=P-float3(15000.,0.,7000.);
float h=q.z+8.*(G.r-.35)+3.*sin(.039*q.x+.041*q.y);
float wet=1.-smoothstep(44.,102.,h);
float vein=.54+.3*G.g+.68*G.r;
float grain=sin(.21*q.z+.056*q.y+.025*q.x+3.*G.g);
float lime=smoothstep(.31,.64,G.r+.10*grain);
"""
    if paving:
        tone=code('Staggered joints and tide mark',common+"""
float row=q.y/83.+.5;
float2 band=float2(q.x/166.+frac(floor(row)*.5),row);
float salt=frac(sin(dot(floor(band),float2(17.14,64.23)))*9451.);
float2 d=abs(frac(band+.006*(G.r-.34))-.5);
float seam=min((.5-d.x)*166.,(.5-d.y)*83.);
float gap=smoothstep(.23,1.41,seam+.91*(G.r-.47));
float3 ash=float3(.192,.206,.207)*(.79+.35*salt)*vein;
float3 base=ash*(.23+.77*gap)*(1.-.34*wet+.11*lime);
return float4(base,.548+.17*G.g-.21*wet+.14*(1.-gap));
""",-1238,-379,4,P=pos,G=tint)
        scalar(.31,'SPECULAR',737)
    else:
        dye=node('VertexColor',-1810,-619)
        copper=code('Brass line','return smoothstep(.109,.217,D.r-D.b);',-1180,377,1,D=dye)
        tone=code('Inverted bowl and worn treads',common+"""
float mineral=exp(-abs(h-64.)*.233)+.56*exp(-abs(h-109.)*.163);
float3 ash=D.rgb*float3(.823,.867,.905)*vein;
float3 rock=ash*(.926-.285*wet+.084*grain+.104*lime);
rock+=float3(.033,.035,.031)*mineral*(.39+.81*G.r);
float moss=smoothstep(.327,.66,G.g+.184*grain)*wet;
rock=lerp(rock,rock.g*float3(.491,.74,.588),moss*.53);
float3 alloy=D.rgb*(1.12+.316*grain+.23*lime);
return float4(lerp(rock,alloy,Metal),lerp(.582+.15*G.g-.17*wet,.338+.127*G.g,Metal));
""",-1040,-319,4,P=pos,G=tint,D=dye,Metal=copper)
        output(code('Inlaid bronze','return .685*A;',-500,347,1,A=copper),'METALLIC')
        scalar(.32,'SPECULAR',740)
    output(tone,'BASE_COLOR')
    output(code('Wet polish','return A.a;',-483,172,1,A=tone),'ROUGHNESS')
    output(code('Stone pores','return normalize(float3(G.xy*.61,1.));',-487,551,G=pores),'NORMAL')
    output(code('Lattice light on stone',WINDOW,-509,-480,P=pos,A=tone),'EMISSIVE_COLOR')


def lacquer():
    p=node('WorldPosition',-2034,-120)
    local=node('LocalPosition',-2034,261)
    dye=node('VertexColor',-2034,-507)
    surface=code('Turned column with a painted scroll',"""
float turn=atan2(L.y,L.x);
float z=L.z;
float h=z-(z>360.?362.:(z>320.?333.:0.));
float t=(h-2.92)/12.;
float x=turn*12.;
// Use longitudinal figure rather than repeating diagonal scratches.
float3 p=P-float3(15000.,0.,7000.);
float fibre=turn+.009*cos(z*.032+sin(13.*turn)+.005*p.x);
float fade=1.-smoothstep(.014,.084,fwidth(turn));
float grain=sin(109.*fibre+1.46*sin(35.*fibre+.013*z)+.5*sin(.04*z))*fade;
float streak=sin(43.*fibre+.97*sin(19.*turn)+.37*grain+.008*p.x);
float3 warp=p*float3(.18,.16,.065)+.82*sin(p.zxy*float3(.071,.085,.14));
float scuff=dot(sin(warp),cos(warp.zxy*1.34))*.333;
float distress=smoothstep(.297,.766,scuff+.214*grain);
float trim=step(2.92,h)*step(h,14.93);
float brass=step(.12,h)*step(h,18.56)*(1.-trim);
float aa=clamp(.49*fwidth(t)+.06*fwidth(x),.004,.11);
float arc=abs(t-.5-.295*sin(x));
float fillet=abs(abs(t-.5)-.419);
float ink=1.-smoothstep(.014,.043+aa,min(fillet,arc));
float leaf=abs(frac(x/3.14159265+.5)-.5);
float y=t-.5+.24*cos(x);
float bloom=1.-smoothstep(.82,1.1+aa,(leaf*leaf*46.+y*y*54.));
float3 turquoise=float3(.018,.127,.122)*(1.+.14*streak);
float3 gold=float3(.67,.392,.139);
float3 scroll=lerp(turquoise,gold,saturate(ink+.8*bloom));
float3 coat=lerp(D.rgb,scroll,trim);
float3 wood=coat*(.877+.052*grain+.062*streak-.23*distress);
wood*=lerp(float3(.911,1.,1.061),float3(1.,1.,1.),saturate(brass+trim));
return float4(wood,.505+.06*grain+.14*distress-.17*brass-.034*trim);
""",-1373,-120,4,P=p,L=local,D=dye)
    output(surface,'BASE_COLOR')
    output(code('Aged lacquer','return A.a;',-664,180,1,A=surface),'ROUGHNESS')
    output(code('Copper at the arris','return .17+.48*saturate((D.r-D.b)*2.-.35);',
                -580,406,1,D=dye),'METALLIC')
    output(code('Warm reflected light','return A.rgb*float3(.057,.05,.046);',
                -561,-392,A=surface),'EMISSIVE_COLOR')
    scalar(.276,'SPECULAR',635)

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
float3 roof=float3(.041,.071,.091)*(.87-.39*post)+float3(.182,.309,.361)*paper*bars;
float3 warm=float3(1.,.391,.124)*lantern*(.82+.62*f);
// Trace a reflected ray to the two shallow stone terraces. Suppress
// wall light where the lit riser or the low masonry occludes the window.
float2 bay=float2((1165.-sign(r.y)*q.y)*inv.y,(450.-sign(r.y)*q.y)*inv.y);
float2 hz=q.z+bay*r.z;
float sx=q.x+bay.x*r.x;
float ucol=abs(frac(sx/340.+.5)-.5)*340.;
float foot=1.-smoothstep(40.,65.,ucol);
float base=step(0.,bay.x)*(1.-smoothstep(146.,166.+51.*foot,hz.x));
float lip=(1.-smoothstep(73.,84.,hz.y))*step(0.,bay.y)*step(abs(q.y),450.);
float stone=saturate(side*base+lip);
float3 ash=float3(.072,.088,.091)*(.63+.34*foot+.17*cos(sx*.053));
roof=lerp(roof,ash,stone);
float wash=.5+.5*sin(q.y*.229+4.1*n.y+.022*q.x-1.52*T);
float lace=exp(-abs(abs(q.y)-449.+n.x*26.)*.087)*wash;
warm*=1.-.68*stone;
return depth+float3(.052,.084,.083)*lace+((.32+1.12*f)*roof+warm)*(1.-idol)+float3(.21,.129,.051)*gold+float3(.062,.154,.181)*crest;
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
        elif key=='Lacquer':lacquer()
        else:stone(key=='Paving')
        graph.finish()
    mat=u.load_asset(path)
    assert isinstance(mat,u.Material) and not mat.get_editor_property('two_sided')
    if liquid:assert mat.get_editor_property('shading_model')==u.MaterialShadingModel.MSM_UNLIT
    else:assert mat.get_editor_property('used_with_instanced_static_meshes')
    return mat


mats={k:make(k) for k in ('Skin','Lacquer','Paving','InkPool','ClearPool')}
check_sculpture(src,folder,names,mats,info,apply,'JC_QIGUANG_IMPORT')
u.log('JC_QIGUANG_OK apply=%d'%int(apply))

"""Author B3 finishes and import checked FBXs. Use -JinCiHanguang for 1.40. Only fill absent assets on -JinCiHanguangApply or -JinCiTarnApply."""
from pathlib import Path
import sys
import unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import check_sculpture,sculpture_manifest
import surface_materials as graph
from surface_materials import node,code,output,sample,scalar
from tarn_water import pool

flags=u.SystemLibrary.get_command_line().lower()
assert '-jinciimportgrotto' in flags
hanguang='-jincihanguang' in flags
edition='Hanguang' if hanguang else 'Tarn'
apply=('-jinci'+edition.lower()+'apply') in flags
folder=graph.M='/Game/'+edition
src=root/'Saved'/edition/'mesh'
names=[edition+k for k in ('Steps','Pier','Light')]
info=sculpture_manifest(src,folder,names,apply)


def finish(slot):
    bed=slot=='Bed'
    rock=slot in ('Stone','Bed')
    kind=dict(Stone='Limestone',Bed='Limestone',Lacquer='Timber',Carving='Glaze',Moss='Limestone')[slot]
    p=code('Palace local cm','return P.xyz+float3(0.,5030.,4200.);',-2340,335,
           P=node('WorldPosition',-2660,325))
    t=node('Time',-1890,875)
    level=node('ScalarParameter',-1900,672,parameter_name='Waterline',default_value=240.)
    if bed:
        uv=code('Slab projection','return P.xy/214.;',-2030,-357,2,P=p)
    else:
        uv=code('Relief grain','return UV*float2(%s);'%('0.17,.38' if slot=='Lacquer' else '.24,.237'),
                -1990,-370,2,UV=node('TextureCoordinate',-2370,-377))
    tex=sample(kind+'_C',-1620,-426,uv)
    normal=sample(kind+'_N',-1620,60,uv)
    frost=code('Tide stains and damp edge',"""
float3 q=P.xyz;
float3 a=q*float3(.043,.059,.033)+1.35*sin(.021*q.zxy+G.g*2.4);
float chips=dot(sin(a*1.72),cos(a.zxy*.97))*.32;
float veins=sin(.11*q.x+.16*q.y+.29*sin(.104*q.z))*.46+G.r-.43;
float bloom=smoothstep(.13,.59,chips*.58+veins*.46+G.g-.33);
float z=q.z+3.1*chips+2.4*veins;
float satWater=1.-smoothstep(-3.,14.,z-H);
float bleed=1.-smoothstep(236.,267.,z-24.*bloom);
float moss=bleed*smoothstep(.27,.79,.16+chips*.43+veins*.26+G.g-.37);
float oldEdge=z-(z>175.?240.:110.);
float undercut=smoothstep(-28.,-4.,oldEdge)*(1.-smoothstep(-3.,0.,oldEdge));
float damp=bleed*(.2+.31*bloom)+.42*undercut+.3*(1.-smoothstep(-4.,90.,z-H));
float calcium=exp(-.29*abs(oldEdge))*(.28+.89*smoothstep(.09,.58,G.g+.3*chips+.21*veins));
calcium*=smoothstep(4.,31.,z-H);
float contact=exp(-.33*abs(z-H))*(.75+.38*chips);
return float4(saturate(max(damp,satWater)),moss,calcium,contact);
""",-1135,170,4,G=tex,P=p,H=level)
    if bed:
        blocks=code('Broken limestone joints',"""
float2 uv=(P.xy+1.91*B.xy+.45*sin(P.yx*.48)+1.46*sin(P.xy*.124))/float2(118.,67.);
uv.x+=floor(uv.y)*.5;
float2 lip=min(frac(uv),1.-frac(uv))*float2(118.,67.);
float d=min(lip.x,lip.y);
float cell=frac(dot(frac(floor(uv)*float2(.723,.287)),float2(1.947,2.855)));
float flake=saturate((.68-G.g)*2.13+sin(P.x*.026+sin(P.y*.049))*.42);
return float4(smoothstep(.24,1.47,d),smoothstep(.96,2.77,d),cell,flake);
""",-1120,-669,4,P=p,G=tex,B=normal)
        base=code('Plinth shade and worn joints',"""
float3 ash=lerp(float3(.12,.138,.14),float3(.247,.231,.197),S.z);
float edge=.22+.78*S.x+.28*(S.x-S.y);
float3 dry=ash*G.rgb*(1.06+.46*S.w);
float shade=smoothstep(0.,230.,1720.-max(abs(P.x),abs(P.y)));
return lerp(dry,dry*float3(.54,.817,.667),F.y)*(.60+.40*shade)*edge*(1.-.21*F.x);
""",-659,-425,P=p,G=tex,F=frost,S=blocks)
    else:
        dye=node('VertexColor',-1540,-840)
        tint={
          'Stone':'''float3 dry=C.rgb*float3(.97,1.024,1.035)*(.42+1.32*G.rgb);
float3 stained=lerp(dry,dry*float3(.43,.72,.48),F.y*.82);
return stained*(1.-.47*F.x)+float3(.212,.205,.148)*F.z;''',
          'Lacquer':'''float3 dry=C.rgb*(.48+1.56*G.rgb);
return lerp(dry,dry*float3(.58,.69,.60),.45*F.x+.42*F.y);''',
          'Carving':'''return lerp(C.rgb*(.72+G.rgb),float3(.048,.158,.117),F.y*.54)*(.98-.25*F.x);''',
          'Moss':'''return C.rgb*float3(.96,1.14,.91)*(.63+1.09*G.g)*(.98-.22*F.x);'''
        }[slot]
        base=code(slot+' patina',tint,-670,-482,C=dye,G=tex,F=frost)
    if hanguang:
        from hanguang_water import patina
        base=patina(slot,base,p,frost,tex)
    output(base,'BASE_COLOR')
    relief=('.66' if hanguang else '.49') if rock else '.32'
    output(code('Worn relief','return normalize(float3(B.xy*'+relief+',1.));',-591,613,B=normal),'NORMAL')
    rough=dict(Stone=.57,Bed=.46,Lacquer=.42,Carving=.38,Moss=.72)[slot]
    output(code('Wet surface','return clamp(%.3f+.36*(G.r-.37)-.27*F.x-.073*F.w+.084*F.y,.158,.83);'%rough,
                -615,-115,1,F=frost,G=tex),'ROUGHNESS')
    scalar(.54 if slot=='Carving' else .012,'METALLIC',179)
    scalar(.40 if rock else .35,'SPECULAR',327)
    # The same shared Waterline value moves the edge and the reflected light
    # together. Only material time animates, no render target or CPU tick.
    emit=code('Light scattering at the waterline',"""
float3 a=P.xyz*.051;
float3 w=a+sin(.7*a.yzx+float3(.64,-.46,.78)*T);
float curve=abs(sin(w.x+.57*w.z)+.77*sin(w.y+T*.57)+.66*cos(w.x-w.y-T*.63));
float bands=pow(saturate(1.-curve*1.77),4.);
float reach=(1.-smoothstep(0.,173.,P.z-H))*smoothstep(-30.,38.,H);
float fade=1.-smoothstep(320.,766.,P.z);
float bounce=.81+.19*cos(P.x*.014-P.y*.022);
float3 sky=float3(.179,.218,.264)+float3(.028,.102,.11)*fade*bounce;
float3 ripple=float3(.098,.347,.387)*bands*reach;
float3 wetglint=float3(.061,.099,.107)*F.w*(.74+.26*sin(a.x+a.y+T));
return C*(sky+ripple)+wetglint;
""",-536,996,P=p,F=frost,C=base,H=level,T=t)
    if hanguang:
        from hanguang_water import bounce
        emit=bounce(emit,base,p,frost,level)
    output(emit,'EMISSIVE_COLOR')


def make(slot):
    name=edition+slot
    path=folder+'/M_'+name
    if not graph.al.does_asset_exist(path):
        assert apply,path
        graph.start(name)
        mat=graph.mat
        mat.set_editor_property('two_sided',False)
        mat.set_editor_property('used_with_instanced_static_meshes',True)
        if slot=='Water':
            pool(mat,hanguang=hanguang)
        elif slot=='Sky':
            if hanguang:
                from hanguang_water import radiance
                glow=radiance(node('VertexColor',-1130,124),node('WorldPosition',-1130,335))
            else:
                glow=code('Diffuse light behind fretwork',"""
float v=.77+.23*sin(P.x*.019+P.y*.021+P.z*.012);
float hue=.5+.5*sin(floor((P.x+P.y+85.)/756.)*4.31);
return C.rgb*v*float3(.55+.36*hue,.63,.66-.18*hue);
""",-590,124,C=node('VertexColor',-1130,124),P=node('WorldPosition',-1130,335))
            output(glow,'EMISSIVE_COLOR')
            scalar(.01,'BASE_COLOR',-107)
            scalar(.83,'ROUGHNESS',267)
        else:
            finish(slot)
        graph.finish()
    mat=u.load_asset(path)
    assert isinstance(mat,u.Material) and not mat.get_editor_property('two_sided')
    assert mat.get_editor_property('used_with_instanced_static_meshes')
    if slot=='Water':
        assert mat.get_editor_property('blend_mode')==u.BlendMode.BLEND_TRANSLUCENT
    elif slot!='Sky':
        assert 'Waterline' in [str(n) for n in graph.mel.get_scalar_parameter_names(mat)]
    return mat


mats={k:make(k) for k in ('Stone','Lacquer','Carving','Moss','Sky','Bed','Water')}
tag='JC_'+edition.upper()
check_sculpture(src,folder,names,mats,info,apply,tag)
u.log(tag+'_OK apply=%d'%int(apply))

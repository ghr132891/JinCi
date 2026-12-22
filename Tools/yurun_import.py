"""Build the bridge's shared tide-responsive limestone once, then verify read-only."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0,str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import surface_materials as g


# Only the optional deck variant changes the original shader.
reservoir="""
// Water retreats toward pores and mortar, with patches that break up per slab.
// Waterline is the same analytic height used by the pond and the save restore.
float2 cell=floor((P.xy-float2(0.,abs(P.y)>300.?5.:0.))/size);
float seed=frac(dot(frac(cell*float2(.1031,.11369)),float2(19.19,23.41)));
float basin=.34*sin(dot(P.xy,float2(.043,-.017))+Macro.r*5.3)+.22*cos(P.y*.079-P.x*.021+air);
float rough=.92*pores+.50*basin+.27*(seed-.5)+.06*(Grain.g-.5);
float border=1.-smoothstep(1.,7.+6.*seed,min(gap.x,gap.y));
float held=smoothstep(.055,.226,rough+.24*border);
float edgeWet=1.-smoothstep(0.,.95,(-Level+rough*90.)/825.);
float pool=slab*saturate(.15+.29*edgeWet+.65*held+.19*border);
float fresh=slab*saturate(.5*pool+.31*held+.11*border);
damp=lerp(damp,1.,fresh);
film=lerp(film,1.,pool);
"""
reflection="""
float paving=(1.-smoothstep(3.,4.,abs(P.z)))*smoothstep(410.,440.,length(P.xy));
float glint=smoothstep(.62,.99,Coat.a);
float shine=paving*glint*(.035+.25*pow(1.-saturate(Eye.z),1.65));
"""


def build(jilu=False):
    g.M='/Game/Jilu' if jilu else '/Game/Yurun'
    g.start('JiluStone' if jilu else 'YurunStone')
    g.mat.set_editor_property('two_sided',False)
    pos=g.node('WorldPosition',-1970,-550)
    level=g.node('ScalarParameter',-1530,-790,parameter_name='Waterline',default_value=125.)
    dye=g.node('VertexColor',-970,-850)
    st=g.node('TextureCoordinate',-2070,30)
    uv=g.code('Limestone','return UV*.24;',-1830,30,2,UV=st)
    coarse=g.code('Larger strata','return float2(.29*UV.x+.17*UV.y,-.17*UV.x+.29*UV.y);',
                  -1570,-337,2,UV=uv)
    grain=g.sample('Limestone_C',-1270,30,uv)
    large=g.sample('Limestone_C',-1270,-345,coarse)
    normal=g.sample('Limestone_N',-1280,401,uv)
    # Preserve the original vertex tint, lichen and mineral strata. Use the same
    # 150 x 100 cm layout as yuzhao.deck, including the 5 cm wing offset.
    coat=g.code('Tide, capillary seams and retained film',"""
float air=sin(dot(P.xy,float2(.0147,.0193))+P.z*.012)+.63*cos(P.x*.009-P.y*.007+P.z*.029);
float iron=(Grain.r-.51)*.72+(Macro.g-.52)*.65;
float stain=1.-smoothstep(-280.,-56.,P.z+air*44.+144.*iron);
float lichen=smoothstep(.42,.82,.44*stain+air*.17-iron*1.62);
float3 tint=Dye.rgb*float3(1.,1.045,1.102)*clamp(.991+.061*air+iron*1.31,.47,1.36);
tint*=lerp(1.,.71,stain)*lerp(float3(1.,1.,1.),float3(.44,.62,.36),lichen);
float2 size=float2(150.,100.);
float2 gap=abs(frac((P.xy-float2(0.,abs(P.y)>300.?5.:0.))/size+.5)-.5)*size;
float slab=(1.-smoothstep(3.,4.,abs(P.z)))*smoothstep(410.,440.,length(P.xy));
float rim=slab*(1.-smoothstep(0.,clamp(11.+iron*33.,5.,17.),min(gap.x,gap.y)));
float pores=iron*1.4+.10*air+.11*sin(.046*P.x-.026*P.y+.03*P.z+Macro.r*5.);
float wetEdge=1.-smoothstep(3.,64.,P.z-Level+pores*42.);
float submerged=1.-smoothstep(103.,132.,P.z+pores*32.);
float retained=smoothstep(-.21,.20,pores+.21*rim);
float damp=max(wetEdge,submerged*(.17+.55*retained+.21*rim));
float film=max(wetEdge,submerged*(.08+.78*retained*retained+.13*rim));
"""+(reservoir if jilu else "")+"""return float4(tint*lerp(float3(1.,1.,1.),float3(.48,.54,.58),damp),film);
""",-873,-441,4,P=pos,Level=level,Dye=dye,Grain=grain,Macro=large)
    g.output(g.code('Saturated stone','return Coat.rgb;',-360,-480,Coat=coat),'BASE_COLOR')
    g.output(g.code('Thin film','return lerp(lerp(.39,.67,smoothstep(-120.,144.,P.z)),.21,Coat.a)+.10*(R-.5);',
                    -365,-213,1,P=pos,Coat=coat,R=(grain,'A')),'ROUGHNESS')
    g.output(g.code('Soften wet pores','return normalize(lerp(N,float3(0.,0.,1.),.58*Coat.a));',
                    -368,44,N=normal,Coat=coat),'NORMAL')
    # Only the exposed paving reflects the upper hemisphere of the existing pond capture.
    eye=g.node('CameraVectorWS',-1260,754)
    ray=g.code('Reflected courtyard',"""
float3 R=reflect(-Eye,normalize(float3(.12*N.xy,1.)));
return float2(.5+atan2(R.y,R.x)*.15915494,1.-asin(saturate(R.z))*.63661977);
""",-948,577,2,Eye=eye,N=normal)
    sky=g.sample('Court',-664,572,ray)
    g.output(g.code('Broken grazing reflection',"""
float deck=1.-smoothstep(12.,17.,abs(P.z));
float grazing=pow(1.-saturate(Eye.z),3.);
"""+(reflection if jilu else "float shine=0.;")+"""
return Sky*float3(.74,.87,.94)*(deck*Coat.a*Coat.a*(.028+.34*grazing)+shine);
""",-341,468,Sky=sky,Coat=coat,P=pos,Eye=eye),'EMISSIVE_COLOR')
    g.scalar(.32,'SPECULAR',291)
    g.finish()


def install(apply,jilu=False):
    path='/Game/Jilu/M_JiluStone' if jilu else '/Game/Yurun/M_YurunStone'
    for name in ('Deck','Piers','Rails'):
        mesh=u.load_asset('/Game/Yuzhao/SM_YuZhao'+name)
        assert mesh and mesh.get_material_index('Stone')>=0,name
    if not g.al.does_asset_exist(path):
        assert apply,path
        build(jilu)
    mat=u.load_asset(path)
    assert isinstance(mat,u.Material) and not mat.get_editor_property('two_sided')
    params=[n for n in g.mel.get_material_expressions(mat)
            if isinstance(n,u.MaterialExpressionScalarParameter)]
    assert len(params)==1 and str(params[0].get_editor_property('parameter_name'))=='Waterline'
    assert params[0].get_editor_property('default_value')==125.
    if jilu:
        code=''.join(n.get_editor_property('code') for n in g.mel.get_material_expressions(mat)
                     if isinstance(n,u.MaterialExpressionCustom))
        assert reservoir in code and reflection in code
        u.log(f'JC_JILU_ASSET apply={int(apply)} slots=1 tide=125')
    else:
        u.log(f'JC_YURUN_ASSET apply={int(apply)} slots=3 tide=125')


if __name__=='__main__':
    args=u.SystemLibrary.get_command_line().lower().split()
    jilu='-jincijiluapply' in args or '-jincijilucheck' in args
    install(('-jincijiluapply' if jilu else '-jinciyurunapply') in args,jilu)

"""South gauge pools. Build a separate graph from the autumn water source."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import qiuying_import as autumn
import surface_materials as g

flags=u.SystemLibrary.get_command_line().lower().split()
apply='-jinciquanyiapply' in flags
folder='/Game/Quanyi'
path=folder+'/M_QuanyiWater'

# Pixel footprint is anisotropic when the camera is almost level. Filter
# each band along its own direction so crosswind ripples survive that view.
wind="""
float2 fetch=normalize(float2(.39,.92)+.12*A.xy);
float2 breeze=float2(-fetch.y,fetch.x);
float gustPhase=Sec*.78+Box.x*.017;
float swell=dot(q,float2(.011,.016))+gustPhase+2.2*B.y;
float windward=smoothstep(6.,164.,D.x)*(.71+.29*sin(swell));
float2 dir=float2(.39,.92);
float span=max(abs(dot(du,dir)),abs(dot(dv,dir)));
float across=max(abs(dot(du,float2(-.92,.39))),abs(dot(dv,float2(-.92,.39))));
float dispersal=sin(dot(q,float2(.024,.039))+Sec*1.51+A.y*2.4);
float trainA=sin(dot(q,dir)*.078-Sec*5.04+1.23*dispersal+1.6*B.x);
float trainB=sin(dot(q,float2(-.92,.39))*.124-Sec*6.57+2.5*A.x+dispersal);
normalSlope+=windward*(fetch*.025*trainA*(1.-smoothstep(12.,45.,span))
                     +breeze*.018*trainB*(1.-smoothstep(7.,26.,across)));
// One submerged upwelling off the gauge axis. Source spacing, clock and
// amplitude differ per pool. The advancing wave packet fades at both ends.
float poolNo=round((Box.x+12650.)/1570.);
float2 vent=q-float2(-315.+poolNo*96.,192.-poolNo*239.);
float radius=length(vent);
float2 outflow=vent/max(1.,radius);
float radial=max(abs(dot(du,outflow)),abs(dot(dv,outflow)));
float cycle=frac(Sec*(.255+.017*poolNo)+.34*poolNo+.15);
float dist=radius-285.*cycle+5.*A.x;
float front=smoothstep(.01,.12,cycle)*(1.-smoothstep(.56,1.,cycle));
front*=1.-smoothstep(14.,101.,abs(dist+18.));
float spread=sin(.131*dist)+.37*sin(.232*dist+.8*cycle);
float source=.045*front*spread+.016*sin(.20*radius-6.*Sec)*(1.-smoothstep(4.,65.,radius));
normalSlope+=source*outflow*(1.-smoothstep(6.,23.,radial))*smoothstep(0.,30.,D.x);
"""
fresnel="""
float bank=smoothstep(0.,72.,D.x);
float fres=.031+.078*v+.74*pow(v,5.);
float grazing=smoothstep(.37,.91,v);
float3 pathTint=lerp(float3(.93,.992,.976),float3(.62,.91,.928),grazing);
"""
glints="""
float luminous=dot(reflected,float3(.2126,.7152,.0722));
float3 clearImage=max(0.,(reflected-.113)*1.14+.113)*pathTint;
float facets=saturate(.28+11.*Wave.x-7.*Wave.y);
float3 crest=float3(.95,.96,.81)*pow(facets,7.)*smoothstep(.106,.40,luminous);
float3 scatterTint=float3(.009,.063,.056)*(.35+.65*bank);
float skim=1.-smoothstep(2.,28.,Wave.w);
return clearImage*fres*occlusion*clamp(1.+1.69*Wave.x+.83*Wave.y,.8,1.15)
    +float3(.67,.88,.79)*(scatter+.011*crease)
    +((1.-fres)*scatterTint*(.41+.58*grazing)+.117*crest*skim*bank)*occlusion;
"""
bed="""
float run=smoothstep(24.,328.,D.x+42.*low);
float3 water=lerp(float3(.037,.14,.106),float3(.004,.036,.046),run);
"""
# Project the nearest three clumps onto planes perpendicular to the ray.
# Heights and root spacing match GardenLife::Springs. Resolve only broad
# leaf fans, not the random seed heads, and fade thin tips at distance.
rushes="""
float3 col=Behind.rgb;
float2 ray=R.xy;
float lenSq=dot(ray,ray);
float hand=abs(Box.x+12650.)<100.?1.:-1.;
float2 zone=float2((P.x-Box.x)*hand,P.y+6110.);
[branch] if(Plants>.01 && lenSq>.015 && Wave.w<14. && abs(zone.x-414.)<528. && abs(zone.y)<342.)
{
    float inv=rsqrt(lenSq);
    float2 dir=ray*inv;
    float2 lateral=float2(-dir.y,dir.x);
    float travel=clamp(-zone.y*dir.y/max(.07,dir.y*dir.y),0.,263.);
    float nearest=round((612.-zone.x-travel*dir.x*hand)/36.);
    float3 ids=clamp(nearest+float3(-1.,0.,1.),0.,11.);
    float3 dx=(612.-36.*ids-zone.x)*hand;
    float3 dy=37.*sin(2.4*ids)-zone.y;
    float3 span=dx*dir.x+dy*dir.y;
    float3 height=44.+63.*sin(ids*(3.14/11.));
    float3 h=(3.2+span*R.z*inv)/height;
    float3 x=(dx*lateral.x+dy*lateral.y)/height;
    float3 live=smoothstep(-2.,4.,span)*(1.-smoothstep(172.,258.,span));
    live*=1.-smoothstep(.85,1.1,h);
    float3 flicker=sin(ids*4.63+Sec*1.78)*.017*h;
    float3 sweep=(.078+.38*h)*(1.-.48*h);
    float3 fan=(x+flicker)/max(.052,sweep);
    float3 mask=(1.-smoothstep(.47,1.,abs(fan)+.39*h*h))*live;
    float3 ribs=sin(10.6*fan+ids*2.3+h*3.);
    float blur=smoothstep(.5,5.,Wave.w);
    float3 leaves=mask*(.61+.32*ribs*(1.-blur));
    float opacity=max(leaves.x,max(leaves.y,leaves.z));
    float3 tint=lerp(float3(.008,.029,.013),float3(.071,.096,.024),
                     saturate(.46+Wave.y*3.1+Wave.x*5.4));
    float edge=1.-smoothstep(5.,14.,Wave.w);
    col=lerp(col,tint,.94*opacity*edge);
}
return col;
"""


def reflection(p,ray,wave,time,box):
    behind=autumn.reflection(p,ray,wave,time,box)
    reeds=next(n for n in g.mel.get_material_expressions(g.mat)
               if isinstance(n,u.MaterialExpressionScalarParameter) and str(n.get_editor_property('parameter_name'))=='Reeds')
    return g.code('Measured reed fans above the southern shore',rushes,-735,-1430,
                  P=p,R=ray,Wave=wave,Box=box,Sec=time,Behind=behind,Plants=reeds)


changes=[
    ('float stir=sin(',wind+'float stir=sin('),
    ('lime*=1.-.21*post;',"""
float grain=sin(projected*.019+z*.027)*sin(projected*.008-z*.042);
float weep=1.-smoothstep(58.,204.,z+grain*17.);
lime*=(1.-.30*post)*(.91+.065*grain-.27*weep);
"""),
    ('Wave.xy*(1.-.74*taper)','Wave.xy*(1.-.39*taper)'),
    ('float fres=.041+.154*v+.64*pow(v,4.);',fresnel),
    ('''return reflected*fres*occlusion*clamp(1.+1.69*Wave.x+.83*Wave.y,.8,1.15)
       +float3(.67,.88,.79)*(scatter+.011*crease);''',glints),
    ('float3 water=lerp(float3(.006,.048,.052),float3(.044,.135,.081),shallow);',bed),
    ('float depth=12.+34.*smoothstep(4.,200.,D.x)+3.*low;',
     'float depth=9.+39.*smoothstep(4.,200.,D.x)+4.*low;'),
]

if not g.al.does_asset_exist(path):
    assert apply,path
    g.M,g.folder=folder,'/Game/Courtyard'
    g.start('QuanyiWater')
    g.mat.set_editor_property('two_sided',False)
    autumn.halls.sky.base.water(sky_override=reflection)
    custom=[n for n in g.mel.get_material_expressions(g.mat) if isinstance(n,u.MaterialExpressionCustom)]
    for old,new in changes:
        found=[n for n in custom if old in n.get_editor_property('code')]
        assert len(found)==1,old
        node=found[0]
        code=node.get_editor_property('code')
        assert code.count(old)==1
        node.set_editor_property('code',code.replace(old,new))
    g.finish()

mat=u.load_asset(path)
assert mat and mat!=autumn.mat and not mat.get_editor_property('tangent_space_normal')
assert not mat.get_editor_property('two_sided')
codes=[n.get_editor_property('code') for n in g.mel.get_material_expressions(mat)
       if isinstance(n,u.MaterialExpressionCustom)]
for token in [new for _,new in changes]+[rushes,autumn.trees,autumn.halls.portico,'padNormal','pillarDist','ProfileSampler','refract(']:
    assert sum(token in c for c in codes)==1,token
assert 'RangeProfile' in map(str,g.mel.get_texture_parameter_names(mat))
assert 'PoolBox' in map(str,g.mel.get_vector_parameter_names(mat))
for prop in ('BASE_COLOR','NORMAL','ROUGHNESS','EMISSIVE_COLOR'):
    assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+prop))
u.log('JC_QUANYI_ASSET wind=1 source=1 reflection=1 bed=1 reeds=1')

"""Apply underwater light only to the two near stairways. Preserve distant and pool graphs."""
import sys
from pathlib import Path
from types import SimpleNamespace
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g
import qianjie_import as clear
import huitan
import tabo_import as tabo

opacity="""
float edge=abs(P.x)-3000.;
float join=smoothstep(.5,36.,edge);
float wall=smoothstep(.1,17.,420.-abs(P.y));
float facing=saturate(dot(Eye,NormalWS));
float grazing=1.-pow(1.-facing,3.);
float transmission=exp2(-Length01*1.59);
float cover=.91*join*wall*grazing*transmission;
return 1.-cover;
"""

scatter="""
// DepthFade is a 200 cm linear interval in camera depth. Recover the
// underlying opaque hit along the view ray, not a pattern on the water.
float3 ray=P-Camera;
float3 bed=P+ray*(Length01*200./max(RangeCm,1.));
float depth=max(P.z-bed.z,0.);
float start=abs(P.x)-3000.;
float side=420.-abs(P.y);
float seal=smoothstep(.5,29.,start)*smoothstep(0.,18.,side);
float reach=(1.-smoothstep(.78,.99,Length01))*smoothstep(.8,6.,depth);
float reveal=smoothstep(1.,12.,abs(bed.x)-3000.)*(1.-smoothstep(3248.,3254.,abs(bed.x)));
float2 st=bed.xy+float2(.27,.18)*depth+NormalWS.xy*min(53.,depth*.72);
float2 h=st*.104;
float2 r=h+.78*sin(h.yx*1.38+float2(.65,-.51)*Sec)+.48*cos(h*2.08+Sec*.72);
float3 waves=sin(float3(dot(r,float2(.82,.37)),dot(r,float2(.56,-1.18)),dot(r,float2(-.48,.93)))
                 +float3(.8,-.55,.43)*Sec);
float sun=waves.x+waves.y*.73+waves.z*.63;
float threadLight=1.-smoothstep(.035,.33,abs(sun));
float veil=.5+.5*sin(.61*h.y+.53*cos(.83*h.x-Sec*.56)+.26*h.x+.38*Sec);
float focus=(.09+.91*threadLight*threadLight)*(.25+.75*veil);
float fall=exp2(-depth*.016);
float tread=frac((abs(bed.x)-3000.)/50.);
float rim=1.-smoothstep(.018,.14,tread);
float base=smoothstep(.0,.19,1.-tread);
float corner=min(3250.-abs(P.x),side);
float mottled=.5+.32*sin(P.y*.19+sin(P.x*.16))+.18*cos(P.x*.42-P.y*.29+Sec*.53);
float foot=1.-smoothstep(0.,13.+6.*mottled,corner);
float contact=(1.-smoothstep(.1,2.1,abs(corner-1.7-mottled)))*mottled;
float3 jade=float3(.005,.033,.031)*(.43+.57*fall);
float3 caustic=float3(.38,.51,.38)*focus+float3(.056,.074,.057)*rim*(.45+.55*veil);
float light=seal*reach*reveal*fall*(.28+.72*base)*(P.x>0.?1.:.62);
float3 bedLight=(jade*seal*reach+caustic*light)*(1.-.71*foot);
float age=smoothstep(-4.,8.,P.z);
return Image*(1.-age*.37*foot)+age*(bedLight+float3(.07,.09,.075)*contact);
"""
args=u.SystemLibrary.get_command_line().lower().split()
lan='-jincijielanapply' in args or '-jincijielancheck' in args
merge=lan or '-jincijierongapply' in args or '-jincijierongcheck' in args
if merge:
    # At the mouth the first two treads are 125 and 95 cm underwater.
    # Blend across their run, narrowing the opaque reach as the water recedes.
    opacity=opacity.replace('float join=smoothstep(.5,36.,edge);','''float span=36.+86.*smoothstep(30.,123.,P.z);
float join=smoothstep(.5,span,edge);''')
folder='/Game/Jierong' if merge else '/Game/Yingbo'
label='HuitanSteps_Jierong' if merge else 'HuitanSteps_Zhaojie'
if lan:
    folder='/Game/Jielan'
    label='HuitanSteps_Jielan'
    # The submerged ledges follow the opaque hit. Only the line against the
    # first dry riser follows the changing surface height during drawdown.
    # The bed hit on a vertical stone can fall on either side of the
    # 50 cm wrap. Give both limits the same light, then restore the bevel.
    scatter=scatter.replace('float rim=1.-smoothstep(.018,.14,tread);','''float facet=smoothstep(.012,.075,min(tread,1.-tread));
float rim=facet*(1.-smoothstep(.018,.14,tread));''')
    scatter=scatter.replace('float base=smoothstep(.0,.19,1.-tread);',
                            'float base=lerp(.60,smoothstep(.0,.19,1.-tread),facet);')
    scatter=scatter.replace('return Image*(1.-age*.37*foot)+age*(bedLight+float3(.07,.09,.075)*contact);','''
float landing=3000.+50.*clamp(ceil(P.z/30.),0.,5.);
float gap=landing-abs(P.x);
float meniscus=gap-1.7-1.6*mottled-NormalWS.x*6.;
float lip=(1.-smoothstep(.35,2.35,abs(meniscus)))*smoothstep(.29,.81,veil*.4+.6*mottled);
float shade=(1.-smoothstep(.1,18.+5.*mottled,gap))*smoothstep(-1.,1.,gap);
float shoulder=1.-smoothstep(3.,54.,side);
float pool=seal*reach*reveal*fall;
float relief=lerp(.47,smoothstep(.02,.32,1.-tread),facet);
float bevel=facet*(1.-smoothstep(.012,.19,tread))*(.42+.58*veil);
float glow=(.36+.64*relief)*(.35+.65*veil);
float3 beam=(float3(.097,.119,.084)*glow+float3(.26,.284,.19)*bevel
            +float3(.34,.37,.21)*focus)*(.41+.59*relief);
float3 detail=beam*pool*(1.-.78*shoulder)*(1.-.84*shade);
float shadow=max(.37*foot,max(.53*shade,.25*shoulder*seal));
float3 fleck=float3(.34,.39,.32)*lip*seal*smoothstep(0.,5.,gap);
return Image*(1.-age*shadow)+age*(bedLight+float3(.07,.09,.075)*contact+detail+fleck);''')
path=folder+'/M_'+label
tide=huitan.recess(tabo.tide)
if not g.al.does_asset_exist(path):
    assert ('-jincijielanapply' if lan else '-jincijierongapply' if merge else '-jincizhaojieapply') in args,path
    clear.configure(folder,label,tide,bed=SimpleNamespace(opacity=opacity,scatter=scatter))
mat=u.load_asset(path)
assert mat and mat.get_editor_property('blend_mode')==u.BlendMode.BLEND_TRANSLUCENT
assert mat.get_editor_property('refraction_method')==u.RefractionMode.RM_PIXEL_NORMAL_OFFSET
nodes=g.mel.get_material_expressions(mat)
codes=[n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom)]
assert all(source in codes for source in (scatter,opacity,clear.bend))
assert all(any(src in text for text in codes) for src in (tide.slope,tide.backwash,tide.shell))
assert {str(n.get_editor_property('parameter_name')) for n in nodes
        if isinstance(n,u.MaterialExpressionVectorParameter)}==set(tabo.names)
for pin in ('NORMAL','OPACITY','REFRACTION','EMISSIVE_COLOR','BASE_COLOR'):
    assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+pin)),pin
u.log('JC_ZHAOJIE_ASSET material='+mat.get_name()+' depth=200 events=4')

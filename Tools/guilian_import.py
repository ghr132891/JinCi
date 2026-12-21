"""Aged bronze and worn raised edges on the bridge's central lotus only."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0,str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import surface_materials as g

source="""
float r=length(P.xy);
float wear=smoothstep(.18,.69,Grain.r+.12*Large.g);
float oxide=smoothstep(.45,.66,Large.r+.21*(Grain.b-.4)+.062*sin(r*.27+Large.b*4.));
float2 d=abs(r-float2(340.5,379.));
float band=1.-smoothstep(1.1,3.4,min(d.x,d.y));
float grooves=.5+.5*cos(r*3.71+Grain.g*.69);
float turned=grooves*(1.-smoothstep(80.,84.,r)+band);
float peak=clamp((Dye.g-.22)*2.5,.0,1.);
float polish=saturate(peak*.67+.27*wear+.17*turned);
float3 copper=Dye.rgb*float3(1.12,.88,.66)*(.58+.67*Grain.r+.49*Large.g);
float3 verdigris=float3(.029,.106,.085)*(.59+.86*Grain.b);
float3 aged=lerp(copper,verdigris,oxide*(1.-.78*polish));
float gloss=lerp(.62,.235,polish)+.16*oxide-.044*turned;
return float4(aged,clamp(gloss,.17,.83));
"""
if __name__=='__main__':
    g.M='/Game/Yurun'
    path=g.M+'/M_GuilianBronze'
    deck=u.load_asset('/Game/Yuzhao/SM_YuZhaoDeck')
    slot,=[i for i,item in enumerate(deck.static_materials) if str(item.material_slot_name)=='Metal']
    assert slot>=0 and deck.get_material(slot).get_name()=='M_YuZhaoBronze'
    if not g.al.does_asset_exist(path):
        assert '-jinciguilianapply' in u.SystemLibrary.get_command_line().lower().split()
        g.start('GuilianBronze')
        pos=g.node('WorldPosition',-2310,-400)
        colour=g.node('VertexColor',-1080,-830)
        ready=g.node('ScalarParameter',-930,715,parameter_name='ReturnSeal',default_value=0.)
        uv=g.code('Hammered pores','return P.xy/48.;',-1912,-170,2,P=pos)
        wide=g.code('Weathering','return float2(.73*P.x-.61*P.y,.61*P.x+.73*P.y)/215.;',-1890,-571,2,P=pos)
        micro=g.sample('Limestone_C',-1510,-53,uv)
        coarse=g.sample('Limestone_C',-1510,-509,wide)
        relief=g.sample('Limestone_N',-1510,415,uv)
        shade=g.code('Chased brass and verdigris',source,-875,-395,4,P=pos,Dye=colour,Grain=micro,Large=coarse)
        g.output(g.code('Patinated bronze','return Coat.rgb;',-398,-478,Coat=shade),'BASE_COLOR')
        g.output(g.code('Polished high points','return Coat.a;',-396,-176,1,Coat=shade),'ROUGHNESS')
        g.output(g.code('Metal exposed through oxide','return lerp(.78,.29,smoothstep(.35,.7,Coat.a));',-396,73,1,Coat=shade),'METALLIC')
        g.output(g.code('Pitted finish','return normalize(float3(N.xy*.36,1.));',-390,348,N=relief),'NORMAL')
        g.output(g.code('Safe return inlay',"""
float r=length(P.xy);
float edge=min(abs(r-342.),abs(r-82.));
float seal=1.-smoothstep(1.,3.8,edge);
float seeds=smoothstep(15.2,16.3,P.z)*(1.-smoothstep(32.,44.,r));
return float3(.82,.40,.104)*Ready*max(seal,seeds);
""",-365,662,P=pos,Ready=ready),'EMISSIVE_COLOR')
        g.finish()
    mat=u.load_asset(path)
    nodes=g.mel.get_material_expressions(mat)
    assert 'ReturnSeal' in set(map(str,g.mel.get_scalar_parameter_names(mat)))
    assert any(n.get_editor_property('code')==source for n in nodes if isinstance(n,u.MaterialExpressionCustom))
    assert len([n for n in nodes if isinstance(n,u.MaterialExpressionTextureSample)])==3
    for prop in ('BASE_COLOR','ROUGHNESS','METALLIC','NORMAL','EMISSIVE_COLOR'):
        assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+prop))
    u.log('JC_GUILIAN_ASSET metal='+str(slot)+' samplers=3')

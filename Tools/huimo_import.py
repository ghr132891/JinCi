"""Reactive stone for the mountain gate gauge. Leave the original gauge and lamp intact."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0,str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import surface_materials as g

source="""
float3 q=P.xyz-float3(-28077.,-586.,3600.);
float3 lime=float3(.476,.405,.276)*(.98+.052*sin(q.x*.44+q.y*.39)+.035*cos(q.z*.24-q.y*.52));
float face=saturate((q.y+27.)*.24)*saturate((14.-q.x)*.23);
float a=q.x+q.y*1.13;
float grit=Fine.g-.51;
float pits=saturate(.38+(.53-Fine.r)*3.6+(.51-Cloud.g)*2.8);
float foot=1.-smoothstep(2.,29.,q.z);
float seam=1.-smoothstep(.0,.062,abs(frac(.0072*P.x+.011*P.y+.41*Cloud.g)-.65));
float damp=saturate(.74*foot+.35*seam*foot+.29*pits);
float3 body=Tint.rgb;
// Reconstruct the missing mortar under the second baked stroke only.
float upper=smoothstep(91.,93.,q.z)*(1.-smoothstep(102.,104.,q.z));
float reveal=upper*saturate((lime.r-Tint.r)*19.);
body=lerp(body,lime,reveal*Clean);
float3 dry=body*(1.18+.74*(Fine.rgb-.53)+.82*(Cloud.g-.53)-.28*pits);
dry=lerp(dry,float3(.047,.064,.029)*(.56+.78*Fine.g),damp*smoothstep(.18,.78,pits)*.83);
float z=q.z-86.+.36*sin(a*.45+q.z)+grit*1.86;
float pore=sin(a*.61)+.61*sin(a*1.62+2.8*Cloud.r)+.32*cos(a*3.7);
float fibre=smoothstep(.3,1.65,pore+grit*4.);
float t=saturate(Rise*1.18-.14);
float head=15.*smoothstep(.08,.81,t)+1.95*pore+2.1*grit;
float edge=z-head;
float trail=(1.-smoothstep(-.33,.73,edge))*smoothstep(-1.7,.25,z)*(1.-smoothstep(13.,16.,z));
float envelope=smoothstep(.02,.25,t)*(1.-smoothstep(.70,1.,t));
float flow=face*envelope*trail*(.17+.81*fibre)*(1.-Clean);
float wake=(1.-smoothstep(.22,1.26,abs(edge)))*trail*envelope*face*(1.-Clean);
float lower=1.-smoothstep(.58,2.6,abs(z));
float mark=max(lower,(1.-Clean)*(1.-smoothstep(.49,2.23,abs(z-13.))));
float boundary=exp(-.36*abs(z))+(1.-Clean)*exp(-.37*abs(z-13.));
float wet=face*saturate(.88*mark+.33*boundary+.52*flow);
float3 film=lerp(dry,float3(.008,.018,.022),saturate(flow+.31*wet));
float3 base=film+float3(.06,.115,.10)*wake;
float gloss=saturate(.72+(.55-Fine.g)*.83+(.52-Cloud.r)*.65);
return float4(base,lerp(gloss,.17,saturate(wet+.78*wake)));
"""
if __name__=='__main__':
    g.M='/Game/Quming'
    path=g.M+'/M_HuimoGauge'
    ruler=u.load_asset(g.M+'/SM_Quming')
    slot,=[i for i,m in enumerate(ruler.static_materials) if str(m.material_slot_name)=='Stone']
    assert ruler.get_material(slot).get_name()=='M_QuandengStone'
    if not g.al.does_asset_exist(path):
        assert '-jincihuimoapply' in u.SystemLibrary.get_command_line().lower().split()
        g.start('HuimoGauge')
        g.mat.set_editor_property('two_sided',False)
        uv=g.node('TextureCoordinate',-2450,-140)
        grain=g.code('Pores','return UV.xy*1.61;',-2060,-299,2,UV=uv)
        wide=g.code('Rain','return UV.xy*float2(.43,.38);',-2060,224,2,UV=uv)
        fine=g.sample('Limestone_C',-1660,-409,grain)
        cloud=g.sample('Limestone_C',-1660,-65,wide)
        relief=g.sample('Limestone_N',-1580,296,grain)
        p=g.node('WorldPosition',-1660,-1050)
        dye=g.node('VertexColor',-1660,-754)
        rise=g.node('ScalarParameter',-1070,301,parameter_name='Rise',default_value=0.)
        clean=g.node('ScalarParameter',-1070,480,parameter_name='Clean',default_value=0.)
        coat=g.code('Two strokes, thirteen centimetres apart',source,-923,-654,4,
                    P=p,Tint=dye,Fine=fine,Cloud=cloud,Rise=rise,Clean=clean)
        g.output(g.code('Stone and wet ink','return Coat.rgb;',-377,-507,Coat=coat),'BASE_COLOR')
        g.output(g.code('Glaze on ink','return Coat.a;',-376,-231,1,Coat=coat),'ROUGHNESS')
        g.output(g.code('Limestone grain','return normalize(float3(N.xy*.57,1.));',-353,87,N=relief),'NORMAL')
        g.finish()
    mat=u.load_asset(path)
    nodes=g.mel.get_material_expressions(mat)
    assert {str(n.get_editor_property('parameter_name')) for n in nodes
            if isinstance(n,u.MaterialExpressionScalarParameter)}=={'Rise','Clean'}
    assert any(n.get_editor_property('code')==source for n in nodes if isinstance(n,u.MaterialExpressionCustom))
    assert len([n for n in nodes if isinstance(n,u.MaterialExpressionTextureSample)])==3
    for prop in ('BASE_COLOR','NORMAL','ROUGHNESS'):
        assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+prop))
    u.log(f'JC_HUIMO_MATERIAL {mat.get_name()} slot={slot}')

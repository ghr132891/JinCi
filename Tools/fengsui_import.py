"""Wind-eye bronze, silk, airborne leaves and fine streamers. Create missing assets only."""
from pathlib import Path
import sys
import unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g

folder='/Game/Fengsui'
args=u.SystemLibrary.get_command_line().lower().split()
fengjin='-jincifengjinapply' in args or '-jincifengjincheck' in args
name='Fengjin' if fengjin else 'Fengsui'
path=folder+'/M_'+name
apply=('-jincifengjinapply' if fengjin else '-jincifengsuiapply') in args
motion="""
if (Kind<.53) return float3(0.,0.,0.);
if (Kind<.69) {
    float h=UV.x;
    float a=Data.x;
    float phase=h*10.-Sec*3.9+Data.y;
    float pulse=.65+.35*sin(1.34*Sec+Data.y);
    float wave=sin(phase)+.37*sin(1.94*phase+Sec*.86);
    float turn=cos(phase*.74)+.48*sin(2.36*phase);
    float2 n=float2(cos(a),sin(a));
    float edge=UV.y*2.-1.;
    float2 arc=n*(16.*turn+edge*6.*cos(phase))+float2(-n.y,n.x)*(32.*wave+edge*3.*sin(phase*2.));
    return float3(h*pulse*arc, h*(11.*turn+6.*edge*wave));
}
float cycle=frac(Data.x+Sec*(.23+.094*frac(Data.y*.53)));
float p=Data.y+cycle*5.43;
float radius=Size.y+cycle*(23.+35.*sin(p*.79+Data.y));
float3 centre=float3(float2(cos(p),sin(p))*radius,17.+cycle*505.);
float fade=smoothstep(.0,.135,cycle)*(1.-smoothstep(.74,1.,cycle));
float3 local=float3(Delta.xy,Size.x);
float spin=Sec*3.4+Data.y;
if(Kind<.86){
    float sn=sin(spin),cs=cos(spin);
    local.xy=mul(float2x2(cs,-sn,sn,cs),local.xy);
    local.z+=local.y*sin(spin*.84);
}
float p0=Data.y+Data.x*5.43;
float radius0=Size.y+Data.x*(23.+35.*sin(p0*.79+Data.y));
float3 rest=float3(float2(cos(p0),sin(p0))*radius0,17.+Data.x*505.);
return centre-rest+local*fade-float3(Delta.xy,Size.x);
"""
fabric="""
float3 pigment=Dye;
if(Kind<.51){
    float patina=saturate((Grain.r-.41)*3.5);
    pigment*=.68+.62*Grain.rgb;
    if(Kind>.09 && Kind<.37) pigment=lerp(pigment,float3(.032,.084,.061),.35*patina);
}
if(Kind>.53 && Kind<.69){
    float edge=abs(2.*UV.y-1.);
    float piping=smoothstep(.73,.782,edge)*(1.-smoothstep(.87,.93,edge));
    float s=UV.x*11.;
    float trim=1.-smoothstep(.026,.076,abs(abs(frac(s)-.5)+edge*.31-.29));
    float knot=smoothstep(.76,.78,UV.x)*(1.-smoothstep(.942,.956,UV.x));
    float weave=sin(UV.y*83.)*sin(UV.x*1055.);
    float aa=1.-smoothstep(.0008,.004,abs(ddx(UV.x))+abs(ddy(UV.x)));
    pigment*=.86+.11*sin(15.*UV.y+UV.x*21.)+.095*weave*aa;
    pigment=lerp(pigment,float3(.85,.48,.114),max(piping,trim*knot));
}
return pigment;
"""
shine="""
if (Kind>.86) return Base*(.07+.42*pow(saturate(.52+.48*sin(UV.x*6.-Sec*3.6+Seed.y)),3.));
if (Kind>.69) return Base*.43;
if (Kind>.53) return Base*(.17+.66*pow(saturate(.5+.5*cos(Sec*3.9-UV.x*10.)),5.));
if (Kind>.37) return Base*(.63+.3*sin(Sec*2.3+UV.x*5.));
return Base*.022;
"""
if fengjin:
    # UV2.x scales the twist at the edge. The narrow tail needs less differential
    # motion than the broad silk. Fold and rolled hems share centreline motion.
    motion=motion.replace("float edge=UV.y*2.-1.;","float edge=(UV.y*2.-1.)*Delta.x;")
    fabric=fabric.replace("float s=UV.x*11.;", """
    float coverage=1.-smoothstep(.045,.21,fwidth(UV.y));
    piping=lerp(.16,piping,coverage);
    float s=UV.x*11.;""").replace("trim*knot", "trim*knot*coverage")
    shine=shine.replace("if (Kind>.37) return Base*(.63+.3*sin(Sec*2.3+UV.x*5.));", """
if (Kind>.475) {
    float signal=.80+.20*sin(Sec*4.+UV.x*2.);
    return Base*.022+float3(.09,.67,.47)*Ready*signal;
}
if (Kind>.37) return Base*(.50+.21*sin(Sec*2.3+UV.x*5.)+Ready*1.45);
""")
if not g.al.does_asset_exist(path):
    assert apply,path
    g.M=folder
    g.folder='/Game/Courtyard'
    g.start(name)
    g.mat.set_editor_property('two_sided',True)
    t=g.node('Time',-1910,330)
    c=g.node('VertexColor',-1910,-431)
    uv,data,delta,size=[g.node('TextureCoordinate',-1570,170*i,coordinate_index=i) for i in range(4)]
    grain=g.sample('Limestone_C',-1040,-790,uv)
    base=g.code('Woven borders and patinated casting',fabric,-611,-432,Dye=c,Kind=(c,'A'),UV=uv,Grain=grain)
    g.output(base,'BASE_COLOR')
    inputs=dict(Kind=(c,'A'),Base=base,Sec=t,UV=uv,Seed=data)
    if fengjin:
        inputs['Ready']=g.node('ScalarParameter',-900,105,parameter_name='LiftReady',default_value=0.)
    g.output(g.code('Sunlit silk and celadon inlay',shine,-328,-208,**inputs),'EMISSIVE_COLOR')
    g.output(g.code('Oxidised bronze','return Kind>.09 && Kind<.37 ? .59 : .0;',-480,70,1,Kind=(c,'A')),'METALLIC')
    g.output(g.code('Stone metal and thread','return Kind<.09 ? .83 : Kind<.36 ? .42 : .57;',-480,220,1,Kind=(c,'A')),'ROUGHNESS')
    g.output(g.code('Updraft at two anchor points',motion,-567,676,Kind=(c,'A'),UV=uv,Sec=t,Data=data,Delta=delta,Size=size),'WORLD_POSITION_OFFSET')
    g.finish()

mat=u.load_asset(path)
assert mat and mat.get_editor_property('two_sided')
nodes=g.mel.get_material_expressions(mat)
sources=[n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom)]
assert all(text in sources for text in (motion,fabric,shine))
for pin in ('BASE_COLOR','EMISSIVE_COLOR','METALLIC','ROUGHNESS','WORLD_POSITION_OFFSET'):
    assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+pin))
if fengjin:
    assert set(map(str,g.mel.get_scalar_parameter_names(mat)))=={'LiftReady'}
    assert 'Ready*signal' in shine and 'Delta.x' in motion and 'trim*knot*coverage' in fabric
    assert sum(isinstance(n,u.MaterialExpressionTextureSample) for n in nodes)==1
    u.log('JC_FENGJIN_ASSET opaque=1 silk=1 leaves=1 ready=1')
else:
    u.log('JC_FENGSUI_ASSET opaque=1 silk=1 leaves=1')

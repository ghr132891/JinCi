"""Woven lotus and couched gold for the suspended knot and its release silk."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g

apply='-jincichuishouapply' in u.SystemLibrary.get_command_line().lower().split()
g.M='/Game/Chuishou'
path=g.M+'/M_Chuishou'

# Length / width is carried separately for the long drop and short tails.
# An analytic footprint filters the weave and the small stitched details.
brocade="""
float2 p=float2(UV.y-.5, UV.x*abs(Seed.x));
float2 fw=max(fwidth(p),.00001);
float aa=max(fw.x,fw.y);
float edge=abs(p.x);
float thread=1.-smoothstep(.004,.023,aa);
float warp=cos(p.x*313.)*cos(p.y*396.);
float trim=1.-smoothstep(.009,.015+aa*.5,abs(edge-.431));
float hem=1.-smoothstep(.003,.008+aa*.5,abs(edge-.389));
float border=1.-smoothstep(.006,.012+aa*.35,abs(edge-.481));
float seam=smoothstep(.38,.39+aa,edge);
float2 cell=float2(p.x,frac(p.y+.24)-.5);
float2 q=abs(cell);
float2 d=float2(max(q.x,q.y),min(q.x,q.y));
float leaf=length((d-float2(.147,0.))*float2(1.,2.31));
float petal=1.-smoothstep(.005,.014+aa*.43,abs(leaf-.13));
float rim=1.-smoothstep(.006,.012+aa*.4,abs(q.x+q.y-.353));
float eye=1.-smoothstep(.032,.049+aa*.4,length(cell));
float fade=1.-smoothstep(.019,.085,aa);
float motif=max(eye,max(petal,rim*.48))*fade;
float endmark=smoothstep(.685,.71,UV.x);
float stripe=abs(abs(UV.x-.69)-.012)*abs(Seed.x);
float bar=1.-smoothstep(.01,.03+aa*.45,stripe);
float metal=max(max(trim,max(hem,border)*.75)*fade,max(bar*fade,motif*endmark));
float3 dye=Dye*(.61+.14*Grain.r+.052*warp*thread+.21*motif-.21*seam);
float3 gold=float3(.66,.367,.102)*(.57+.48*Grain.g+.065*cos(p.y*208.)*thread);
return Kind<.5 ? Dye*(.71+.53*Grain.rgb) : lerp(dye,gold,metal);
"""
relief="""
float2 p=float2(UV.y-.5,UV.x*abs(Seed.x));
float2 w=fwidth(p);
float grain=1.-smoothstep(.003,.019,max(w.x,w.y));
float fold=sin(70.*p.x+1.6*sin(p.y*2.2))*.045;
float thread=.078*sin(313.*p.x)*grain;
float lip=(p.x-sign(p.x)*.431)*62.;
float hem=.21*lip*exp(-lip*lip);
return Kind<.5 ? float3(0.,0.,1.) : normalize(float3(.061*grain*sin(p.y*396.),thread+fold+hem,1.));
"""
motion="""
if (Kind<.5) return float3(0.,0.,0.);
float h=UV.x;
float phase=9.4*h-Sec*3.34+Seed.y;
float gust=.68+.32*sin(1.3*Sec+Seed.y);
float swing=sin(phase)+.36*sin(phase*1.86+.5*Sec);
float edge=(UV.y*2.-1.)*cos(phase*.73);
float2 dir=float2(.38,.925*sign(Seed.x));
float2 lateral=float2(-dir.y,dir.x);
return h*gust*float3(dir*(14.*swing+edge*4.)+lateral*(9.*cos(phase*.68)+edge*5.),6.*sin(phase+edge));
"""
if not g.al.does_asset_exist(path):
    assert apply,path
    g.start('Chuishou')
    g.folder='/Game/Courtyard'
    uv=g.node('TextureCoordinate',-1810,-130,coordinate_index=0)
    data=g.node('TextureCoordinate',-1810,70,coordinate_index=1)
    c=g.node('VertexColor',-1810,284)
    t=g.node('Time',-1830,480)
    scaled=g.code('Slub scale','return float2(UV.x*abs(Seed.x),UV.y)*.62;',-1530,-555,2,UV=uv,Seed=data)
    grain=g.sample('Limestone_C',-1150,-685,scaled)
    args=dict(UV=uv,Seed=data,Kind=(c,'A'))
    base=g.code('Four petal brocade',brocade,-770,-420,Grain=grain,Dye=c,**args)
    g.output(base,'BASE_COLOR')
    g.output(g.code('Stitched edge',relief,-765,114,**args),'NORMAL')
    g.output(g.code('Dim bounce','return Pigment*.066;',-345,-146,Pigment=base),'EMISSIVE_COLOR')
    g.output(g.code('Thread roughness','return Kind<.5 ? .43 : .71-.18*saturate((Pigment.r-.24)*4.);',
                    -345,102,1,Kind=(c,'A'),Pigment=base),'ROUGHNESS')
    g.output(g.code('Bronze and gilt','return Kind<.5 ? .61 : .37*saturate((Pigment.r-.3)*4.);',
                    -345,327,1,Kind=(c,'A'),Pigment=base),'METALLIC')
    g.output(g.code('Pinned at the eye',motion,-765,465,Sec=t,**args),'WORLD_POSITION_OFFSET')
    g.finish()

mat=u.load_asset(path)
assert mat and mat.get_editor_property('two_sided')
sources=[n.get_editor_property('code') for n in g.mel.get_material_expressions(mat)
         if isinstance(n,u.MaterialExpressionCustom)]
assert all(text in sources for text in (motion,brocade,relief))
for pin in ('BASE_COLOR','NORMAL','EMISSIVE_COLOR','METALLIC','ROUGHNESS','WORLD_POSITION_OFFSET'):
    assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+pin))
u.log(f'JC_CHUISHOU_OK apply={int(apply)} pins=6 double=1')

"""Wenjin. Grazing reflection and worn brass inlays at the theatre pool."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import jinglan_water as pool
from yingling_water import g, install

FOLDER = '/Game/Wenjin'

# The ground footprint grows rapidly along a grazing ray. Filter the two
# wave trains along their actual propagation directions, including the bend.
FILTER = """
float2 spanX=ddx(delta), spanY=ddy(delta);
float2 footprint=float2(abs(dot(spanX,wind))+abs(dot(spanY,wind)),
                       abs(dot(spanX,across))+abs(dot(spanY,across)));
float2 span=lerp(pixel.xx,footprint,.76);
"""
WAVE = pool.WAVE.replace("float phase=",FILTER+"float phase=")
for cutoff,axis in (("12.,36.","x"),("9.,23.","y"),("5.,15.","x")):
    rule = f"smoothstep({cutoff},pixel)"
    assert WAVE.count(rule)==1
    WAVE = WAVE.replace(rule, f"smoothstep({cutoff},span.{axis})")

# The 4096 x 1024 hemispherical capture has ~652 texels per radian.
# Avoid deriving the LOD of the remote skyline from centimetres on the floor.
SKYLINE = """
float lateral=length(float2(ddx(Eye.z),ddy(Eye.z)))*652.;
float distant=smoothstep(3.,11.,Wave.w)*(1.-smoothstep(.20,.42,Eye.z));
float angular=clamp(.68+log2(max(1.,lateral))+.42*smoothstep(16.,36.,Wave.w),.88,2.15);
lod=lerp(lod,angular,distant*(.70+.30*through));
"""
DOME = pool.DOME.replace("float3 env=",SKYLINE+"float3 env=")
assert DOME.count(SKYLINE)==1 and WAVE.count(FILTER)==1

# Both the reversed glyph and the narrow border are stationary. Project
# fine pitting from above so scaling the cylinder never stretches its grain.
ALLOY = """
float cast=saturate(.54+(Grain.g-.192)*3.18+(Oxide.r-.16)*1.81);
float rim=1.-smoothstep(3607.,3611.,P.z);
float top=lerp(smoothstep(3616.45,3619.25,P.z),smoothstep(3605.,3606.2,P.z),rim);
float wear=saturate(.61*top+.72*cast-.12*rim);
float tarnish=smoothstep(.57,.94,1.-cast+.13*rim-.23*top);
float3 brass=lerp(float3(.26,.125,.043),float3(.79,.489,.157),wear);
float3 green=lerp(float3(.033,.048,.031),float3(.072,.141,.112),cast);
return float4(lerp(brass,green,tarnish),saturate(.39+.33*tarnish+.15*(1.-wear)));
"""


def inlay(apply):
    path=FOLDER+'/M_WenjinBrass'
    if not g.al.does_asset_exist(path):
        assert apply,path
        g.M=FOLDER
        g.folder='/Game/Courtyard'
        g.start('WenjinBrass')
        g.mat.set_editor_property('two_sided',False)
        g.mat.set_editor_property('used_with_instanced_static_meshes',True)
        p=g.node('WorldPosition',-2180,-160)
        def grain(title,expr,y):
            uv=g.code(title,'return '+expr+';',-1860,y,2,P=p)
            return g.sample('Silt_C',-1420,y,uv)
        a=grain('Hammer marks','P.xy/17.',118)
        b=grain('Oxide scale','float2(.8*P.x-.6*P.y,.6*P.x+.8*P.y)/91.',462)
        alloy=g.code('Exposed brass and oxide',ALLOY,-1024,-120,4,P=p,Grain=a,Oxide=b)
        g.output(g.code('Inlay colour','return A.rgb;',-544,-162,A=alloy),'BASE_COLOR')
        g.output(g.code('Rough tarnish','return A.w;',-544,74,1,A=alloy),'ROUGHNESS')
        g.output(g.code('Exposed metal','return saturate(.75-.87*A.w);',-544,316,1,A=alloy),'METALLIC')
        g.scalar(.42,'SPECULAR',554)
        g.finish()
    mat=u.load_asset(path)
    assert mat and not mat.get_editor_property('two_sided')
    assert mat.get_editor_property('used_with_instanced_static_meshes')
    nodes=g.mel.get_material_expressions(mat)
    code=[n.get_editor_property('code').strip() for n in nodes if isinstance(n,u.MaterialExpressionCustom)]
    assert code.count(ALLOY.strip())==1
    assert [n.get_editor_property('texture').get_name() for n in nodes
            if isinstance(n,u.MaterialExpressionTextureSample)]==['T_Silt_C']*2
    for prop in ('BASE_COLOR','ROUGHNESS','METALLIC','SPECULAR'):
        assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+prop))
    assert not g.mel.get_material_property_input_node(mat,u.MaterialProperty.MP_EMISSIVE_COLOR)
    u.log(f'JC_WENJIN_BRASS apply={int(apply)} graph={len(nodes)} emissive=0')


# Fixed plinth. The paired incisions and worn lip are local to its top.
STONE = """
float2 gap=float2(90.5,93.)-abs(P.xy-float2(-19442.,687.));
float edge=max(0.,min(gap.x,gap.y));
float aa=clamp(fwidth(edge),.05,3.);
float vein=saturate((Grain.g-.22)*1.95);
float dark=min(abs(edge-5.2),abs(edge-8.));
float cut=(1.-smoothstep(.31,.52+aa,dark))*(1.-smoothstep(.77,2.4,aa));
float bevel=1.-smoothstep(.15,.78+aa,abs(edge-6.4));
float worn=(1.-smoothstep(.4,2.7,edge))*(.15+.66*vein);
float3 slate=Grain.rgb*float3(.081,.092,.099)*(.68+.52*vein);
slate*=lerp(.63,1.,smoothstep(3614.,3616.5,P.z));
return slate*(1.-.76*cut)+float3(.113,.092,.053)*(.56*bevel*vein+worn);
"""


def tablet(apply):
    path=FOLDER+'/M_WenjinStone'
    if not g.al.does_asset_exist(path):
        assert apply,path
        g.M=FOLDER
        g.folder='/Game/Courtyard'
        g.start('WenjinStone')
        g.mat.set_editor_property('two_sided',False)
        g.mat.set_editor_property('used_with_instanced_static_meshes',True)
        p=g.node('WorldPosition',-1830,-122)
        uv=g.code('Mineral scale','return P.xy/164.;',-1440,370,2,P=p)
        grain=g.sample('Limestone_C',-1010,80,uv)
        normal=g.sample('Limestone_N',-1010,525,uv)
        g.output(g.code('Double incised line',STONE,-553,-120,P=p,Grain=grain),'BASE_COLOR')
        g.output(g.code('Worn surface','return normalize(float3(N.xy*.48,N.z));',-553,513,N=normal),'NORMAL')
        g.output(grain,'ROUGHNESS','A')
        g.scalar(.32,'SPECULAR',325)
        g.finish()
    mat=u.load_asset(path)
    assert mat and mat.get_editor_property('used_with_instanced_static_meshes')
    nodes=g.mel.get_material_expressions(mat)
    assert [n.get_editor_property('code').strip() for n in nodes
            if isinstance(n,u.MaterialExpressionCustom)].count(STONE.strip())==1
    assert {n.get_editor_property('texture').get_name() for n in nodes
            if isinstance(n,u.MaterialExpressionTextureSample)}=={'T_Limestone_C','T_Limestone_N'}
    for prop in ('BASE_COLOR','NORMAL','ROUGHNESS'):
        assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+prop))
    u.log(f'JC_WENJIN_STONE apply={int(apply)} graph={len(nodes)}')


if __name__=='__main__':
    apply='-jinciwenjinapply' in u.SystemLibrary.get_command_line().lower().split()
    install(apply,folder=FOLDER,label='WenjinWater',wave=WAVE,bed=pool.BED,dome=DOME,lesson=True)
    inlay(apply)
    tablet(apply)

"""Build the fish pond's waterline-driven limestone without modifying Taiting."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())) / "Tools"))
import surface_materials as g
from taiting_import import finish


def stone(*, runoff=False):
    p = g.node("WorldPosition", -2600, -410)
    t = g.node("VertexColor", -1280, -970)
    level = g.node("ScalarParameter", -1510, -620, parameter_name="Waterline", default_value=125.)
    st = g.node("TextureCoordinate", -2550, 640)
    # World coordinates keep wet tracks in place when the bank switches mesh.
    macro_uv = g.code("Bedding planes", """
float a=abs(P.x)>abs(P.y) ? P.y : P.x;
float2 q=float2(a+.21*P.z, .97*P.z-.14*a);
q+=float2(71.,96.)*sin(float2(.0061*a+.0027*P.z,.0052*a-.004*P.z));
return q/769.;
""", -2220, -480, 2, P=p)
    macro = g.sample("Limestone_C", -1930, -480, macro_uv)
    seep_uv = g.code("Interrupted seepage", """
float a=abs(P.x)>abs(P.y) ? P.y : P.x;
float bend=4.*sin(.017*a+.012*P.z)+13.*(Rock.r-.5);
return float2((a+bend)/113.,(P.z-.05*a)/641.);
""" if runoff else """
float a=abs(P.x)>abs(P.y) ? P.y : P.x;
float curve=13.*sin(.013*a+.012*P.z)+33.*(Rock.r-.5);
return float2((a+curve)/247.,(P.z-.07*a+.23*curve)/457.);
""", -1580, -125, 2, P=p, Rock=macro)
    seep = g.sample("Limestone_C", -1230, -129, seep_uv)
    # Use the same distorted coordinates for pores and their tangent normals.
    uv = g.code("Irregular face grain", """
float2 q=UV*.27;
q+=.19*sin(float2(.81*q.y+.42*q.x,1.07*q.x-.31*q.y));
return q+float2(.33,-.41)*(Rock.g-.5);
""", -1590, 520, 2, UV=st, Rock=macro)
    grain = g.sample("Limestone_C", -1220, 340, uv)
    normal = g.sample("Limestone_N", -780, 761, uv)
    # Keep the four original texture reads. The old flood mark is fixed,
    # the moving meniscus follows the pool, and runoff stays in world space.
    state = g.code("Moving wet edge and retained water", """
float rock=Rock.g-.5;
float s=Seep.r-.5;
float grain=Stone.r-.5;
float track=smoothstep(-.05,.14,-s+.29*rock-.16*grain);
float pores=14.*s+18.*rock+6.*grain;
float crest=P.z-125.+pores;
float edge=P.z-Level+pores*.55;
float fresh=1.-smoothstep(-1.,4.+11.*track,edge);
float old=1.-smoothstep(-14.,9.,crest);
float toe=smoothstep(135.,755.,-P.z+104.*rock+49.*s);
float fringe=1.-smoothstep(1.,21.+42.*track,edge);
float trail=track*(1.-smoothstep(24.,158.+93.*track,edge));
float chalk=(1.-smoothstep(1.,5.,abs(crest+6.)))*(.09+.71*track);
float seam=smoothstep(.04,.23,-.82*rock-.33*grain-.39*s);
float hold=.11+.38*track+.32*toe+.15*seam;
float film=max(fresh,old*saturate(hold+.49*fringe+.38*trail));
float stain=smoothstep(-.014,.22,-.48*rock-.6*s-.47*grain+.02*track);
return float4(fresh,film,stain*lerp(.34,1.-.31*toe,old),chalk);
""" if runoff else """
float rock=Rock.g-.5;
float s=Seep.r-.5;
float grain=Stone.r-.5;
float track=smoothstep(-.08,.17,-s+.24*rock-.12*grain);
float pores=24.*s+14.*rock+6.*grain;
float crest=P.z-125.+pores;
float edge=P.z-Level+pores*.61;
float fresh=1.-smoothstep(0.,5.+12.*track,edge);
float old=1.-smoothstep(-23.,13.,crest);
float chalk=(1.-smoothstep(.55,4.1,abs(crest-1.4)))*(.10+.73*track);
float retention=saturate(.17+.5*track+.46*rock-.24*grain);
float film=max(fresh,old*retention*(.46+.38*(1.-smoothstep(0.,155.,edge))));
float wash=smoothstep(25.,205.,-P.z+53.*s);
float stain=smoothstep(-.003,.23,-.5*rock-.63*s-.49*grain+.038*track);
stain*=.95-.24*wash;
return float4(fresh,film,stain*(.36+.64*old),chalk);
""", -848, -320, 4, P=p, Level=level, Rock=macro, Seep=seep, Stone=grain)
    color = g.code("Weathered limestone and algae", """
float value=clamp(1.08+.76*(Stone.g-.5)+.86*(Rock.r-.5)+.47*(Seep.g-.5),.6,1.49);
// Break up the pale strip baked into the coping at 127 to 131 cm.
float cap=1.-smoothstep(5.,30.,abs(P.z-127.));
float3 rim=lerp(float3(.106,.123,.088),float3(.199,.209,.167),
                smoothstep(116.,138.,P.z+29.*(Seep.g-.5)+16.*(Rock.g-.5)));
float3 body=lerp(Dye.rgb,rim,.82*cap)*float3(1.16,1.13,1.11)*value;
float3 algae=lerp(float3(.41,.56,.34),float3(.72,.77,.52),saturate(.5+2.1*(Rock.g-.5)));
float3 face=body*lerp(float3(1.,1.,1.),algae,Wet.z)+float3(.049,.044,.035)*Wet.w;
return face*lerp(float3(1.,1.,1.),float3(.48,.57,.62),Wet.y);
""", -475, -450, P=p, Dye=t, Stone=grain, Rock=macro, Seep=seep, Wet=state)
    g.output(color, "BASE_COLOR")
    g.output(g.code("Cool shade", "return C.rgb*float3(.068,.078,.089);",
                    -230, -156, C=color), "EMISSIVE_COLOR")
    g.output(g.code("Capillary film", """
return clamp(.76+.13*(R-.5)+.054*Wet.z-.31*Wet.y-.13*Wet.x,.27,.91);
""", -384, 130, 1, R=(grain, "A"), Wet=state), "ROUGHNESS")
    g.output(g.code("Flooded pores", "return normalize(float3(N.xy*(1.-.4*Wet.y),N.z));",
                    -388, 431, N=normal, Wet=state), "NORMAL")
    g.scalar(.32, "SPECULAR", 628)


def install(apply, *, runoff=False):
    name = "M_ShenqingStone" if runoff else "M_ShuihenStone"
    mat = finish(name, lambda: stone(runoff=runoff), apply, destination="/Game/Shuihen")
    nodes = g.mel.get_material_expressions(mat)
    params = [m for m in nodes if isinstance(m, u.MaterialExpressionScalarParameter)]
    assert len(params) == 1 and str(params[0].get_editor_property("parameter_name")) == "Waterline"
    assert params[0].get_editor_property("default_value") == 125.
    textures = [m.get_editor_property("texture").get_name() for m in nodes
                if isinstance(m, u.MaterialExpressionTextureSample)]
    assert sorted(textures) == ["T_Limestone_C"] * 3 + ["T_Limestone_N"]
    assert sum(isinstance(m, u.MaterialExpressionCustom) for m in nodes) == 8
    u.log(f"JC_SHUIHEN_ASSET apply={int(apply)} textures=4 waterline=125")


if __name__ == "__main__":
    args = u.SystemLibrary.get_command_line().lower().split()
    if "-jincishenqingapply" in args or "-jincishenqingcheck" in args:
        install("-jincishenqingapply" in args, runoff=True)
        u.log("JC_SHENQING_ASSET stone=M_ShenqingStone")
    else:
        install("-jincishuihenapply" in args)

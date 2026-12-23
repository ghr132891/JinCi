"""Local-space silk for the instanced lanterns on the temple approach."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0,str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import surface_materials as g

g.M = '/Game/Dengsha'
path = g.M+'/M_DengshaSilk'
apply = '-jincidengshaapply' in u.SystemLibrary.get_command_line().lower().split()

# SM_Shades contains six 20-rib lanterns. The offsets and pleat phases match
# detail_lantern.fittings after subtracting its pivot. Keep the footprint
# continuous across the angle seam and fade out subpixel weave before ribs.
cloth = """
float y=abs(P.y);
float axis=y<800.?564.:(y<1280.?1042.:1520.);
float shift=P.y<0.?(y<800.?-.12942:(y<1280.?.17903:.10302)):
                    (y<800.?-.017:(y<1280.?.08519:-.04548));
float2 v=float2(P.x,P.y-sign(P.y)*axis);
float a=atan2(v.y,v.x)-shift;
float h=abs(P.z)/39.;
float dx=max(length(ddx(P)),length(ddy(P)));
float arc=dx/max(length(v),16.);
float rib=(1.-smoothstep(.065,.17,arc))*cos(a*20.);
float thread=(1.-smoothstep(.28,1.4,dx))*sin(P.z*3.2)*sin(a*109.);
float body=.87-.21*rib-.09*rib*rib+.055*thread;
float seam=smoothstep(.715,.81,h);
float gold=saturate(1.-abs(h-.697)/(.024+dx*.009))*(1.-smoothstep(1.,6.,dx));
float3 dye=lerp(float3(.61,.047,.011),float3(.245,.009,.004),saturate(h*h+.35*seam));
return float4(lerp(dye*body,float3(.61,.235,.042),gold*.76),saturate(1.-h*h)*(1.-seam));
"""
glow = """
float facing=saturate(abs(dot(N,Eye)));
float core=C.a*(.19+.81*facing*facing);
return C.rgb*float3(1.16,2.34,1.26)*core;
"""
for src in ('/Game/Guihuan/SM_GuihuanLights','/Game/Detail/Geometry/SM_Shades'):
    mesh = u.load_asset(src)
    slots = mesh.static_materials
    assert len(slots)==6 and str(slots[2].material_slot_name)=='Silk'
    assert slots[2].material_interface.get_name()=='M_Silk'
fresh = not g.al.does_asset_exist(path)
if fresh:
    assert apply, path
    g.start('DengshaSilk')
    g.mat.set_editor_property('two_sided',False)
    g.mat.set_editor_property('used_with_instanced_static_meshes',True)
    vertex = g.node('PreSkinnedPosition',-1720,-200)
    local = g.node('VertexInterpolator',-1430,-200)
    g.wire(vertex,local,'')
    fabric = g.code('Pleated silk and hem',cloth,-1090,-220,4,P=local)
    rgb = g.node('ComponentMask',-630,-310,r=True,g=True,b=True,a=False)
    g.wire(fabric,rgb,'')
    g.output(rgb,'BASE_COLOR')
    eye = g.node('CameraVectorWS',-1100,160)
    face = g.node('PixelNormalWS',-1100,380)
    g.output(g.code('Light through the shade',glow,-630,120,C=fabric,N=face,Eye=eye),'EMISSIVE_COLOR')
    g.scalar(.68,'ROUGHNESS',320)
    g.scalar(.17,'SPECULAR',500)
    g.finish()
mat = u.load_asset(path)
assert mat.get_editor_property('used_with_instanced_static_meshes')
nodes = g.mel.get_material_expressions(mat)
assert sorted(n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom))==sorted([cloth,glow])
assert sum(isinstance(n,u.MaterialExpressionVertexInterpolator) for n in nodes)==1
u.log(f'JC_DENGSHA_ASSET fresh={int(fresh)} material={mat.get_name()} nodes={len(nodes)}')

"""Build the north court single-pass mineral, glaze and oxidized copper finish."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g
from mesh_io import import_mesh

folder='/Game/Tongqin'
g.M=folder
apply='-jincitongqinapply' in u.SystemLibrary.get_command_line().lower().split()
src=root/'Saved/Tongqin/mesh'
material_path=folder+'/M_Tongqin'
mesh_path=folder+'/SM_Tongqin'

wear="""
float3 layer=float3(1.-step(.30,Mask),step(.69,Mask),0.);
float exposure=saturate(5.*(Mask-.39*(1.-layer.x+layer.y)));
float pocket=1.-exposure;
float age=saturate(.34+(.52-Cloud.r)*3.7+(.51-Fine.g)*2.4+.51*pocket);
return float3(layer.xy,age);
"""
finish="""
float stone=State.x;
float metal=State.y;
float enamel=1.-stone-metal;
float stain=State.z;
float polished=1.-smoothstep(.31,.76,stain);
float fleck=saturate((Fine.r-.48)*4.2+.42);
float3 limestone=Pigment*(.62+.65*Fine.rgb+.52*(Cloud.r-.5));
limestone*=lerp(float3(1.,1.,1.),float3(.59,.64,.46),stain*.69);
float3 jade=Pigment*(.71+.38*Fine.g+.31*Cloud.r)*float3(.67,.79,.86);
jade=lerp(jade,jade*float3(.42,.57,.51),stain*.82);
float3 copper=Pigment*(.66+.6*Fine.r+.21*polished)*float3(.94,1.,1.12);
float verdigris=smoothstep(.51,.82,stain+.13*(.5-fleck));
copper=lerp(copper,float3(.025,.105,.078)*(.55+.68*fleck),verdigris*.93);
return saturate(limestone*stone+jade*enamel+copper*metal);
"""
if not g.al.does_asset_exist(material_path):
    assert apply
    g.start('Tongqin')
    g.mat.set_editor_property('used_with_instanced_static_meshes',True)
    g.mat.set_editor_property('two_sided',False)
    pos=g.node('WorldPosition',-2750,0)
    tint=g.node('VertexColor',-1750,-735)
    uv=g.code('Cast pores in centimetres','return (P.xy+float2(.39,.78)*P.z)/46.;',-2260,-340,2,P=pos)
    macro=g.code('Continuous weather across joints',
                 'return float2(.87*P.x-.49*P.y,.49*P.x+.87*P.y)/148.;',-2260,200,2,P=pos)
    fine=g.sample('Limestone_C',-1760,-350,uv)
    broad=g.sample('Limestone_C',-1760,130,macro)
    normal=g.sample('Limestone_N',-1760,740,uv)
    state=g.code('Metal oxide in protected edges',wear,-1220,-245,
                 Mask=(tint,'A'),Cloud=broad,Fine=fine)
    base=g.code('Blue glaze, worn brass and limestone',finish,-640,-540,
                Pigment=tint,State=state,Fine=fine,Cloud=broad)
    g.output(base,'BASE_COLOR')
    g.output(g.code('Porous stone and worn glaze',
                    'return clamp(.31+.32*S.x-.04*S.y+.31*S.z+.35*(.5-F.g),.22,.94);',
                    -675,20,1,S=state,F=fine),'ROUGHNESS')
    g.output(g.code('Bare copper highlights','return S.y*(.66-.58*smoothstep(.46,.8,S.z));',
                    -660,315,1,S=state),'METALLIC')
    g.output(g.code('Mineral grain','return normalize(float3(N.xy*(.17+.34*S.x+.17*S.z),1.));',
                    -690,677,N=normal,S=state),'NORMAL')
    g.finish()
mat=u.load_asset(material_path)
assert mat and mat.get_editor_property('used_with_instanced_static_meshes')
assert not mat.get_editor_property('two_sided')
codes=[n.get_editor_property('code') for n in g.mel.get_material_expressions(mat) if isinstance(n,u.MaterialExpressionCustom)]
assert wear in codes and finish in codes
ed=u.get_default_object(u.StaticMeshEditorSubsystem)
levels=[(1.,1.),(.47,.098),(.18,.048)]
fresh=not g.al.does_asset_exist(mesh_path)
if fresh:
    assert apply
    mesh=import_mesh(src/'SM_Tongqin.fbx',folder,False)
    mesh.set_material(0,mat)
    cfg=u.StaticMeshReductionOptions()
    cfg.set_editor_property('auto_compute_lod_screen_size',False)
    rows=[]
    for ratio,size in levels:
        row=u.StaticMeshReductionSettings()
        row.set_editor_property('percent_triangles',ratio)
        row.set_editor_property('screen_size',size)
        rows.append(row)
    cfg.set_editor_property('reduction_settings',rows)
    ed.set_lods(mesh,cfg)
else:
    mesh=u.load_asset(mesh_path)
assert len(mesh.static_materials)==1 and mesh.get_material(0)==mat
box=mesh.get_bounding_box()
assert (box.min-u.Vector(-34.4,-47.8,-.7)).length()<.05
assert (box.max-u.Vector(34.4,47.8,4.41)).length()<.05
sizes=ed.get_lod_screen_sizes(mesh)
counts=[mesh.get_num_triangles(i) for i in range(len(sizes))]
u.log(f'JC_TONGQIN_ASSET triangles={counts} screens={list(sizes)}')
assert len(sizes)==3 and counts[0]==2088 and counts[0]>counts[1]>counts[2]>200
for i,(_,size) in enumerate(levels):
    assert abs(sizes[i]-size)<.002 and mesh.get_num_sections(i)==1
agg=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
for kind in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
    assert not agg.get_editor_property(kind)
if fresh:
    assert g.al.save_loaded_asset(mesh,False)
u.log('JC_TONGQIN_READY sections=1 levels=3 collision=0')

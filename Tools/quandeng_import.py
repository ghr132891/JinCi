"""Create isolated outdoor lamp assets and validate their LODs, materials and shadow mesh."""
from pathlib import Path
import sys
import unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import import_mesh
import surface_materials as g

folder='/Game/Quandeng'
g.M=folder
apply='-jinciquandengapply' in u.SystemLibrary.get_command_line().lower().split()
source=root/'Saved/Quandeng'
# Commandlets do not instantiate editor subsystems. These LOD operations use only the mesh.
ed=u.get_default_object(u.StaticMeshEditorSubsystem)

stone="""
float3 local=P.xyz;
float pits=saturate(.38+(.53-Fine.r)*3.6+(.51-Cloud.g)*2.8);
float foot=1.-smoothstep(3602.,3629.,local.z);
float seam=1.-smoothstep(.0,.062,abs(frac(.0072*local.x+.011*local.y+.41*Cloud.g)-.65));
float damp=saturate(.74*foot+.35*seam*foot+.29*pits);
float3 base=Tint.rgb*(1.18+.74*(Fine.rgb-.53)+.82*(Cloud.g-.53)-.28*pits);
return lerp(base,float3(.047,.064,.029)*(.56+.78*Fine.g),damp*smoothstep(.18,.78,pits)*.83);
"""
bronze="""
float dry=saturate(.51+(.53-Fine.r)*4.+(.48-Cloud.r)*2.3);
float pitted=smoothstep(.57,.81,dry);
float3 base=Tint.rgb*(1.16+.89*(Fine.r-.51)-.23*dry);
return lerp(base,float3(.028,.127,.104)*(.57+.76*Fine.g),pitted*.66);
"""
paper="""
float2 d=UV.xy*2.-1.;
float2 edge=1.-smoothstep(.55,1.01,abs(d));
float frame=.33+.67*edge.x*edge.y;
float t=Seconds*1.72+Seed*6.2831853;
float flicker=.94+.041*sin(t)+.018*sin(t*2.93)+.015*sin(t*5.34);
float2 p=d+float2(.052*sin(t*1.13),.054*cos(t*1.53)-.16);
float glow=exp(-dot(p*p,float2(3.5,1.53)));
float weave=sin(87.*d.x+Fine.g*2.)*(1.-smoothstep(.007,.055,fwidth(d.x)));
float fibre=.95+.38*(Fine.r-.51)+.28*(Cloud.g-.52)+.041*weave;
return (float3(.62,.29,.083)+float3(1.38,.89,.32)*glow)*frame*fibre*flicker;
"""

def finish(name,code):
    label='Quandeng'+name
    path=folder+'/M_'+label
    if not g.al.does_asset_exist(path):
        assert apply
        g.start(label)
        g.mat.set_editor_property('used_with_instanced_static_meshes',True)
        g.mat.set_editor_property('two_sided',name=='Paper')
        uv=g.node('TextureCoordinate',-2680,-340)
        grain=g.code('Surface scale','return UV.xy*1.61;',-2240,-210,2,UV=uv)
        wide=g.code('Rain and lime','return UV.xy*float2(.43,.38);',-2240,208,2,UV=uv)
        fine=g.sample('Limestone_C',-1740,-446,grain)
        cloud=g.sample('Limestone_C',-1740,-39,wide)
        if name=='Paper':
            glow=g.code('Warm paper behind the bronze lattice',code,-900,-350,UV=uv,
                        Seed=g.node('PerInstanceRandom',-1410,445),Seconds=g.node('Time',-1420,650),
                        Fine=fine,Cloud=cloud)
            g.output(glow,'EMISSIVE_COLOR')
            g.output(g.code('Unlit fibres','return float3(.38,.25,.107)*(.55+Fine.r);',-740,82,Fine=fine),'BASE_COLOR')
            g.scalar(.86,'ROUGHNESS',320)
            g.scalar(.19,'SPECULAR',485)
        else:
            alloy=name=='Bronze'
            inputs=dict(Tint=g.node('VertexColor',-1380,-706),Fine=fine,Cloud=cloud)
            if not alloy:
                inputs['P']=g.node('WorldPosition',-1500,391)
            g.output(g.code('Cast alloy' if alloy else 'Stone plinth and blue tile',code,-915,-475,**inputs),'BASE_COLOR')
            relief=g.sample('Limestone_N',-1660,825,grain)
            g.output(g.code('Pores','return normalize(float3(N.xy*Depth,1.));',-680,740,
                            N=relief,Depth=g.node('Constant',-1280,966,r=.18 if alloy else .49)),'NORMAL')
            g.output(g.code('Patchy oxidation','return saturate(Base+(.55-Fine.g)*.83+(.52-Cloud.r)*.65);',
                            -780,140,1,Base=g.node('Constant',-1180,180,r=.39 if alloy else .72),
                            Fine=fine,Cloud=cloud),'ROUGHNESS')
            g.scalar(.61 if alloy else 0.,'METALLIC',486)
        g.finish()
    mat=u.load_asset(path)
    assert mat and mat.get_editor_property('used_with_instanced_static_meshes')
    assert any(isinstance(n,u.MaterialExpressionCustom) and n.get_editor_property('code')==code
               for n in g.mel.get_material_expressions(mat)),name
    return mat

materials={name:finish(name,src) for name,src in [('Stone',stone),('Bronze',bronze),('Paper',paper)]}
levels=[(1.,1.),(.36,.33),(.135,.137),(.052,.056)]
for name in ('SM_Quandeng','SM_QuandengShade'):
    path=folder+'/'+name
    fresh=not g.al.does_asset_exist(path)
    shadow=name.endswith('Shade')
    if fresh:
        assert apply
        mesh=import_mesh(source/(name+'.fbx'),folder,False)
        for i,slot in enumerate(mesh.static_materials):
            mesh.set_material(i,materials[str(slot.material_slot_name)])
        if not shadow:
            cfg=u.StaticMeshReductionOptions()
            cfg.set_editor_property('auto_compute_lod_screen_size',False)
            rows=[]
            for ratio,threshold in levels:
                row=u.StaticMeshReductionSettings()
                row.set_editor_property('percent_triangles',ratio)
                row.set_editor_property('screen_size',threshold)
                rows.append(row)
            cfg.set_editor_property('reduction_settings',rows)
            ed.set_lods(mesh,cfg)
        assert g.al.save_loaded_asset(mesh,False)
    else:
        mesh=u.load_asset(path)
    slots=[str(slot.material_slot_name) for slot in mesh.static_materials]
    assert sorted(slots)==(['Stone'] if shadow else ['Bronze','Paper','Stone'])
    for i,slot in enumerate(slots):
        assert mesh.get_material(i)==materials[slot]
    sizes=ed.get_lod_screen_sizes(mesh)
    counts=[mesh.get_num_triangles(i) for i in range(len(sizes))]
    u.log(f'JC_QUANDENG_ASSET mesh={name} triangles={counts} screens={list(sizes)}')
    if shadow:
        assert counts==[88],counts
    else:
        assert len(sizes)==4 and counts[0]==14792 and counts[0]>counts[1]>counts[2]>counts[3]>400
        for i,(_,limit) in enumerate(levels):
            assert abs(sizes[i]-limit)<.003 and mesh.get_num_sections(i)==3

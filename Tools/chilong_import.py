"""Classic FBX import under -JinCiDetail. Only -JinCiChiLongApply creates assets."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import sculpture_manifest,check_sculpture
import surface_materials as graph
from surface_materials import node,code,sample,output,scalar

assert graph.detail
create='-jincichilongapply' in u.SystemLibrary.get_command_line().lower()
src=root/'Saved/ChiLong/mesh'
folder=graph.M='/Game/ChiLong'
names=['ChiLong%02d'%i for i in range(1,9)]
lib=u.EditorAssetLibrary
info=sculpture_manifest(src,folder,names,create)
fresh={n for n in names if not lib.does_asset_exist(folder+'/SM_'+n)}


def wood(carved):
    # A wash of bleached ash on the high cuts. The pupil, throat and
    # dark joints retain their original dye. Cross-grain follows the UVs.
    paint=node('VertexColor',-1560,-469)
    pos=node('LocalPosition',-1520,436)
    uv=code('Chisel scale' if carved else 'Long grain',
            'return UV*float2(.72,.32);' if carved else 'return UV*float2(.283,.085);',
            -1680,-92,2,UV=node('TextureCoordinate',-1940,-90))
    kind='Timber' if carved else 'Lacquer'
    tex=sample(kind+'_C',-1370,-128,uv)
    normal=sample(kind+'_N',-1380,626,uv)
    fade=code('Rain, fine checks and chalk',"""
float3 q=P.xyz*float3(.067,.067,.023);
float cut=sin(q.z*2.4+cos(q.y*2.3))*sin(q.x*2.9+.74*cos(q.y));
float cloud=cos(q.y+.36*sin(q.z))*sin(q.x+.26*cos(q.y+q.z))*.38+.22*cut;
float3 s=float3(q.xy*14.64,q.z*2.3);
float AA=1.-smoothstep(.34,2.1,length(fwidth(P)));
float chip=.36*dot(sin(s.yzx+s.xyz),cos(s.zxy*1.31+s.yzx));
float grain=sin(14.1*q.y+7.3*q.x+.37*sin(q.z*11.3)+.28*sin(q.y*12.+q.z*7.));
return float3(cloud,chip*AA,pow(saturate(grain),19.)*AA);
""",-979,321,P=pos)
    if carved:
        dye="""
float keep=smoothstep(.054,.32,Dye.r);
float3 shade=Dye.rgb*float3(.971,1.127,1.26);
float light=dot(shade,float3(.48,.41,.11));
float3 ash=light*float3(1.25,1.057,.84);
shade=lerp(shade,ash,keep*saturate(.60+.34*M.x+.21*M.y));
float worn=smoothstep(.22,.72,M.x+.48*M.y);
float3 p=W.xyz;
float3 w=p*.433+.54*sin(p.zxy*.222)+.37*sin(p.yzx*1.122);
float grime=dot(sin(w.yzx*1.79+w),cos(w.zxy*.91-w.yzx))*.334;
float grit=dot(sin(w*9.38+.51*w.yzx),cos(w.zxy*10.33+w))*.334;
float AA=1.-smoothstep(.51,2.21,length(fwidth(p)));
float moss=smoothstep(.16,.645,(grime+.54*M.x+.36*grit)*AA);
float stain=smoothstep(.11,.76,(-grime+.82*grit-.47*M.x)*AA);
float pits=smoothstep(.34,.61,grit+.25*grime)*AA;
shade=lerp(shade,shade.g*float3(.52,.53,.321),.83*moss);
shade+=keep*stain*float3(.068,.072,.064);
shade*=1.-.72*pits-.187*worn+.15*grime;
return shade*clamp(.66+.69*T.r+.28*M.x+.42*M.y-.28*M.z,.41,1.59);
"""
    else:
        dye="""
float wear=smoothstep(.34,.72,M.x+.49*M.y+.19*M.z);
float3 clean=Dye.rgb*float3(.953,1.19,1.33);
float3 old=lerp(clean,float3(.36,.192,.088),wear*.71);
float3 w=W.xyz*float3(1.16,1.16,.376);
float pitting=dot(sin(w*2.7+w.yzx),cos(w.zxy*1.61+w))*.334;
float split=pow(.5+.5*sin(.527*w.x+.71*w.y+.37*sin(w.z*.19)+.19*sin(w.z*.72)),121.);
float fine=1.-smoothstep(.63,2.57,length(fwidth(W.xyz)));
old*=1.-fine*(.59*split+.43*smoothstep(.27,.66,pitting+.23*M.x));
return old*clamp(.397+1.26*T.r+.38*M.x+.51*M.y-.44*M.z,.26,1.47);
"""
    base=code('Wood ash' if carved else 'Faded vermilion',dye,-653,-368,T=tex,Dye=paint,M=fade,W=pos)
    output(base,'BASE_COLOR')
    output(code('Cut fibres','return normalize(float3(N.xy*.68,1.));',-566,573,N=normal),'NORMAL')
    output(code('Porosity','return clamp(F+.115*M.x+.16*M.y+.09*M.z,.38,.85);'.replace('F+',('.65+' if carved else '.51+')),
                -487,61,1,M=fade),'ROUGHNESS')
    output(code('Reflected floor light','return C*.083;' if carved else 'return C*.052;',-314,-672,C=base),'EMISSIVE_COLOR')
    scalar(.28 if carved else .345,'SPECULAR',282)


def asset(slot):
    name='ChiLong'+slot
    path=folder+'/M_'+name
    if not lib.does_asset_exist(path):
        assert create
        graph.start(name)
        graph.mat.set_editor_property('two_sided',False)
        if slot=='Stone':
            uv=code('Quarry','return UV*.351;',-1320,-85,2,UV=node('TextureCoordinate',-1620,-85))
            output(sample('Limestone_N',-692,328,uv),'NORMAL')
            output(code('Stone and mortar',"""
float lower=smoothstep(0.,28.,P.z+sin(.14*P.x)*4.);
return Dye.rgb*T.rgb*float3(1.13,1.16,1.18)*(.71+.29*lower);
""",-505,-264,T=sample('Limestone_C',-901,-122,uv),Dye=node('VertexColor',-913,-482),P=node('LocalPosition',-906,130)),'BASE_COLOR')
            scalar(.73,'ROUGHNESS',75)
        else:
            wood(slot=='Carving')
        graph.finish()
    material=lib.load_asset(path)
    assert isinstance(material,u.Material) and not material.get_editor_property('two_sided')
    return material


mats={key:asset(key) for key in ('Stone','Cinnabar','Carving')}
check_sculpture(src,folder,names,mats,info,create,'JC_CHILONG')
# The FBX commandlet does not initialise editor subsystems. These mesh
# operations take all of their state from the provided asset and options.
sub=u.get_editor_subsystem(u.StaticMeshEditorSubsystem) or u.get_default_object(u.StaticMeshEditorSubsystem)
ratios=[(1.,1.),(.42,.48),(.105,.176)]
totals=[0]*3
for name in names:
    m=lib.load_asset(folder+'/SM_'+name)
    if name in fresh:
        cfg=u.StaticMeshReductionOptions()
        cfg.set_editor_property('auto_compute_lod_screen_size',False)
        rows=[]
        for ratio,threshold in ratios:
            row=u.StaticMeshReductionSettings()
            row.set_editor_property('percent_triangles',ratio)
            row.set_editor_property('screen_size',threshold)
            rows.append(row)
        cfg.set_editor_property('reduction_settings',rows)
        sub.set_lods(m,cfg)
        assert lib.save_loaded_asset(m,False)
    sizes=sub.get_lod_screen_sizes(m)
    counts=[m.get_num_triangles(i) for i in range(len(sizes))]
    u.log('JC_DRAGON_LOD '+name+' '+str(counts)+' '+str(list(sizes)))
    assert len(sizes)==3 and counts[0]>counts[1]>counts[2]>1000
    for i,(_,threshold) in enumerate(ratios):
        assert abs(sizes[i]-threshold)<.003 and m.get_num_sections(i)==3
        totals[i]+=counts[i]
u.log('JC_CHILONG_OK apply=%d totals=%s'%(create,totals))

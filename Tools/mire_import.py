"""Build /Game/Mire, /Game/Abyss (-JinCiAbyss), /Game/Deep (-JinCiDeep), /Game/Futan (-JinCiFutan) or /Game/Chenyuan (-JinCiChenyuan) once, then verify in a fresh process.
Requires classic FBX + -JinCiImportGrotto. Add -JinCiMireApply for creation.
"""
import json
from pathlib import Path
import sys
import unreal as u

flags=u.SystemLibrary.get_command_line().lower()
assert '-jinciimportgrotto' in flags
apply='-jincimireapply' in flags
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as graph
abyss='-jinciabyss' in flags
deep='-jincideep' in flags
chenyuan='-jincichenyuan' in flags
futan='-jincifutan' in flags
assert sum((deep,abyss,chenyuan,futan))<=1
edition='Futan' if futan else 'Chenyuan' if chenyuan else 'Deep' if deep else 'Abyss' if abyss else 'Mire'
key='SK_'+edition
folder=graph.M='/Game/'+edition
src=root/'Saved'/edition
lib=u.EditorAssetLibrary
node,code,output=graph.node,graph.code,graph.output


def props(obj,**values):
    for k,v in values.items():
        obj.set_editor_property(k,v)
    return obj


def finish(label):
    path=folder+'/M_'+label
    skinned=label not in ('MireWater','AbyssWater','AbyssBed')
    if lib.does_asset_exist(path):
        mat=lib.load_asset(path)
        assert mat.get_editor_property('used_with_skeletal_mesh')==skinned
        return mat
    assert apply,path
    graph.start(label)
    mat=props(graph.mat,two_sided=False,used_with_skeletal_mesh=skinned)
    if label=='AbyssBed':
        from abyss_materials import bed
        bed()
    elif label in ('MireWater','AbyssWater'):
        pool(mat)
    else:
        dye=node('VertexColor',-1630,-370)
        if label in ('SealTrace','AbyssTrace','DeepTrace','ChenyuanTrace','FutanTrace'):
            props(mat,shading_model=u.MaterialShadingModel.MSM_UNLIT)
            output(code('Cistern inlay','return Dye.rgb*2.38;',-420,-240,Dye=dye),'EMISSIVE_COLOR')
        else:
            surface(dye,label in ('DrownedBronze','AbyssBronze','DeepBronze','ChenyuanBronze','FutanBronze'))
    graph.finish()
    return mat


def surface(dye,bronze):
    # Carry pre-skinning positions through the vertex shader. A single UV
    # projection streaks over elbows, fleshy folds and the sides of the nose.
    rest=node('PreSkinnedPosition',-2000,76)
    position=node('VertexInterpolator',-1690,72)
    graph.wire(rest,position,'VS')
    n=node('PixelNormalWS',-1360,470)
    eye=node('CameraVectorWS',-1360,771)
    grain=code('Dapple and pore masks',"""
float3 p=P.xyz;
float3 q=p*float3(.096,.136,.154);
q+=.37*cos(q.yzx*1.21+sin(q.zxy));
float islands=.334*dot(sin(q*2.74+q.zxy),cos(q.yzx*1.8+q));
float AA=1.-smoothstep(.68,3.65,length(fwidth(p)));
float3 v=p*2.62+.41*sin(q.zxy*2.94);
float veins=.334*dot(sin(v+v.yzx),cos(v.zxy*1.13+v.yzx));
float flecks=.334*dot(sin(q.yzx*6.21),cos(q.zxy*4.7+q));
return float3(islands*1.41,(smoothstep(.264,.622,veins)-.12)*AA,flecks*AA);
""",-1230,38,P=position)
    if futan:
        from futan_materials import enamel
        return enamel(dye,grain,n,eye,bronze,position)
    if deep or chenyuan:
        from deep_materials import enamel
        return enamel(dye,grain,n,eye,bronze,position,chenyuan=chenyuan)
    if abyss:
        from abyss_materials import enamel
        return enamel(dye,grain,n,eye,bronze)
    if bronze:
        source="""
float verdigris=smoothstep(.38,.91,M.x+.35*M.z);
float worn=smoothstep(.42,.95,-M.x+.6*M.y);
float3 tint=Dye.rgb*(1.12+.32*M.x+.31*M.z-.41*M.y);
tint=lerp(tint,float3(.099,.23,.163),.39*verdigris);
return lerp(tint,float3(.345,.192,.068),.37*worn);
"""
        rough='return clamp(.44+.11*M.x-.07*M.z+.17*M.y,.27,.62);'
    else:
        source="""
float islands=smoothstep(.27,.89,M.x+.18*M.z);
float3 tint=Dye.rgb*float3(1.16,1.06,.985)*(1.13+.27*M.x-.33*M.y+.196*M.z);
float alive=smoothstep(.006,.046,max(Dye.r,max(Dye.g,Dye.b)));
tint=lerp(tint,float3(.126,.072,.040),alive*.24*islands);
return tint*(1.+.19*smoothstep(.26,.81,M.z));
"""
        rough='return clamp(.293+.056*M.x+.101*M.y+.039*M.z,.194,.44);'
    rgb=code('Copper salts' if bronze else 'Olive and umber islands',source,-719,-376,Dye=dye,M=grain)
    output(rgb,'BASE_COLOR')
    output(code('Wet creases',rough,-401,-40,1,M=grain),'ROUGHNESS')
    graph.scalar(.56 if bronze else .024,'METALLIC',167)
    graph.scalar(.48 if bronze else .55,'SPECULAR',312)
    edge=code('Scattered light and reflected vault',"""
float rim=pow(1.-saturate(dot(N,Eye)),3.);
float3 ray=reflect(-Eye,N);
float soft=pow(saturate(dot(ray,normalize(float3(.22,-.53,.81)))),13.);
float fleck=.83+.22*M.x-.51*M.y+.42*M.z;
return C*AMBIENT+float3(.053,.076,.092)*rim*fleck+
       float3(.074,.084,.089)*soft*fleck;
""".replace('AMBIENT','.30' if bronze else '.224'),-492,673,M=grain,N=n,Eye=eye,C=rgb)
    output(edge,'EMISSIVE_COLOR')


def pool(mat):
    # The depth fade reveals the stroke just below the surface, then becomes
    # opaque at the bed so the submerged floor markings do not read as usable.
    props(mat,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,shading_model=u.MaterialShadingModel.MSM_UNLIT)
    p=node('WorldPosition',-1990,141)
    time=node('Time',-1970,528)
    eye=node('CameraVectorWS',-1220,-509)
    depth=node('DepthFade',-1250,-150,fade_distance_default=126.,opacity_default=1.)
    a=code('Shallow current','return P.xy/620.+T*float2(.021,-.046);',-1670,140,2,P=p,T=time)
    b=code('Counter-current','return P.yx/351.+T*float2(-.024,.031);',-1660,497,2,P=p,T=time)
    wave=code('Capillary ripples','return normalize(float3(.52*A.xy+.27*B.yx,1.));',-916,236,
              A=graph.sample('Spring_N',-1290,148,a),B=graph.sample('Spring_N',-1290,529,b))
    if abyss:
        from abyss_materials import current
        return current(wave,depth,eye)
    glow=code('Cavern glints',"""
float3 R=reflect(-Eye,W);
float rim=pow(1.-saturate(dot(Eye,W)),3.);
float light=pow(saturate(dot(R,normalize(float3(-.21,-.56,.84)))),27.);
float glint=smoothstep(.034,.108,abs(W.y+.51*W.x));
float contact=1.-smoothstep(.0,.092,D);
return float3(.012,.053,.058)*(.62+1.49*W.x+.47*(1.-D))
      +float3(.18,.36,.42)*(rim*.38+glint*.23+contact*.33+light*(.20+1.36*glint));
""",-534,-360,D=depth,W=wave,Eye=eye)
    output(glow,'EMISSIVE_COLOR')
    output(code('Depth-dependent visibility',"""
float crest=smoothstep(.046,.13,abs(W.x-W.y));
return saturate(.095+.87*smoothstep(.13,.9,D)+.27*crest+.31*(1.-smoothstep(0.,.096,D)));
""",-385,117,1,W=wave,D=depth),'OPACITY')


def load():
    info=json.loads((src/'rig.json').read_text()) if (src/'rig.json').exists() else None
    path=folder+'/'+key
    fresh=not lib.does_asset_exist(path)
    if fresh:
        assert apply and info and (src/(key+'.fbx')).is_file()
        assert not lib.does_asset_exist(path+'_Skeleton')
    labels=tuple(edition+s for s in ('Hide','Bronze','Trace')) if (abyss or deep or chenyuan or futan) else ('MireHide','DrownedBronze','SealTrace')
    mats=dict(zip(('Lacquer','Carving','Radiance'),map(finish,labels)))
    if chenyuan or futan:
        water=lib.load_asset('/Game/Tarn/M_TarnWater' if '-jincioldhanguang' in flags
                             else '/Game/Hanguang/M_HanguangWater')
    else:
        water=lib.load_asset('/Game/Abyss/M_AbyssWater') if deep else finish(edition+'Water')
    if abyss:
        finish('AbyssBed')
    assert water.get_editor_property('blend_mode')==u.BlendMode.BLEND_TRANSLUCENT
    if fresh:
        ui=props(u.FbxImportUI(),import_mesh=True,import_as_skeletal=True,import_materials=False,
                 import_textures=False,import_animations=False,create_physics_asset=False,
                 automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH)
        props(ui.skeletal_mesh_import_data,import_morph_targets=False,
              vertex_color_import_option=u.VertexColorImportOption.REPLACE,
              normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
        task=props(u.AssetImportTask(),filename=str(src/(key+'.fbx')),destination_path=folder,
                   options=ui,automated=True,replace_existing=False,save=False)
        u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        mesh=next(a for a in task.get_objects() if isinstance(a,u.SkeletalMesh))
    else:
        mesh=lib.load_asset(path)
    assert mesh.get_path_name()==path+'.'+key
    skel=mesh.get_editor_property('skeleton')
    assert skel.get_path_name()==path+'_Skeleton.'+key+'_Skeleton'
    assert not mesh.get_editor_property('physics_asset')
    slots=list(mesh.get_editor_property('materials'))
    assert len(slots)==3 and {str(x.material_slot_name) for x in slots}==set(mats)
    if fresh:
        for x in slots:
            x.set_editor_property('material_interface',mats[str(x.material_slot_name)])
        mesh.set_editor_property('materials',slots)
    for x in mesh.get_editor_property('materials'):
        assert x.material_interface==mats[str(x.material_slot_name)]
    ref=skel.get_reference_pose()
    names=[str(n) for n in ref.get_bone_names()]
    assert len(names)==25 and names[0]=='Root',names
    comp=u.SkeletalMeshComponent()
    comp.set_skeletal_mesh_asset(mesh)
    if info:
        assert set(names)==set(info['bones'])
        for name,(parent,pos) in info['bones'].items():
            t=ref.get_bone_pose(name,u.AnimPoseSpaces.WORLD)
            assert (t.translation-u.Vector(*pos)).length()<.025,(name,t,pos)
            assert str(comp.get_parent_bone(name))==str(parent),name
    if fresh:
        assert lib.save_loaded_asset(skel,False) and lib.save_loaded_asset(mesh,False)
    u.log('JC_MIRE_VERIFY name='+mesh.get_name()+' bones=25 slots=3 collision=0 water='+water.get_name())


load()

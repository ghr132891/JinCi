"""Build missing Baixi tiles, then verify the saved meshes and foliage material."""
import sys
from pathlib import Path
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g
from mesh_io import import_mesh

folder='/Game/Baixi'
source=root/'Saved/Baixi'
apply='-jincibaixiapply' in u.SystemLibrary.get_command_line().lower().split()
foliage=next(getattr(u.MaterialShadingModel,k) for k in dir(u.MaterialShadingModel)
             if k.replace('_','').upper()=='MSMTWOSIDEDFOLIAGE')
tiles={'0_0':16,'0_1':17,'1_0':8,'1_1':7,'2_0':13,'2_1':10}

mask="""
float tip=saturate(1.-UV.y);
float edge=abs(UV.x-.5)+tip*.113;
float fade=smoothstep(.025,.24,max(fwidth(UV.x),fwidth(UV.y)));
return Cover+.124*fade*(.73-smoothstep(.18,.54,edge));
"""
green="""
float tip=saturate(1.-UV.y);
float height=saturate((P.z-370.)/1900.);
float sky=.82+.19*height+.14*tip;
float age=saturate(1.38*(Scale.g-.35)+.25*tip);
float3 wax=lerp(float3(.216,.286,.324),float3(.38,.372,.24),age);
float3 leaf=Dye.rgb*wax*sky*(.31+1.21*Scale.g+.29*(Scale.b-.5));
float3 twig=float3(.093,.056,.024)*(.52+.49*Scale.g);
return lerp(leaf,twig,.84*Scale.r);
"""
wind="""
float gust=sin(dot(P.xy,float2(.0024,-.0017))+P.z*.0029-Sec*1.83);
float curl=sin(dot(P.xy,float2(.012,.008))-.009*P.z+Sec*3.74);
float amp=Weight*(.47+.53*smoothstep(250.,2050.,P.z));
return amp*float3(3.3*gust+.71*curl,1.42*gust-.73*curl,.85*curl-.47*gust);
"""


def needles(coverage=mask,colour=green):
    g.mat.set_editor_property('shading_model',foliage)
    g.mat.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
    g.mat.set_editor_property('opacity_mask_clip_value',.337)
    uv=g.node('TextureCoordinate',-2080,-620)
    tint=g.node('VertexColor',-2080,-280)
    pos=g.node('WorldPosition',-2070,138)
    sec=g.node('Time',-2070,431)
    tex=u.load_asset('/Game/Baiyin/T_BaiyinScales')
    assert tex
    scales=g.node('TextureSample',-1680,-730,texture=tex,
                  sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    g.wire(uv,scales,'UVs')
    g.output(g.code('Feathering at distance',coverage,-844,-723,1,UV=uv,Cover=(scales,'A')),'OPACITY_MASK')
    col=g.code('Cool shade and new growth',colour,-1081,-345,
               UV=uv,P=pos,Dye=tint,Scale=scales)
    g.output(col,'BASE_COLOR')
    g.output(g.code('Light through scales',"""
return C*float3(.79,.97,.57)*(.84-.36*UV.y)*(1.-.92*Scale.r);
""",-485,-173,C=col,UV=uv,Scale=scales),'SUBSURFACE_COLOR')
    g.output(g.code('Sky fill in the canopy',"""
return C*float3(.18,.21,.235)*(1.-.76*Scale.r);
""",-483,144,C=col,Scale=scales),'EMISSIVE_COLOR')
    g.output(g.code('Pinned midribs and joined forks',wind,-878,499,
                    Weight=(tint,'A'),P=pos,Sec=sec),'WORLD_POSITION_OFFSET')
    g.scalar(.746,'ROUGHNESS',780)
    g.scalar(.152,'SPECULAR',905)


def material(name):
    path=folder+'/M_'+name
    fresh=not g.al.does_asset_exist(path)
    if fresh:
        assert apply,path
        g.M=folder
        g.start(name)
        if name=='BaixiTips':
            needles()
        else:
            g.scalar(.87,'ROUGHNESS',50)
        g.finish()
    mat=u.load_asset(path)
    assert mat.get_editor_property('two_sided')
    if name=='BaixiTips':
        assert mat.get_editor_property('blend_mode')==u.BlendMode.BLEND_MASKED
        assert mat.get_editor_property('shading_model')==foliage
        code=[n.get_editor_property('code') for n in g.mel.get_material_expressions(mat)
              if isinstance(n,u.MaterialExpressionCustom)]
        assert all(s in code for s in (green,wind,mask))
    else:
        assert mat.get_editor_property('blend_mode')==u.BlendMode.BLEND_OPAQUE
    return mat


def tile(key,n,shadow):
    name=('SM_BaixiShade_' if shadow else 'SM_Baixi_')+key
    path=folder+'/'+name
    fresh=not g.al.does_asset_exist(path)
    mats={'Bark':shade} if shadow else {'Bark':bark,'Spray':tips}
    if fresh:
        assert apply,path
        mesh=import_mesh(source/(name+'.fbx'),folder,False)
        for i,slot in enumerate(mesh.static_materials):
            mesh.set_material(i,mats[str(slot.material_slot_name)])
    else:
        mesh=u.load_asset(path)
    assert mesh.get_num_sections(0)==len(mats)
    for i,slot in enumerate(mesh.static_materials):
        assert mesh.get_material(i)==mats[str(slot.material_slot_name)]
    count=mesh.get_num_triangles(0)
    expected=(1874 if shadow else 7346)*n
    assert count==expected,(name,count,expected)
    agg=mesh.get_editor_property('body_setup').get_editor_property('agg_geom')
    for kind in ('sphere_elems','box_elems','sphyl_elems','convex_elems'):
        assert not agg.get_editor_property(kind)
    original=u.load_asset('/Game/Detail/Geometry/Grove/SM_Grove_Court_'+key)
    assert original.get_num_triangles(0)==3506*n
    old=original.get_bounding_box()
    new=mesh.get_bounding_box()
    delta=max(abs(getattr(getattr(old,s),a)-getattr(getattr(new,s),a))
              for s in ('min','max') for a in 'xyz')
    assert delta<265.,(name,delta)
    if fresh:
        assert g.al.save_loaded_asset(mesh,False)
    u.log(f'JC_BAIXI_ASSET {name} trees={n} triangles={count} bounds_delta={delta:.1f} fresh={int(fresh)}')


if __name__=='__main__':
    tips=material('BaixiTips')
    shade=material('BaixiShade')
    bark=u.load_asset('/Game/Detail/Materials/M_Bark')
    assert bark
    for key,n in tiles.items():
        tile(key,n,False)
        tile(key,n,True)
    u.log(f'JC_BAIXI_READY apply={int(apply)} trees={sum(tiles.values())}')

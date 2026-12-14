"""Read back the living cypresses. -JinCiDetail -JinCiQinianApply creates missing assets."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from mesh_io import check_sculpture,sculpture_manifest
import surface_materials as graph

assert graph.detail, 'Use -JinCiDetail for the cypress bark textures'
apply='-jinciqinianapply' in u.SystemLibrary.get_command_line().lower()
folder='/Game/Qinian'
src=root/'Saved/QiNian/mesh'
names=['Qinian'+x for x in ('Bole','Sprays','Earth')]
info=sculpture_manifest(src,folder,names,apply)
lib=u.EditorAssetLibrary
node,code,output,scalar=graph.node,graph.code,graph.output,graph.scalar

def finish(name):
    key='M_Qinian'+name
    path=folder+'/'+key
    if not lib.does_asset_exist(path):
        assert apply,path
        graph.mat=u.AssetToolsHelpers.get_asset_tools().create_asset(key,folder,u.Material,u.MaterialFactoryNew())
        mat=graph.mat
        mat.set_editor_property('two_sided',name=='Spray')
        pos=node('LocalPosition',-1420,445)
        paint=node('VertexColor',-1090,-33)
        if name=='Rind':
            tex=graph.sample('Bark_C',-1090,-352)
            fineuv=code('Oblique strips of outer bark','return float2(2.32*UV.x+.21*UV.y,2.1*UV.y);',
                        -1535,-548,2,UV=node('TextureCoordinate',-1860,-552))
            grain=graph.sample('Bark_C',-1100,-629,fineuv)
            output(graph.sample('Bark_N',-520,381),'NORMAL')
            base=code('Cambium, pale ridges and mottled lichen',"""
float3 p=P.xyz*.036;
float lobe=sin(p.x+.82*sin(p.z*1.4))*cos(p.y*.91+p.z*.55);
float spot=sin(dot(p,float3(2.4,-1.4,3.7))+2.16*cos(p.y*6.5-p.x));
float lichen=smoothstep(.53,.9,lobe+.18*spot+.5*(Fine.g-Fine.r))*(1.-smoothstep(170.,850.,P.z));
float3 shade=Dye.rgb*Fine.rgb*float3(1.28,1.24,1.21)*(.97+.095*lobe);
shade*=.57+.66*Peel.g;
float3 grey=dot(shade,float3(.23,.63,.14)).xxx;
shade=lerp(shade,grey,.17);
return lerp(shade,shade.g*float3(.93,1.31,.65),.67*lichen);
""",-532,-262,P=pos,Dye=paint,Fine=tex,Peel=grain)
            output(base,'BASE_COLOR')
            scalar(.77,'ROUGHNESS',84)
        elif name=='Spray':
            mat.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
            mat.set_editor_property('opacity_mask_clip_value',.32)
            twig=graph.sample('Spray',-1140,-385)
            output(twig,'OPACITY_MASK','A')
            base=code('Scale tips in dappled light',"""
float3 p=P.xyz;
float cloud=.5+.5*sin(.093*p.y+.048*p.z)*cos(.05*p.x-.039*p.y);
float fleck=sin(7.42*p.x+4.8*p.z)*cos(5.38*p.y);
float fade=1.-smoothstep(.02,.7,length(fwidth(p)));
float3 scale=lerp(float3(.79,.83,.80),Tip.rgb*float3(3.1,2.30,4.78),.78);
return Dye.rgb*scale*(.98+.28*cloud+.065*fade*fleck);
""",-673,-249,P=pos,Dye=paint,Tip=twig)
            output(base,'BASE_COLOR')
            output(code('Cool diffuse return','return Leaf.rgb*float3(.136,.164,.18);',-297,171,Leaf=base),'EMISSIVE_COLOR')
            scalar(.78,'ROUGHNESS',17)
        else:
            output(code('Twig and pebble colour',"""
float cloud=sin(P.x*.15+P.y*.21)*cos(P.z*.13+P.y*.25);
float fleck=sin(dot(P,float3(1.31,2.07,1.96)))*cos(.94*P.z+1.75*P.y);
return Dye.rgb*(.94+.08*cloud+.12*fleck*(1.-smoothstep(.17,1.,length(fwidth(P)))));
""",-540,-242,P=pos,Dye=paint),'BASE_COLOR')
            scalar(.86,'ROUGHNESS',3)
        if name in ('Twig','Spray'):
            # Identical world-space field on both sections. Dampen at the
            # woody joints. Only the crown moves, never the path or camera.
            t=node('Time',-1140,759)
            output(code('Breeze through outer sprays',"""
float2 wind=float2(.69,.42);
float phase=TimeSec*1.56+.008*P.z+dot(P.xy,float2(.017,-.014));
float gust=sin(phase)+.38*sin(phase*1.61+.022*P.y);
float w=.96*smoothstep(680.,1690.,P.z);
return float3(wind*gust,.24*cos(phase))*w;
""",-459,675,P=pos,TimeSec=t),'WORLD_POSITION_OFFSET')
        scalar(.26,'SPECULAR',286)
        assert lib.save_loaded_asset(mat,False)
    asset=lib.load_asset(path)
    assert isinstance(asset,u.Material) and asset.get_editor_property('two_sided')==(name=='Spray')
    return asset

mats={m:finish(m) for m in ('Rind','Twig','Spray','Earth')}
assert mats['Spray'].get_editor_property('blend_mode')==u.BlendMode.BLEND_MASKED
mats['Sedge']=lib.load_asset('/Game/Detail/Materials/M_Leaf')
assert mats['Sedge']
check_sculpture(src,folder,names,mats,info,apply,'JC_QINIAN')
u.log('JC_QINIAN_OK apply='+str(int(apply)))

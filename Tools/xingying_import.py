"""Use two eight-direction tree rows for the north listening court only."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import qiuying_import as autumn
import surface_materials as g

apply='-jincixingyingapply' in u.SystemLibrary.get_command_line().lower().split()
folder='/Game/Xingying'
texture=folder+'/T_XingyingTrees'
path=folder+'/M_XingyingWater'
if not g.al.does_asset_exist(texture):
    src=root/'Saved/Xingying/T_XingyingTrees.png'
    assert apply and src.is_file()
    task=u.AssetImportTask()
    for key,value in dict(filename=str(src),destination_path=folder,automated=True,
                          replace_existing=False,save=False).items():
        task.set_editor_property(key,value)
    g.tools.import_asset_tasks([task])
    tex=task.get_objects()[0]
    tex.set_editor_property('srgb',False)
    tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
    for axis in ('address_x','address_y'):
        tex.set_editor_property(axis,u.TextureAddress.TA_CLAMP)
    assert g.al.save_loaded_asset(tex,False)
atlas=u.load_asset(texture)
assert isinstance(atlas,u.Texture2D) and not atlas.get_editor_property('srgb')
assert atlas.get_editor_property('compression_settings')==u.TextureCompressionSettings.TC_MASKS
assert (atlas.blueprint_get_size_x(),atlas.blueprint_get_size_y())==(2048,512)

# Keep the original phase offsets (3 and 4), parallax and wind. Only remap the
# two atlas rows. All other pools continue using the original material.
trees=autumn.trees
start=trees.index('bool entry=')
end=trees.index('    float2 v=plant.xy')
trees=trees[:start]+"""float closest=50000.;
[unroll] for(int j=0;j<2;++j)
{
    float4 plant=j==0?float4(-16834.,7250.,642.,3.):float4(-15058.,4740.,706.,4.);
"""+trees[end:]
trees=trees[:trees.index('    // Keep the entry tree')]+trees[trees.index('    float angle='):]
assert trees.count('plant.w)+uv)*.125')==2
trees=trees.replace('plant.w)+uv)*.125','plant.w-3.)+uv)*float2(.125,.5)')


def reflection(p,ray,wave,time,box):
    behind=autumn.halls.reflection(p,ray,wave,time,box)
    obj=g.node('TextureObject',-1560,-1480,texture=atlas,
               sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    eye=g.node('CameraPositionWS',-1590,-1660)
    return g.code('North pond autumn branches',trees,-1100,-1630,
                  P=p,R=ray,Wave=wave,Eye=eye,Sec=time,Behind=behind,Autumn=obj)


if not g.al.does_asset_exist(path):
    assert apply
    g.M,g.folder=folder,'/Game/Courtyard'
    g.start('XingyingWater')
    g.mat.set_editor_property('two_sided',False)
    autumn.halls.sky.base.water(sky_override=reflection)
    g.finish()
mat=u.load_asset(path)
assert mat and mat!=autumn.mat and not mat.get_editor_property('tangent_space_normal')
nodes=g.mel.get_material_expressions(mat)
codes=[n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom)]
for token in [trees,autumn.halls.portico,'padNormal','pillarDist','refract(','ProfileSampler']:
    assert sum(token in c for c in codes)==1,token
textures=[n.get_editor_property('texture') for n in nodes if isinstance(n,u.MaterialExpressionTextureObject)]
assert textures.count(atlas)==1 and autumn.atlas not in textures
assert 'RangeProfile' in map(str,g.mel.get_texture_parameter_names(mat))
assert 'PoolBox' in map(str,g.mel.get_vector_parameter_names(mat))
u.log('JC_XINGYING_ASSET trees=2 views=16 atlas=2048x512')

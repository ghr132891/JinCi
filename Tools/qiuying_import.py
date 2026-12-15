"""Reflect the eight procedural autumn trees in the existing approach pools."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0,str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import yanbo_import as halls
import surface_materials as g

flags=u.SystemLibrary.get_command_line().lower().split()
folder='/Game/Qiuying'
apply='-jinciqiuyingapply' in flags
texture=folder+'/T_QiuyingTrees'
if not g.al.does_asset_exist(texture):
    src=g.root/'Saved/Qiuying/T_QiuyingTrees.png'
    assert apply and src.is_file(),src
    task=u.AssetImportTask()
    for key,val in dict(filename=str(src),destination_path=folder,automated=True,
                        replace_existing=False,save=False).items():
        task.set_editor_property(key,val)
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

trees="""
// Rows and dimensions match qiuying_bake.mjs. Each pool only sees local trees.
// Choose the direction from the eye, not from the disturbed water normal.
float3 result=Behind.rgb;
bool entry=Box.x<-18000.;
bool lane=abs(Box.y)<2000.;
bool north=Box.y>0.;
float closest=50000.;
[unroll] for(int j=0;j<3;++j)
{
    if(j==2 && !entry) continue;
    float4 plant;
    if(entry)
        plant=j==0?float4(-30870.,1530.,635.,0.):(j==1?float4(-27234.,-1490.,660.,1.):float4(-20410.,1570.,666.,2.));
    else if(lane)
        plant=j==0?float4(-7730.,-1520.,610.,7.):float4(-20410.,1570.,666.,2.);
    else if(north)
        plant=j==0?float4(-16834.,7250.,642.,3.):float4(-15058.,4740.,706.,4.);
    else
        plant=j==0?float4(-8520.,-7120.,650.,6.):float4(-9945.,-4650.,640.,5.);
    float2 v=plant.xy-Eye.xy;
    float2 n=v*rsqrt(max(.001,dot(v,v)));
    float denom=dot(n,R.xy);
    float t=dot(n,plant.xy-P.xy)/max(.0001,denom);
    float z=(3.2+t*R.z)/plant.z;
    float x=dot(P.xy+t*R.xy-plant.xy,float2(-n.y,n.x))/plant.z;
    if(denom<.02 || t<=0. || t>=closest || abs(x)>.92 || z>1.434) continue;
    // Keep the entry tree and the stage tree behind their respective gate.
    if((plant.w==0. || (!entry && lane)) && R.x<-.01) {
        float gate=entry?-29300.:-18800.;
        float hit=clamp((gate-P.x)/R.x,0.,t);
        float side=abs(P.y+hit*R.y);
        float height=3.2+hit*R.z;
        if(side<(entry?1430.:1940.) && (height>424. || side>(entry?444.:645.))) continue;
    }
    float angle=atan2(n.y,n.x)*1.273239545;
    float2 slots=8.*frac((floor(angle)+float2(0.,1.))*.125);
    float flutter=sin(Sec*1.63+plant.w*3.4+z*11.)*.0032*smoothstep(.34,1.08,z);
    float2 uv=float2(.5+(x+flutter)/1.96,(1.48-z)/1.56);
    float lod=clamp(log2(max(.1,Wave.w)*256./(1.56*plant.z)),.25,2.35);
    float4 a=Texture2DSampleLevel(Autumn,AutumnSampler,(float2(slots.x,plant.w)+uv)*.125,lod);
    float4 b=Texture2DSampleLevel(Autumn,AutumnSampler,(float2(slots.y,plant.w)+uv)*.125,lod);
    float4 leaf=lerp(a,b,smoothstep(.15,.85,frac(angle)));
    float3 colour=float3(.018,.027,.025)+leaf.rgb*float3(.65,.72,.63);
    float cover=saturate(leaf.a*1.18)*.959;
    result=lerp(result,colour,cover);
    if(cover>.88) closest=t;
}
return result;
"""


def reflection(p,ray,wave,time,box):
    behind=halls.reflection(p,ray,wave,time,box)
    obj=g.node('TextureObject',-1560,-1480,texture=atlas,
               sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    eye=g.node('CameraPositionWS',-1590,-1660)
    return g.code('Autumn branches and fan leaves',trees,-1100,-1630,
                  P=p,R=ray,Wave=wave,Box=box,Eye=eye,Sec=time,Behind=behind,Autumn=obj)


path=folder+'/M_QiuyingWater'
if not g.al.does_asset_exist(path) or '-jinciqiuyingrebuild' in flags:
    assert apply
    g.M,g.folder=folder,'/Game/Courtyard'
    g.start('QiuyingWater')
    g.mat.set_editor_property('two_sided',False)
    halls.sky.base.water(sky_override=reflection)
    g.finish()
mat=u.load_asset(path)
assert not mat.get_editor_property('tangent_space_normal')
assert not mat.get_editor_property('two_sided')
nodes=g.mel.get_material_expressions(mat)
codes=[n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom)]
for token in [trees,halls.portico,'ProfileSampler','root.x=-10080.','ReliefSampler','refract(',
              'toSeam','padNormal','nearTuft','pillarDist','46000.-P.z']:
    assert sum(token in code for code in codes)==1,token
textures=[n.get_editor_property('texture').get_path_name() for n in nodes
          if isinstance(n,u.MaterialExpressionTextureObject)]
assert textures.count(atlas.get_path_name())==1,textures
assert 'RangeProfile' in map(str,g.mel.get_texture_parameter_names(mat))
assert 'PoolBox' in map(str,g.mel.get_vector_parameter_names(mat))
u.log(f'JC_QIUYING_ASSET mat={mat.get_name()} texture={atlas.get_name()} nodes={len(nodes)}')

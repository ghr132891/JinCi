"""Build the nine pool beds and matching stone. Other water surfaces stay independent."""
from pathlib import Path
from functools import partial
from types import SimpleNamespace
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g
import baiyin_water as trees
import quanting_water as pools
import hanfang_water as pads
import linting_water as edge
from xili_stems import stems

folder='/Game/Xili'
flags=u.SystemLibrary.get_command_line().lower().split()
apply='-jincixiliapply' in flags
rebuild=apply and '-jincixilirebuild' in flags
path=folder+'/T_XiliBed'
if not g.al.does_asset_exist(path):
    assert apply,path
    task=u.AssetImportTask()
    for k,v in dict(filename=str(root/'Saved/Xili/T_XiliBed.tga'),destination_path=folder,
                    automated=True,replace_existing=False,save=False).items():
        task.set_editor_property(k,v)
    g.tools.import_asset_tasks([task])
    tex=u.load_asset(path)
    tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
    tex.set_editor_property('srgb',False)
    for key in ('address_x','address_y'):
        tex.set_editor_property(key,u.TextureAddress.TA_WRAP)
    assert g.al.save_loaded_asset(tex,False)
relief=u.load_asset(path)
assert isinstance(relief,u.Texture2D) and not relief.get_editor_property('srgb')
assert relief.blueprint_get_size_x()==relief.blueprint_get_size_y()==1024
assert relief.get_editor_property('compression_settings')==u.TextureCompressionSettings.TC_MASKS
assert all(relief.get_editor_property(k)==u.TextureAddress.TA_WRAP for k in ('address_x','address_y'))

# Keep the physical depth independent of view direction. Trace a ray through
# the surface, correct the first bed hit by its relief, and fade at grazing angles.
bed=edge._BED+"""
float presence=(1.-smoothstep(81.,245.,D.x+31.*low))*smoothstep(.11,.69,ndv)
              *(1.-smoothstep(1.6,6.5,Wave.w));
[branch] if(presence>.002)
{
    float depth=12.+34.*smoothstep(4.,200.,D.x)+3.*low;
    float3 beam=refract(-normalize(Eye.xyz),normalize(Wave.xyz),.7502);
    float2 slope=beam.xy/max(.4,-beam.z);
    float2 limits=Box.zw-22.;
    float2 ground=P.xy-Box.xy+slope*depth;
    float2 side=limits-abs(ground);
    float margin=smoothstep(-.4,4.,min(side.x,side.y));
    float2 uv=(Box.xy+ground+float2(1.5*low,1.3*grain))/256.;
    float lod=clamp(log2(max(.65,Wave.w*3.8)),0.,5.);
    float top=Texture2DSampleLevel(Relief,ReliefSampler,uv,lod).r;
    float4 pebble=Texture2DSampleLevel(Relief,ReliefSampler,uv-slope*(top*4./256.),lod);
    float3 tint=lerp(float3(.036,.071,.062),float3(.265,.251,.174),pebble.g);
    float3 mineral=lerp(float3(.051,.083,.061),tint,pebble.a);
    mineral*=.27+1.04*pebble.b+.17*pebble.r;
    float shaft=saturate(.53+Wave.x*6.8-Wave.y*4.);
    mineral*=.89+.21*shaft+.28*caustic;
    float3 transmit=exp(-depth*float3(.026,.013,.017));
    float3 filtered=mineral*transmit+float3(.008,.086,.075)*(1.-transmit);
    water=lerp(water,filtered,presence*margin*.95);
    bed*=1.-.48*presence;
}
"""
# Match the pool end caps and long runs in ATempleWalk::Build. A thin
# closure remains behind the joints. Do not reflect the old jade inlay.
coping=edge._COPING.replace('slate+=strip*float3(.013,.052,.034);','').replace(
    'float3 reflectedStone=faceGrain*float3(.11,.129,.138);', """
    bool endFace=span.x<span.y;
    float run=endFace ? 2.*Box.w-43. : 2.*Box.z+43.;
    float dist=endFace ? hit.y-Box.y : hit.x-Box.x;
    float pitch=run/max(1.,floor(run/105.+.5));
    float toSeam=abs(frac((dist+.5*run)/pitch)-.5)*pitch;
    float crack=1.-smoothstep(.45,1.55+.45*Wave.w,.5*pitch-toSeam);
    float3 reflectedStone=faceGrain*float3(.313,.329,.319);
    reflectedStone*=1.-.68*crack;
""")
def water(*, sky_override=None):
    atlas=u.load_asset('/Game/Baiyin/T_BaiyinCypress')
    stone=u.load_asset('/Game/Courtyard/Textures/T_Limestone_C')
    g.mat.set_editor_property('tangent_space_normal',False)
    trim=g.node('TextureObject',-1510,-224,texture=stone,
                sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    field=g.node('TextureObject',-1395,725,texture=relief,
                 sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    shore=SimpleNamespace(stems=stems,ripples=edge._RIPPLES,coping=coping,bed=bed,stone=trim,relief=field)
    base=SimpleNamespace(_pools=partial(pools._pools,shore=shore,wakes=pads._WAKES,sky_override=sky_override,
                                        reflected_ray=pads._RAY,pad_contact=pads._CONTACT))
    # Preserve Taigen's moved cypress at the third southern pool.
    needle='float scale=.69+.06*fmod(3.*id,7.);'
    assert trees._TREES.count(needle)==1
    trees._build(g,base,atlas,trees=trees._TREES.replace(needle,'if (id==9.) root.x=-10080.;\n    '+needle))


def bank():
    p=g.node('WorldPosition',-2110,-369)
    block=g.node('TextureCoordinate',-1741,-600)
    uv=g.code('Stone projection in cm',"""
float3 n=abs(cross(ddx(P.xyz),ddy(P.xyz)));
return (n.z>max(n.x,n.y)?P.xy:float2(n.x>n.y?P.y:P.x,-P.z))/214.;
""",-1770,-96,2,P=p)
    grain=g.sample('Limestone_C',-1460,-245,uv)
    fleck=g.sample('Limestone_C',-1450,212,g.code('Fossils','return 2.61*UV.xy+.29;',-1680,270,2,UV=uv))
    normal=g.sample('Limestone_N',-1100,648,uv)
    weather=g.code('Waterline, chipped edges and hairline moss',"""
float z=P.z-3603.2;
float dry=smoothstep(1.,11.,z+6.1*(C.r-.5)+8.*(A.g-.58)+sin(.213*(P.x+P.y)));
float seam=1.-smoothstep(.13,1.55,U.x);
float moss=(1.-dry)*smoothstep(.42,.73,.63*(1.-A.r)+.64*(.61-C.r)+.15*U.y);
return float4(dry,seam,moss,U.y);
""",-995,-422,4,P=p,C=grain,A=fleck,U=block)
    g.output(g.code('Slate and water-darkened edges',"""
float3 col=G.rgb*float3(.313,.329,.319)*(.8+.39*W.w+.55*(F.g-.53));
col*=lerp(.53,1.,W.x)*(1.-.33*W.y);
return lerp(col,col*float3(.43,.72,.23),.91*W.z);
""",-515,-512,G=grain,F=fleck,W=weather),'BASE_COLOR')
    g.output(g.code('Wetted stone','return .32+.43*W.x+.13*W.y;',-475,-155,1,W=weather),'ROUGHNESS')
    g.output(g.code('Eroded grain','return normalize(float3(.58*N.xy,1.));',-483,420,N=normal),'NORMAL')
    g.output(g.code('Joint occlusion','return 1.-.52*W.y;',-427,684,1,W=weather),'AMBIENT_OCCLUSION')
    g.scalar(.34,'SPECULAR',172)


g.M,g.folder=folder,'/Game/Courtyard'
for name,build in [('XiliWater',water),('XiliBank',bank)]:
    path=folder+'/M_'+name
    if rebuild or not g.al.does_asset_exist(path):
        assert apply,path
        g.start(name)
        g.mat.set_editor_property('two_sided',False)
        build()
        g.finish()
    m=u.load_asset(path)
    assert isinstance(m,u.Material) and not m.get_editor_property('two_sided')
    assert m.get_editor_property('blend_mode')==u.BlendMode.BLEND_OPAQUE
    nodes=g.mel.get_material_expressions(m)
    code='\n'.join(n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom))
    if build==water:
        assert not m.get_editor_property('tangent_space_normal')
        assert 'PoolBox' in map(str,g.mel.get_vector_parameter_names(m))
        assert stems.strip() in code
        assert 'Reeds' in map(str,g.mel.get_scalar_parameter_names(m))
        assert all(k in code for k in ('root.x=-10080.', 'ReliefSampler','refract(', 'toSeam','padNormal','nearTuft'))
        assert any(isinstance(n,u.MaterialExpressionTextureObject) and n.get_editor_property('texture')==relief for n in nodes)
    else:
        assert 'P.z-3603.2' in code
    u.log(f'JC_XILI_ASSET mat={m.get_name()} nodes={len(nodes)}')

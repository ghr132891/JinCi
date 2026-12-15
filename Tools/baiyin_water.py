"""Shallow-pool reflections. Bake the tree atlas before the first UE import.

Blender -b --factory-startup --python-exit-code 1 -P Tools/baiyin_water.py
UE: -run=pythonscript -script=".../Tools/baiyin_water.py" -JinCiBaiyinApply
The UE pass without the apply flag reads existing assets without writing.
"""
from math import pi
from pathlib import Path
import sys


def bake_tree():
    import bpy
    root = Path(__file__).resolve().parents[1]
    source = root/'Art/JinCi_BaiyinCypress.blend'
    assert source.is_file(), source
    out = root/'Saved/Baiyin/mesh/T_BaiyinCypress.png'
    out.parent.mkdir(exist_ok=True, parents=True)
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
    scene = bpy.context.scene
    tree = bpy.data.objects['SM_BaiyinCypress']
    assert tree.location.length < .01 and abs(tree.dimensions.z - 1600) < .1
    assert all(x*x+y*y < 646**2 for x,y,z in (v.co for v in tree.data.vertices))
    # Local UE azimuth a becomes (cos(a), -sin(a), 0) in Blender.
    # Rotate each linked mesh to face our +Y projection and keep Z upright.
    for i in range(8):
        obj = tree if i == 0 else tree.copy()
        if i:
            scene.collection.objects.link(obj)
        obj.location = ((i % 4 - 1.5)*1344., 0., 64. - (i // 4)*1728.)
        obj.rotation_euler = (0., 0., pi/2 + pi*i/4)
    cam = scene.camera
    cam.location = (0., -4000., 0.)
    cam.rotation_euler = (pi*.5, 0., 0.)
    cam.data.type = 'ORTHO'
    cam.data.sensor_fit = 'HORIZONTAL'
    cam.data.ortho_scale = 4*1344.
    cam.data.clip_end = 10000
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 4
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 1
    scene.cycles.transparent_max_bounces = 20
    scene.cycles.seed = 317
    scene.render.film_transparent = True
    scene.render.resolution_x = scene.render.resolution_y = 1024
    scene.render.resolution_percentage = 100
    scene.render.pixel_aspect_x, scene.render.pixel_aspect_y = 14., 9.
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.image_settings.color_depth = '8'
    scene.render.filepath = str(out)
    bpy.ops.render.render(write_still=True)
    print('JC_BAIYIN_TREE_ATLAS', source, out, out.stat().st_size)


# Each pool uses the nearby pair in ARiverNotes::Build. Face one plane per
# trunk to the camera. Ripple displacement only changes the reflected ray,
# so azimuth weights do not wobble with the normals.
_TREES = """
float3 result=Sky.rgb;
float hand=sign(Box.y);
float base=Box.x<-18000.?2.:(abs(Box.y)<2000.?4.:(abs(Box.y)<6000.?6.:8.));
[unroll] for(int i=0;i<2;++i)
{
    float2 root=base==2.?(i==0?float2(-23530.,1587.):float2(-21495.,1792.)):
                base==4.?(i==0?float2(-14660.,1920.):float2(-11030.,1835.)):
                base==6.?(i==0?float2(-15160.,3700.):float2(-10210.,3700.)):
                         (i==0?float2(-15100.,6865.):float2(-10200.,6832.));
    root=float2(root.x+hand*91.,root.y*hand);
    float id=base+float(i)+(hand>0.?10.:0.);
    float scale=.69+.06*fmod(3.*id,7.);
    float2 d=root-Eye.xy;
    float2 n=d/max(.01,length(d));
    float denom=dot(n,R.xy);
    float t=dot(n,root-P.xy)/max(.0001,denom);
    float x=dot(P.xy+t*R.xy-root,float2(-n.y,n.x))/scale;
    float z=(5.2+R.z*t)/scale;
    [branch] if(denom>.001 && t>0. && abs(x)<646. && z<1630.)
    {
        float angle=atan2(n.y,n.x)*1.273239545-id*(137.51/45.);
        float2 slots=8.*frac((floor(angle)+float2(0.,1.))*.125);
        float2 uv=float2(.5+x/1344.,(1664.-z)/1728.);
        float2 uvs=(fmod(slots,4.)+uv.x)*.25;
        float2 vvs=(floor(slots*.25)+uv.y)*.5;
        float lod=clamp(log2(max(.1,Wave.w)*.32/scale),.18,2.4);
        float4 a=Texture2DSampleLevel(Atlas,AtlasSampler,float2(uvs.x,vvs.x),lod);
        float4 b=Texture2DSampleLevel(Atlas,AtlasSampler,float2(uvs.y,vvs.y),lod);
        float4 tree=lerp(a,b,smoothstep(.14,.86,frac(angle)));
        float3 green=float3(.011,.026,.024)+tree.rgb*float3(.39,.49,.41);
        result=lerp(result,green,saturate(tree.a*1.12)*.96);
    }
}
return result;
"""

_STELE = """
    // Only the common bronze ring, paired wave bands and mountain outlines.
    float2 p=float2(x,z)/.95;
    float radius=length(p-float2(0.,289.));
    float ring=min(abs(radius-58.),abs(radius-81.)+2.);
    float crest=214.-.45*p.x+10.*sin(.107*p.x);
    float wave=abs(p.y-82.-6.*sin(.12*p.x));
    float bronze=min(ring,min(abs(p.y-crest),abs(wave-16.)));
    float inset=1.-smoothstep(139.,150.,max(p.x,abs(p.y-207.)*.82));
    float patina=.5+.5*sin(.04*p.y+.019*p.x);
    face+=float3(.014,.056,.043)*inset*(.35+patina)*(1.-smoothstep(0.,19.,p.y-crest));
    face=lerp(face,float3(.43,.217,.057),inset*(1.-smoothstep(1.,7.+.3*blur,bronze)));
"""


def _build(graph, base, tex, *, trees=_TREES):
    import unreal as u
    def reflection(sky, pos, bounds, ray, wave):
        atlas = graph.node('TextureObject', -2010, -1340, texture=tex,
                           sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
        eye = graph.node('CameraPositionWS', -1870, -1510)
        return graph.code('Local cypress pairs at eight azimuths', trees, -1360, -1230,
                          P=pos, Box=bounds, R=ray, Wave=wave, Eye=eye, Sky=sky, Atlas=atlas)

    base._pools(reflect_trees=reflection, stele=_STELE,
                sky_colour='lerp(float3(.286,.388,.457),env*float3(.83,.95,1.09),.215)')


def make_water(apply):
    import unreal as u
    sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
    import surface_materials as graph
    import quanting_water as base
    folder, name = '/Game/Baiyin', 'BaiyinWater'
    path = folder+'/M_'+name
    atlas = folder+'/T_BaiyinCypress'
    if not graph.al.does_asset_exist(atlas):
        file = graph.root/'Saved/Baiyin/mesh/T_BaiyinCypress.png'
        assert apply and file.is_file(), file
        task = u.AssetImportTask()
        for key, val in dict(filename=str(file), destination_path=folder, automated=True,
                             save=False, replace_existing=False).items():
            task.set_editor_property(key, val)
        graph.tools.import_asset_tasks([task])
        tex = task.get_objects()[0]
        tex.set_editor_property('srgb', True)
        for axis in ('address_x', 'address_y'):
            tex.set_editor_property(axis, u.TextureAddress.TA_CLAMP)
        assert graph.al.save_loaded_asset(tex, False)
    tex = u.load_asset(atlas)
    assert isinstance(tex, u.Texture2D) and tex.get_editor_property('srgb')
    assert all(tex.get_editor_property(k) == u.TextureAddress.TA_CLAMP for k in ('address_x', 'address_y'))
    if not graph.al.does_asset_exist(path):
        assert apply, path
        previous = graph.M, graph.folder, getattr(graph, 'mat', None)
        try:
            graph.M, graph.folder = folder, '/Game/Courtyard'
            graph.start(name)
            graph.mat.set_editor_property('two_sided', False)
            graph.mat.set_editor_property('tangent_space_normal', False)
            _build(graph, base, tex)
            graph.finish()
        finally:
            graph.M, graph.folder, graph.mat = previous
    mat = u.load_asset(path)
    assert isinstance(mat, u.Material)
    assert not mat.get_editor_property('two_sided')
    assert not mat.get_editor_property('tangent_space_normal')
    assert mat.get_editor_property('blend_mode') == u.BlendMode.BLEND_OPAQUE
    assert 'PoolBox' in map(str, graph.mel.get_vector_parameter_names(mat))
    assert 'Reeds' in map(str, graph.mel.get_scalar_parameter_names(mat))
    u.log('JC_BAIYIN_WATER apply=%d mat=%s atlas=%s' % (apply, mat.get_path_name(), tex.get_path_name()))
    return mat


if __name__ == '__main__':
    if 'bpy' in sys.modules:
        bake_tree()
    else:
        import unreal as u
        make_water('-jincibaiyinapply' in u.SystemLibrary.get_command_line().lower())

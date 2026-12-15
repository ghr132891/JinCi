"""Create the fish-pond water once. The source panorama and maps stay intact."""
import unreal as u
import surface_materials as graph


FOLDER = '/Game/Tingying'
NAME = 'TingyingWater'


def _contact(apply):
    name='T_TingyingContact'
    path=FOLDER+'/'+name
    if graph.al.does_asset_exist(path):
        tex=u.load_asset(path)
    else:
        assert apply,path
        from tingying_contact import bake
        file=graph.root/'Saved/Tingying/mesh'/(name+'.png')
        bake(file)
        task=u.AssetImportTask()
        for k,v in dict(filename=str(file),destination_path=FOLDER,automated=True,save=False).items():
            task.set_editor_property(k,v)
        graph.tools.import_asset_tasks([task])
        tex=task.get_objects()[0]
        tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
        tex.set_editor_property('srgb',False)
        assert graph.al.save_loaded_asset(tex,False)
    assert tex.get_editor_property('compression_settings')==u.TextureCompressionSettings.TC_MASKS
    assert not tex.get_editor_property('srgb')
    return tex


def make_water(apply):
    mask=_contact(apply)
    path = FOLDER + '/M_' + NAME
    if u.EditorAssetLibrary.does_asset_exist(path):
        mat = u.EditorAssetLibrary.load_asset(path)
        assert isinstance(mat, u.Material) and not mat.get_editor_property('two_sided'), path
        return mat
    assert apply, path
    # The helpers store their working folder, source texture root and material
    # at module scope. Keep the surrounding bridge import independent of these.
    previous = graph.M, graph.folder, getattr(graph, 'mat', None)
    try:
        graph.M, graph.folder = FOLDER, '/Game/Courtyard'
        graph.start(NAME)
        mat = graph.mat
        mat.set_editor_property('two_sided', False)
        _pond(mask)
        graph.finish()
        return mat
    finally:
        graph.M, graph.folder, graph.mat = previous


def _pond(mask):
    node, code, output = graph.node, graph.code, graph.output
    p = node('WorldPosition', -2520, -160)
    eye = node('CameraVectorWS', -2520, 160)
    t = node('Time', -2520, 460)
    broad = code('Long wind ripples', """
return P.yx / float2(1450., 1140.) + Sec * float2(.006, -.012);
""", -2150, -540, 2, P=p, Sec=t)
    fine = code('Cross current', """
return float2(P.x+P.y,P.y-P.x) / 692. + Sec * float2(-.019, .014);
""", -2150, 470, 2, P=p, Sec=t)
    a = graph.sample('Spring_N', -1840, -540, broad)
    b = graph.sample('Spring_N', -1840, 470, fine)

    # One compact wave packet at each spring. Their disjoint footprints lie
    # beside the bridge, clear of the central crossing. cm, seconds.
    shore = code('Two springs and perimeter wash', """
float2 off=P.xy-(P.x<0.?float2(-1550.,1020.):float2(1280.,-1280.));
float radiusCm=length(off);
float age=frac(Sec*.176+step(0.,P.x)*.417);
float delta=radiusCm-502.*age;
float envelope=saturate(1.-abs(delta)*.0075);
envelope*=envelope*smoothstep(.015,.19,age)*(1.-smoothstep(.62,1.,age));
float bankCm=max(0.,3000.-max(abs(P.x),abs(P.y)));
float2 inward=-sign(P.xy)*step(abs(P.yx),abs(P.xy));
float fringe=1.-smoothstep(1.,162.,bankCm);
float2 slope=off/max(1.,radiusCm)*(.047*envelope*sin(delta*.125));
slope+=inward*(.022*fringe*sin(bankCm*.113-Sec*1.67));
return float4(slope,fringe,bankCm);
""", -1830, -95, 4, P=p, Sec=t)
    wave = code('Wind mixed with the spring wakes', """
float2 crossFlow=float2(Fine.x-Fine.y,Fine.x+Fine.y)*.707107;
float2 slope=(.368*Wide.yx+.155*crossFlow)*(1.-.48*Wash.z)+Wash.xy;
return normalize(float3(slope,1.));
""", -1440, 360, Wide=a, Fine=b, Wash=shore)
    output(wave, 'NORMAL')

    # Match the upper hemisphere baked 134 cm above the bridge datum.
    # Bound the reflected ray by the veranda on each side of the pond.
    uv = code('Courtyard box projection', """
float3 reflected=reflect(-Eye,normalize(float3(Wave.xy*.74,1.)));
float2 extent=float2(reflected.x>0.?3320.:3960.,3490.);
float2 hitDist=(extent-sign(reflected.xy)*P.xy)/max(abs(reflected.xy),.0001);
float3 hit=P+min(hitDist.x,hitDist.y)*reflected;
return float2(.5+atan2(hit.y,hit.x)*.15915494,
              1.-atan2(max(1.,hit.z-134.),max(1.,length(hit.xy)))*.63661977);
""", -1160, -615, 2, P=p, Eye=eye, Wave=wave)
    # A bounded explicit mip keeps the eaves legible. Implicit derivatives
    # of the disturbed UV smear small timbers and break at the panorama seam.
    panorama = u.load_asset('/Game/Detail/Textures/T_Court')
    assert panorama
    tex = node('TextureObject', -1120, -355, texture=panorama,
               sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
    # The seven posts on each arcade use the court's actual bay centres.
    # Test visibility at the nearer coping before adding their reflection.
    ray = code('Reflected portico and stone sill', """
float3 R=reflect(-Eye,normalize(float3(Wave.xy*.74,1.)));
float2 hitDist=(float2(2980.,2960.)-sign(R.xy)*P.xy)/max(abs(R.xy),.0001);
float high=P.z+min(hitDist.x,hitDist.y)*R.z;
float2 column=P.xz+R.xz*(3500.-sign(R.y)*P.y)/max(abs(R.y),.0001);
float x=column.x;
float4 delta=abs(x-float4(-2950.,-2380.,-1580.,-780.));
float3 rest=abs(x-float3(1350.,2110.,2820.));
float2 pair=min(delta.xy,delta.zw);
pair=min(pair,rest.xy);
float dx=min(min(pair.x,pair.y),rest.z)*max(.64,abs(R.y));
float edge=smoothstep(143.,157.,high);
float post=(1.-smoothstep(32.,49.,dx))*step(hitDist.y,hitDist.x)
          *smoothstep(147.,162.,column.y)*(1.-smoothstep(758.,824.,column.y));
return float4(post,edge,column.y,dx);
""",-1140,-960,4,P=p,Eye=eye,Wave=wave)
    local = code('Floating pad coordinates','return P.xy/6000.+.5;',-1430,740,2,P=p)
    pad = node('TextureSample',-1030,730,texture=mask,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    graph.wire(local,pad,'UVs')
    mirror = code('Pillar lacquer, skylight and leaf menisci', """
float footprint=max(length(ddx(P.xy)),length(ddy(P.xy)));
float lod=clamp(log2(max(1.,footprint)*.27),.71,3.4);
float3 env=Texture2DSampleLevel(Court,CourtSampler,UV,lod).rgb;
float facing=saturate(dot(Eye,Wave));
float skimming=1.-facing;
float fres=.104+.24*skimming+.51*pow(skimming,4.);
float surface=smoothstep(-300.,112.,P.z);
float skyMix=smoothstep(.26,.43,env.b);
float3 tint=lerp(float3(.95,1.04,1.06),float3(.55,.94,1.19),skyMix);
float sheen=1.+clamp(4.2*Wave.x+1.7*Wave.y,-.33,.33);
float foam=smoothstep(.033,.055,abs(Wash.x+Wash.y))*.045;
float glints=smoothstep(.062,.11,Wave.x-.55*Wave.y)*(.019+.048*skyMix);
float meniscus=saturate(Pad.g+.19*Pad.b)*(.018+.38*abs(Wave.y));
float contact=(1.-smoothstep(0.,7.,abs(Wash.w-40.)))*(.009+.24*abs(Wave.x));
float3 lacquer=float3(.213,.048,.018)*(.72+.28*saturate(1.-Bay.w/42.));
float3 post=lerp(float3(.092,.094,.082),lacquer,smoothstep(171.,189.,Bay.z));
post=lerp(post,float3(.23,.135,.056),1.-smoothstep(5.,16.,abs(Bay.z-484.)));
float3 image=lerp(env*tint,post,Bay.x);
image=lerp(float3(.058,.069,.059)*(.56+.3*sheen),image,Bay.y);
return surface*(image*fres*sheen*(1.-.33*Wash.z)*(1.-.83*Pad.r)
    +float3(.74,.94,.93)*(foam+contact+meniscus)+float3(1.,.93,.73)*glints);
""",-660,-390, P=p, UV=uv, Court=tex, Eye=eye, Wave=wave, Wash=shore, Bay=ray, Pad=pad)
    output(mirror, 'EMISSIVE_COLOR')
    depth = code('Jade water and leaf occlusion', """
float mottling=sin(P.y*.0081+sin(P.x*.005))*cos(.0049*P.x+.0032*P.y);
float margin=1.-smoothstep(68.,800.,Wash.w+77.*mottling);
float3 water=lerp(float3(.008,.065,.057),float3(.026,.121,.083),margin);
float facing=saturate(dot(Eye,Wave));
float lighting=(.85+.27*facing+.098*mottling+1.54*Wave.y);
float occlusion=.4+.6*smoothstep(37.,122.,Wash.w);
float backing=lerp(1.,(1.-.58*Bay.x)*(.54+.46*Bay.y),smoothstep(-140.,125.,P.z));
return water*lighting*occlusion*backing*(1.-.76*Pad.r);
""", -650, -80, P=p, Eye=eye, Wave=wave, Wash=shore, Bay=ray, Pad=pad)
    output(depth, 'BASE_COLOR')
    output(code('Shoreline roughness', 'return .184+.079*Wash.z+.23*abs(Wave.y);',
                -530, 225, 1, Wash=shore, Wave=wave), 'ROUGHNESS')
    graph.scalar(.068, 'SPECULAR', 473)

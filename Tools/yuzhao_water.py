"""Create the fish-pond water once. The source panorama and maps stay intact."""
import unreal as u
import surface_materials as graph


FOLDER = '/Game/Yuzhao'
NAME = 'YuZhaoWater'


def make_water(apply):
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
        _pond()
        graph.finish()
        return mat
    finally:
        graph.M, graph.folder, graph.mat = previous


def _pond():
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
float2 slope=(.443*Wide.yx+.176*crossFlow)*(1.-.48*Wash.z)+Wash.xy;
return normalize(float3(slope,1.));
""", -1440, 360, Wide=a, Fine=b, Wash=shore)
    output(wave, 'NORMAL')

    # Match the upper hemisphere baked 134 cm above the bridge datum.
    # Bound the reflected ray by the veranda on each side of the pond.
    uv = code('Courtyard box projection', """
float3 reflected=reflect(-Eye,normalize(float3(Wave.xy*.46,1.)));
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
    mirror = code('Dark timber and reflected sky', """
float footprint=max(length(ddx(P.xy)),length(ddy(P.xy)));
float lod=clamp(log2(max(1.,footprint)*.27),.83,3.4);
float3 env=Texture2DSampleLevel(Court,CourtSampler,UV,lod).rgb;
float facing=saturate(dot(Eye,Wave));
float skimming=1.-facing;
float fres=.095+.18*skimming+.48*pow(skimming,4.);
float surface=smoothstep(-300.,112.,P.z);
float skyMix=smoothstep(.26,.43,env.b);
float3 tint=lerp(float3(.96,1.05,1.07),float3(.52,.94,1.25),skyMix);
float sheen=1.+clamp(4.2*Wave.x+1.7*Wave.y,-.33,.33);
float foam=smoothstep(.033,.055,abs(Wash.x+Wash.y))*.049;
float glints=smoothstep(.058,.098,Wave.x-.55*Wave.y)*(.019+.055*skyMix);
float contact=(1.-smoothstep(1.,6.,Wash.w))*.043;
return surface*(env*tint*fres*sheen*(1.-.45*Wash.z)
    +float3(.74,.94,.93)*(foam+contact)+float3(1.,.93,.73)*glints);
""", -660, -390, P=p, UV=uv, Court=tex, Eye=eye, Wave=wave, Wash=shore)
    output(mirror, 'EMISSIVE_COLOR')
    depth = code('Mineral colour and darkened shoreline', """
float mottling=sin(P.y*.0081+sin(P.x*.005))*cos(.0049*P.x+.0032*P.y);
float margin=1.-smoothstep(68.,800.,Wash.w+77.*mottling);
float3 water=lerp(float3(.009,.067,.059),float3(.027,.112,.078),margin);
float facing=saturate(dot(Eye,Wave));
float lighting=(.83+.32*facing+.092*mottling+1.54*Wave.y);
float occlusion=.45+.55*smoothstep(0.,69.,Wash.w);
return water*lighting*occlusion;
""", -650, -80, P=p, Eye=eye, Wave=wave, Wash=shore)
    output(depth, 'BASE_COLOR')
    output(code('Shoreline roughness', 'return .184+.079*Wash.z+.23*abs(Wave.y);',
                -530, 225, 1, Wash=shore, Wave=wave), 'ROUGHNESS')
    graph.scalar(.068, 'SPECULAR', 473)

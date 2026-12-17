"""Qingbo: create the pond material once, or validate the saved graph.

Standalone commandlet: -script=".../Tools/qingbo_water.py" -JinCiQingboApply
Omit the apply flag for a read-only check. The in-game water mesh moves in Z.
"""
import sys
from pathlib import Path

import unreal as u

sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import surface_materials as graph
from qingbo_bank import TOP, SPAN

FOLDER = '/Game/Qingbo'
NAME = 'QingboWater'


def _bank(apply):
    name = 'T_QingboBank'
    path = FOLDER+'/'+name
    if not graph.al.does_asset_exist(path):
        assert apply, path
        from qingbo_bank import bake
        file = graph.root/'Saved/Qingbo/mesh'/(name+'.png')
        file.parent.mkdir(parents=True,exist_ok=True)
        bake(file)
        task = u.AssetImportTask()
        for k,v in dict(filename=str(file),destination_path=FOLDER,automated=True,
                        save=False,replace_existing=False).items():
            task.set_editor_property(k,v)
        graph.tools.import_asset_tasks([task])
        tex = task.get_objects()[0]
        tex.set_editor_property('srgb',True)
        for axis in ('address_x','address_y'):
            tex.set_editor_property(axis,u.TextureAddress.TA_CLAMP)
        assert graph.al.save_loaded_asset(tex,False)
    tex = u.load_asset(path)
    assert isinstance(tex,u.Texture2D) and tex.get_editor_property('srgb')
    assert all(tex.get_editor_property(k)==u.TextureAddress.TA_CLAMP for k in ('address_x','address_y'))
    return tex


def make_water(apply):
    edge = _bank(apply)
    pad = u.load_asset('/Game/Tingying/T_TingyingContact')
    assert pad and not pad.get_editor_property('srgb')
    assert pad.get_editor_property('compression_settings')==u.TextureCompressionSettings.TC_MASKS
    path = FOLDER+'/M_'+NAME
    if not graph.al.does_asset_exist(path):
        assert apply, path
        previous = graph.M, graph.folder, getattr(graph,'mat',None)
        try:
            graph.M, graph.folder = FOLDER, '/Game/Courtyard'
            graph.start(NAME)
            graph.mat.set_editor_property('two_sided',False)
            graph.mat.set_editor_property('tangent_space_normal',False)
            _pond(edge,pad)
            graph.finish()
        finally:
            graph.M, graph.folder, graph.mat = previous
    mat = u.load_asset(path)
    assert isinstance(mat,u.Material)
    assert not mat.get_editor_property('two_sided')
    assert not mat.get_editor_property('tangent_space_normal')
    assert mat.get_editor_property('blend_mode')==u.BlendMode.BLEND_OPAQUE
    u.log('JC_QINGBO_WATER apply=%d mat=%s reflection=%s pad=%s' %
          (apply,mat.get_path_name(),edge.get_path_name(),pad.get_path_name()))
    return mat


def _pond(edge,pad,*,tide=None):
    """Share the court reflection graph. An optional tide supplies bank and pad responses."""
    node,code,output = graph.node,graph.code,graph.output
    p = node('WorldPosition',-3620,-385)
    eye = node('CameraVectorWS',-3620,-690)
    t = node('Time',-3620,250)
    uv = code('Drifting leaf shadows','return P.xy/6000.+.5;',-3280,820,2,P=p)
    leaf = node('TextureSample',-2980,825,texture=pad,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    graph.wire(uv,leaf,'UVs')
    if tide:
        leaf = code('Lily contact and travelling ripples',tide.contact,-2670,830,4,
                    P=p,Sec=t,Field=leaf,Cover=(leaf,'A'))

    # Centimetres and seconds. Three independent spectral bands. Decouple
    # the tiny capillary slopes from the long-wave reflection at a distance.
    slow = code('Sheltered current',"""
return float2(P.y+.21*P.x, P.x-.21*P.y)/float2(1730.,1070.)+Sec*float2(.005,-.011);
""",-3280,-570,2,P=p,Sec=t)
    side = code('Crosswind',"""
return float2(P.x+P.y,P.y-P.x)/734.+Sec*float2(-.015,.009);
""",-3280,-151,2,P=p,Sec=t)
    fast = code('Short waves',"""
return float2(P.x-.42*P.y,P.y+.42*P.x)/float2(315.,184.)+Sec*float2(.023,-.026);
""",-3280,268,2,P=p,Sec=t)
    wide = graph.sample('Spring_N',-2980,-560,slow)
    fine = graph.sample('Spring_N',-2980,-151,side)
    micro = graph.sample('Spring_N',-2980,271,fast)
    wash = code('Spring crests and bank backwash',"""
float2 q=P.xy-(P.x<0.?float2(-1550.,1020.):float2(1280.,-1280.));
float d=length(q);
float age=frac(Sec*.17+step(0.,P.x)*.417);
float delta=d-509.*age;
float env=saturate(1.-abs(delta)*.0075);
env*=env*smoothstep(.01,.18,age)*(1.-smoothstep(.6,1.,age));
float2 slope=q/max(1.,d)*(.044*env*sin(delta*.13));
""" + (tide.backwash if tide else """float2 face=-sign(P.xy)*step(abs(P.yx),abs(P.xy));
float bank=max(0.,3000.-max(abs(P.x),abs(P.y)));
float along=dot(P.yx,face);
float fringe=1.-smoothstep(35.,241.,bank);
float train=bank*.129-Sec*1.89+.68*sin(.029*along+Sec*.38);
slope+=face*fringe*(.013*sin(train)+.006*sin(train*1.75+.04*along));
""") + """return float4(slope,fringe,bank);
""",-2930,-1002,4,P=p,Sec=t,
        **(tide.wash_inputs() if hasattr(tide,'wash_inputs') else {}))
    wave = code('Crests broken by floating leaves',"""
float footprint=max(length(ddx(P.xy)),length(ddy(P.xy)));
float nearField=1.-smoothstep(.6,3.6,footprint);
float distant=1.-smoothstep(3.,28.,footprint);
float2 swell=Wide.yx+float2(.21,-.21)*Wide.xy;
float2 crossFlow=float2(Fine.x-Fine.y,Fine.x+Fine.y)*.707107;
float2 cap=Micro.xy+float2(.42,-.42)*Micro.yx;
float gust=.87+.15*sin(.0041*P.x-.0028*P.y-Sec*.37)+.12*sin(.007*P.y+Sec*.16);
float2 slope=(.30*swell+(.055+.093*distant)*crossFlow)*gust;
slope+=.092*nearField*cap;
slope=Wash.xy+slope*(1.-.29*Wash.z);
""" + (tide.slope if tide else """float2 az=normalize(float2(.71,.54)+clamp(swell,-.32,.32));
float phase=.112*P.x-.147*P.y-Sec*2.45+2.*Leaf.b;
slope=slope*(1.-.63*Leaf.r)+az*Leaf.b*(.013*sin(phase)+.037*Leaf.g);
""") + """return float4(normalize(float3(slope,1.)),footprint);
""",-2510,68,4,P=p,Sec=t,Wide=wide,Fine=fine,Micro=micro,Wash=wash,Leaf=leaf,
        **(tide.wake_inputs() if hasattr(tide,'wake_inputs') else {}))
    normal = code('World-space normal','return Wave.xyz;',-609,627,Wave=wave)
    output(normal,'NORMAL')
    ray = code('Single reflected ray for all three distances',getattr(tide,'ray',"""
float3 R=reflect(-Eye,Wave.xyz);
return float3(R.xy,max(.0001,R.z));
"""),-2190,-225,Eye=eye,Wave=wave)

    # Intersect the fixed masonry before the outer arcade. Avoid unbounded
    # rays and wrapping from one bank to the adjacent strip near the corners.
    extent = tide.extent if tide else 'float extent=2967.-11.*smoothstep(88.,110.,P.z);'
    bank_uv = code('Four orthographic bank elevations',"\n" + extent + """
float2 reach=max(0.,extent-sign(R.xy)*P.xy)/max(abs(R.xy),.0001);
float3 hit=P+min(reach.x,reach.y)*R;
float faceY=step(reach.y,reach.x);
float strip=faceY+2.*step(lerp(R.x,R.y,faceY),0.);
float station=lerp(hit.y*sign(R.x),-hit.x*sign(R.y),faceY);
float v=clamp((TOP_CM-hit.z)/HEIGHT_CM,.012,.988);
return float4(clamp(.5+station/6000.,.002,.998),.25*(strip+v),hit.z,station);
""".replace('TOP_CM',str(TOP)).replace('HEIGHT_CM',str(SPAN)),-1820,-1110,4,P=p,R=ray)
    bank = node('TextureObject',-1790,-780,texture=edge,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
    shell = code('Wet ashlar beneath the marginal plants',tide.shell if tide else """
float lod=clamp(log2(max(1.,Wave.w)*.25),.65,3.1);
float4 sill=Texture2DSampleLevel(Bank,BankSampler,Coord.xy,lod);
float stone=1.-smoothstep(136.,159.,Coord.z);
float3 dark=float3(.054,.076,.064)*(.73+.17*stone);
float3 rgb=lerp(dark,sill.rgb,sill.a);
float alpha=max(1.-smoothstep(141.,152.,Coord.z),sill.a);
float wet=1.-smoothstep(.1,80.,Coord.z-P.z);
return float4(rgb*(.94-.36*wet)*float3(.81,.96,.89),alpha);
""",-1320,-971,4,P=p,Wave=wave,Coord=bank_uv,Bank=bank)

    # Panorama from the court origin, 134 cm above datum. Suppress the
    # azimuth singularity for a vertical view onto the reflected sky.
    courtyard = u.load_asset('/Game/Detail/Textures/T_Court')
    assert courtyard
    sky = node('TextureObject',-1790,-454,texture=courtyard,
               sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
    arcade = code('Parallax under the eaves',getattr(tide,'arcade',"""
float2 extent=float2(R.x>0.?3320.:3960.,3490.);
float2 reach=(extent-sign(R.xy)*P.xy)/max(abs(R.xy),.0001);
float3 hit=P+min(reach.x,reach.y)*R;
float2 uv=float2(.5+atan2(hit.y,hit.x+.0001)*.15915494,
                 1.-atan2(max(1.,hit.z-134.),max(1.,length(hit.xy)))*.63661977);
float lod=clamp(log2(max(1.,Wave.w)*.22),.44,3.35);
float3 env=Texture2DSampleLevel(Court,CourtSampler,uv,lod).rgb;
float high=smoothstep(.22,.43,env.b);
float3 tint=lerp(float3(1.02,1.05,1.09),float3(.65,1.,1.18),high);
return float4(tint*env,high);
"""),-1340,-583,4,P=p,R=ray,Wave=wave,Court=sky,
        **({'Eye':eye,'Leaf':leaf} if hasattr(tide,'arcade') else {}))

    # Seven unequal bays per side. Approximate the curved shafts with a
    # signed lateral offset on the post plane and separate square bases.
    bay = code('Stone bases, lacquer, brass hoops and shaded shaft sides',"""
float2 reach=(float2(3015.,2963.)-sign(R.xy)*P.xy)/max(abs(R.xy),.0001);
float2 hit=P.xz+R.xz*(3500.-sign(R.y)*P.y)/max(abs(R.y),.0001);
float x=hit.x;
float center=x<285. ? (x<-1980. ? (x<-2665.?-2950.:-2380.) : (x<-1180.?-1580.:-780.))
                    : (x<1730.?1350.:(x<2465.?2110.:2820.));
float lateral=(x-center)*max(.58,abs(R.y));
float plinth=1.-smoothstep(184.,191.,hit.y);
float radius=lerp(42.-.005*(hit.y-190.),68.,plinth);
float feather=clamp(3.2+.36*Wave.w,3.2,15.);
float post=(1.-smoothstep(radius-feather,radius+feather,abs(lateral)))*step(reach.y,reach.x);
post*=smoothstep(145.,154.,hit.y)*(1.-smoothstep(742.,804.,hit.y));
float side=saturate(.5+lateral/85.);
float rim=1.-smoothstep(0.,.16,abs(side-.28));
float3 paint=float3(.227,.049,.021)*(.63+.45*(1.-side)+rim*.21);
float3 shade=lerp(paint,float3(.115,.13,.118),plinth);
shade=lerp(shade,float3(.259,.118,.054),1.-smoothstep(6.,14.,abs(hit.y-484.)));
return float4(shade,post);
""",-1350,-197,4,P=p,R=ray,Wave=wave)

    # Approximate the undersides that curl above the surface using a second,
    # parallax-shifted sample of the shared floating-leaf contact field.
    under_uv = code('Upturned leaves','return .5+(P.xy+R.xy*min(18.,2.91/max(.08,R.z)))/6000.;',
                    -1820,260,2,P=p,R=ray)
    under = node('TextureSample',-1460,280,texture=pad,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    graph.wire(under_uv,under,'UVs')
    if tide:
        under = code('Reflected petals and leaf backs',tide.reflected,-1130,360,
                     P=p,Field=under,Cover=(under,'A'))
    mirror = code('Fresnel, current breaks and capillary highlights',"""
float facing=saturate(dot(Eye,Wave.xyz));
float grazing=1.-facing;
float fres=.066+.227*grazing+.66*pow(grazing,4.);
float3 farRGB=lerp(Sky.rgb,Bay.rgb,Bay.a);
float3 image=lerp(farRGB,Shore.rgb,Shore.a);
""" + (tide.underside if tide else """float underside=Under.r*(1.-Leaf.r)*smoothstep(.04,.59,grazing);
image=lerp(image,float3(.099,.147,.043),saturate(1.7*underside));
""") + """float occlusion=(1.-.29*Wash.z)*(1.-.73*Leaf.r);
float crest=clamp(1.+3.4*Wave.x+.9*Wave.y,.77,1.2);
float shadow=1.-.42*smoothstep(220.,870.,125.-P.z);
float bright=saturate(.42+Wave.x*5.-Wave.y*3.);
float glint=smoothstep(.056,.108,Wave.x-.57*Wave.y)*(.024+.043*Sky.a);
float wash=smoothstep(.033,.053,abs(Wash.x+Wash.y))*.028;
""" + (tide.rim if tide else """float toe=lerp(33.,44.,smoothstep(83.,116.,P.z));
float seam=1.-smoothstep(.35,4.25,abs(Wash.w-toe-1.5-14.*Wave.x));
float rim=Leaf.g*(.013+.039*bright)+Leaf.b*(.002+.014*bright*bright);
""") + """return shadow*(image*fres*occlusion*crest+float3(.94,.89,.68)*glint
              +float3(.68,.92,.96)*(wash+rim+seam*.015*bright));
""",-793,-420,P=p,Eye=eye,Wave=wave,Wash=wash,Leaf=leaf,Under=under,Shore=shell,Sky=arcade,Bay=bay)
    output(mirror,'EMISSIVE_COLOR')
    depth = code('Turquoise shallows, dappled bed and directional absorption',"""
float facing=saturate(dot(Eye,Wave.xyz));
float2 q=P.xy+28.*Wave.xy;
float mottle=sin(q.y*.0081+sin(q.x*.005))*cos(.0049*q.x+.0032*q.y);
float bank=1.-smoothstep(68.,677.,Wash.w+64.*mottle);
float low=1.-smoothstep(52.,333.,P.z+700.);
float shallow=max(.78*bank,low);
float3 dark=float3(.006,.053,.055);
float3 bright=float3(.042,.149,.096);
float3 water=lerp(dark,bright,shallow);
float caustic=saturate(1.-11.*abs(Wave.x+Wave.y*.75+.024));
float diffuse=(.69+.48*facing+.145*mottle+1.39*Wave.y);
float floorLight=shallow*facing*(.26*caustic*caustic+.13*mottle);
float contact=(.41+.59*smoothstep(34.,120.,Wash.w))*(1.-.65*Leaf.r);
float backing=lerp(1.-.59*Bay.a,.52,Shore.a);
""" + getattr(tide,'diffuse','') + """return water*max(.16,diffuse+floorLight)*contact*backing;
""",-715,63,P=p,Eye=eye,Wave=wave,Wash=wash,Leaf=leaf,Shore=shell,Bay=bay)
    output(depth,'BASE_COLOR')
    output(code('Capillary roughness',"""
return .151+.059*Wash.z+.093*Leaf.r+.24*abs(Wave.y)+.045*smoothstep(3.,21.,Wave.w);
""",-567,389,1,Wash=wash,Leaf=leaf,Wave=wave),'ROUGHNESS')
    graph.scalar(.089,'SPECULAR',847)


if __name__=='__main__':
    make_water('-jinciqingboapply' in u.SystemLibrary.get_command_line().lower())

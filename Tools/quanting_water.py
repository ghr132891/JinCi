"""Nine shallow pools on the water-mirror approach. -JinCiQuantingApply creates a missing material."""
from pathlib import Path
import sys

import unreal as u

sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import surface_materials as graph


def make_water(apply):
    folder, name = '/Game/Quanting', 'QuantingWater'
    path = folder+'/M_'+name
    if not graph.al.does_asset_exist(path):
        assert apply, path
        previous = graph.M, graph.folder, getattr(graph, 'mat', None)
        try:
            graph.M, graph.folder = folder, '/Game/Courtyard'
            graph.start(name)
            graph.mat.set_editor_property('two_sided', False)
            graph.mat.set_editor_property('tangent_space_normal', False)
            _pools()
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
    u.log('JC_QUANTING_WATER apply=%d mat=%s' % (apply, mat.get_path_name()))
    return mat


def _pools(*, reflect_trees=None, stele="", sky_colour="env*float3(.83,.95,1.09)", shore=None,
           wakes=None, reflected_ray=None, pad_contact=None, sky_override=None):
    """Build the common shallow pool graph, with optional nearby reflected scenery."""
    node, code, output = graph.node, graph.code, graph.output
    pos = node('WorldPosition', -4080, -331)
    eye = node('CameraVectorWS', -4080, -693)
    time = node('Time', -4080, 180)
    bounds = node('VectorParameter', -4080, 525, parameter_name='PoolBox',
                  default_value=u.LinearColor(-12650., -6940., 730., 920.))
    cover = node('ScalarParameter', -4080, 782, parameter_name='Reeds', default_value=1.)
    box = code('World centre and half sizes in cm', 'return float4(Origin.xyz,Span);',
               -3680, 591, 4, Origin=bounds, Span=(bounds,'A'))
    # Pool(P, Length, Span) in TempleWalk. Derive the five lily groups
    # from their actual positions. The banks are 43 cm wide and 18.5 cm high.
    lily_frame = code('Nearest flower offset and scaled axis', """
float2 q=P.xy-Box.xy;
float i=clamp(round(q.x/(Box.z*.336)),-2.,2.);
float2 offset=q-Box.zw*float2(i*.336,.56*sin(i*85.));
float phase=i*2.39996323+Box.x*.0021+Box.y*.0037;
float zoom=.88+.1*cos(phase*1.73)+.035*i;
return float4(offset,zoom*float2(cos(phase),sin(phase)));
""", -3540, 989, 4, P=pos, Box=box)
    stems = getattr(shore, 'stems', None) or """
    float2 p=float2(x-612.+36.*k,P.y+6110.-37.*sin(k*2.4));
    reed=max(reed,1.-smoothstep(6.,38.,length(p)));
"""
    loc = code('Five lily groups, corners and the reed beds', """
float2 q=P.xy-Box.xy;
float2 d=Box.zw-abs(q);
float bank=min(d.x,d.y)-21.5;
// Inverse of the instance transform. Pad centres and radii: quanting_lily.PADS.
float zoom=length(LilyFrame.zw);
float2 basis=LilyFrame.zw/zoom;
float2 offset=LilyFrame.xy;
float2 plant=float2(dot(offset,basis),dot(offset,float2(-basis.y,basis.x)))/zoom;
float lily=min(length(plant)-9.,length(plant-float2(5.,20.))-4.);
lily=min(lily,length(plant-float2(-25.,-17.))-13.);
lily=min(lily,length(plant-float2(14.,-29.))-16.);
lily=min(lily,length(plant-float2(37.,10.))-18.);
lily=min(lily,length(plant-float2(-18.,28.))-15.);
lily*=zoom;
float2 corner=(d-float2(95.,92.))/float2(62.,48.);
float reed=1.-smoothstep(.23,1.22,length(corner));
float pad=(1.-smoothstep(30.,75.,length(d-float2(218.,149.))))*step(0.,q.x*q.y);
if(Box.y < -6000.)
{
    // The three inscription pools follow Springs.Tuft and Springs.Pads.
    float hand=abs(Box.x+12650.)<100.?1.:-1.;
    float x=q.x*hand;
    float k=clamp(round((612.-x)/36.),0.,11.);
""" + stems + """
    float r=min(length(float2(x-347.,P.y+6280.)),length(float2(x-114.,P.y+6368.)));
    pad=max(pad,1.-smoothstep(23.,75.,r));
}
return float4(bank,lily,Vegetation*reed,Vegetation*pad);
""", -3190, 542, 4, P=pos, Box=box, LilyFrame=lily_frame, Vegetation=cover)
    large_uv = code('Circulation along the beds', """
return float2(.98*P.y+.21*P.x,.98*P.x-.21*P.y)/float2(938.,1366.)+Sec*float2(.006,-.009);
""", -3610, -550, 2, P=pos, Sec=time)
    small_uv = code('Sheltered crossing ripples', """
return float2(P.x+P.y,P.x-P.y)/468.+Sec*float2(-.017,.023);
""", -3610, -159, 2, P=pos, Sec=time)
    a = graph.sample('Spring_N', -3170, -562, large_uv)
    b = graph.sample('Spring_N', -3170, -155, small_uv)
    ripples = shore.ripples if shore else """float shore=sin(.098*D.x-2.1*Sec+.041*dot(P.yx,flank));
normalSlope+=.009*flank*shore*(1.-smoothstep(2.,173.,D.x));
"""
    if wakes is None:
        wakes = """float age=frac(Sec*.156+frac(Box.x*.0017)+.00081*Box.y);
float delta=D.y-173.*age;
float f=smoothstep(0.,.16,age)*(1.-smoothstep(.52,1.,age));
float ring=sin(.246*delta)*f*(1.-smoothstep(7.,52.,abs(delta)));
float2 offset=LilyFrame.xy;
normalSlope+=.017*ring*offset/max(1.,length(offset));
"""
    wave = code('Surface slope with quiet margins and scattering at stems', """
float pixel=max(length(ddx(P.xy)),length(ddy(P.xy)));
float detail=1.-smoothstep(.5,6.,pixel);
float2 q=P.xy-Box.xy;
float2 toBank=Box.zw-abs(q);
float2 flank=-sign(q)*step(toBank,toBank.yx);
float2 drift=.16*(A.yx+float2(.21,-.21)*A.xy);
drift+=(.022+.044*detail)*float2(B.x+B.y,B.x-B.y);
float2 normalSlope=drift*(.76+.24*smoothstep(0.,145.,D.x));
""" + ripples + wakes + """float stir=sin(dot(P.xy,float2(.083,.176))-2.62*Sec);
normalSlope+=float2(.009,.008)*stir*max(D.z,D.w);
return float4(normalize(float3(normalSlope,1.)),pixel);
""", -2610, 74, 4, P=pos, Box=box, D=loc, LilyFrame=lily_frame, A=a, B=b, Sec=time)
    normal = code('World normal', 'return Wave.xyz;', -449, 700, Wave=wave)
    output(normal, 'NORMAL')
    ray = code('Oblique reflected ray', reflected_ray or """
float3 r=reflect(-Eye,Wave.xyz);
return float3(r.xy,max(.001,r.z));
""", -2180, -330, Eye=eye, Wave=wave)

    # Override sky and courtyard walls together. The tree, stone lip and
    # foreground landmark passes below are shared across editions.
    if sky_override:
        back = sky_override(pos, ray, wave, time, box)
    else:
        sky = node('TextureObject', -2120, -783, texture=u.load_asset('/Game/Detail/Textures/T_Court'),
                   sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
        back = code('Sky above the garden screens', """
float2 uv=float2(.5+atan2(R.y,R.x+.00001)*.15915494,
                 1.-atan2(R.z,max(.001,length(R.xy)))*.63661977);
float lod=clamp(1.3+log2(max(1.,Wave.w)*.51),1.18,4.);
float3 env=Texture2DSampleLevel(Court,CourtSampler,uv,lod).rgb;
float3 colour=""" + sky_colour + """;
float side=sign(R.y);
float y=abs(Box.y)<2000.?2500.:8450.;
float t=(y-side*P.y)/max(.0001,abs(R.y));
float x=P.x+R.x*t;
float h=3.2+R.z*t;
float top=y>3000.?420.:(x<-16800.?344.:278.);
float wall=smoothstep(top+42.,top+48.,h);
float base=1.-smoothstep(74.,83.,h);
float3 plaster=lerp(float3(.276,.278,.233),float3(.075,.082,.081),base);
float coping=smoothstep(top-24.,top-6.,h);
plaster=lerp(plaster,float3(.048,.072,.069),coping);
float width=y>3000.?5000.:14234.;
float centre=y>3000.?-12650.:-17350.;
float visible=(1.-wall)*(1.-smoothstep(width,width+18.,abs(x-centre)));
if(y<3000.) visible*=smoothstep(644.,735.,abs(abs(x+12650.)-3450.));
return lerp(colour,plaster,visible*.84);
""", -1570, -775, P=pos, Wave=wave, Box=box, R=ray, Court=sky)
    if reflect_trees:
        back = reflect_trees(back, pos, box, ray, wave)
    coping = shore.coping if shore else """return float4(lerp(c,float3(.052,.062,.061)+strip*float3(.013,.052,.034),rim),rim);
"""
    foreground = code('Inscription, porch columns and slate coping', """
float3 c=Sky.rgb;
float blur=clamp(.79*Wave.w,2.,13.);
if(Box.y < -6000. && R.y<-.001)
{
    // A stele is 370 by 420 cm at scale .95. Do not reflect the puzzle glyphs.
    float t=(P.y+7874.)/(-R.y);
    float x=abs(P.x+R.x*t-Box.x);
    float z=3.2+R.z*t;
    float mask=1.-smoothstep(-blur,blur,max(x-175.75,z-399.));
    float rim=max(x-146.,abs(z-200.)-167.);
    float3 face=lerp(float3(.019,.085,.073),float3(.139,.139,.121),smoothstep(-4.,5.,rim));
    face+=float3(.22,.116,.031)*(1.-smoothstep(1.,6.,abs(rim)));
""" + stele + """    c=lerp(c,face,mask);
}
if(Box.y>3000. && R.y>.001)
{
    float2 wh=float2(P.x+12650.,3.2)+R.xz*(6394.-P.y)/R.y;
    float shaft=abs(abs(wh.x)-1060.);
    float column=1.-smoothstep(37.-blur,37.+blur,shaft);
    float hall=1.-smoothstep(1310.,1330.,abs(wh.x));
    float3 paint=lerp(float3(.199,.042,.017),float3(.071,.076,.067),1.-smoothstep(267.,281.,wh.y));
    c=lerp(c,paint,column*(1.-smoothstep(788.,800.,wh.y)));
    float frame=smoothstep(747.,762.,wh.y)*(1.-smoothstep(824.,837.,wh.y));
    c=lerp(c,float3(.19,.052,.021),frame*hall);
    float2 stone=float2(P.x+12650.,3.2)+R.xz*(6150.-P.y)/R.y;
    float plinth=1.-smoothstep(-blur,blur,max(stone.y-223.,abs(stone.x)-1310.));
    c=lerp(c,float3(.14,.142,.128),plinth);
}
float2 span=max(0.,Box.zw-21.5-sign(R.xy)*(P.xy-Box.xy))/max(abs(R.xy),.0001);
float z=3.2+R.z*min(span.x,span.y);
float rim=1.-smoothstep(17.,20.,z);
float strip=(1.-smoothstep(1.5,3.1,abs(z-12.)))*step(span.y,span.x);
""" + coping, -1092, -496, 4, P=pos, Box=box, R=ray, Wave=wave, Sky=back,
                      **({'Stone': shore.stone} if shore else {}))
    occlusion = (pad_contact or '1.-smoothstep(-2.,14.,D.y)')
    light = code('Soft meniscus, wet stems and grazing light', """
float ndv=saturate(dot(Eye,Wave.xyz));
float v=1.-ndv;
float fres=.041+.154*v+.64*pow(v,4.);
float dapple=saturate(.42+Wave.x*6.-Wave.y*3.);
float seal=1.-smoothstep(.6,3.3,abs(D.x-.92-12.*Wave.x));
float rim=(1.-smoothstep(.2,2.8,abs(D.y-1.-18.*Wave.y)));
float contact=max(D.z,D.w);
float occlusion=1.-.61*max(contact,""" + occlusion + """);
float crease=pow(saturate(.4+Wave.x*7.-Wave.y*5.),5.);
float scatter=(.011*seal+.019*rim+.009*contact*crease)*(.42+dapple);
// Trace soft ellipsoids for the corolla and the smaller green bud. Restrict
// them to low viewing distances to keep silhouettes stable across groups.
float3 reflected=Image.rgb;
float range=length(LilyFrame.xy);
if(range<108. && Wave.w<3.)
{
    float zoom=length(LilyFrame.zw);
    float2 bud=5.*LilyFrame.zw+20.*float2(-LilyFrame.w,LilyFrame.z);
    float3 up=float3(R.xy/12.5,R.z/5.4);
    float3 c=float3(-LilyFrame.xy/(12.5*zoom),7.1/5.4);
    float d=length(c-up*max(0.,dot(c,up))/dot(up,up));
    float visibility=(1.-smoothstep(68.,108.,range))*(1.-smoothstep(.8,3.,Wave.w));
    float petals=1.-smoothstep(.61,1.22,d);
    float3 underside=lerp(float3(.18,.19,.055),float3(.64,.32,.25),smoothstep(.04,.84,d));
    reflected=lerp(reflected,underside,.86*visibility*petals);
    up=float3(R.xy/3.7,R.z/5.3);
    c=float3((bud-LilyFrame.xy)/(3.7*zoom),10.5/5.3);
    float t=max(0.,dot(c,up))/dot(up,up);
    float sheath=1.-smoothstep(.65,1.29,length(c-up*t));
    float3 tip=lerp(float3(.064,.104,.019),float3(.48,.23,.15),smoothstep(2.14,2.7,t*up.z));
    reflected=lerp(reflected,tip,.91*visibility*sheath);
}
return reflected*fres*occlusion*clamp(1.+1.69*Wave.x+.83*Wave.y,.8,1.15)
       +float3(.67,.88,.79)*(scatter+.011*crease);
""", -484, -279, Eye=eye, Wave=wave, Image=foreground, D=loc, R=ray, LilyFrame=lily_frame)
    output(light, 'EMISSIVE_COLOR')
    floor_uv = code('Refracted silt', """
return (P.xy+(26.+56.*smoothstep(0.,370.,D.x))*Wave.xy)/268.;
""", -2053, 454, 2, P=pos, Wave=wave, D=loc)
    silt = graph.sample('Silt_C', -1627, 461, floor_uv)
    shade = (pad_contact or '1.-smoothstep(-2.,19.,D.y)')
    colour = code('Mineral shallows, deep green and light through ripples', """
float ndv=saturate(dot(Eye,Wave.xyz));
float grain=dot(FloorRGB.rgb,float3(.33,.41,.26));
float low=sin(.012*P.y+.009*P.x)*cos(.014*P.x+2.*grain);
float shallow=1.-smoothstep(50.,347.,D.x+67.*low-43.*grain);
float3 water=lerp(float3(.006,.048,.052),float3(.044,.135,.081),shallow);
float contact=.42+.58*smoothstep(0.,58.,D.x);
contact*=1.-.58*max(max(D.z,D.w),""" + shade + """);
float caustic=pow(saturate(1.-16.*abs(Wave.x-.38*Wave.y+.019)),3.);
float diffuse=.56+.47*ndv+.093*low+.92*Wave.y;
float bed=shallow*(.68*grain+.20*caustic)*ndv;
""" + (shore.bed if shore else "") + """return water*max(.14,diffuse+bed)*contact*(1.-.43*Image.a);
""", -528, 220, P=pos, Eye=eye, D=loc, Wave=wave, Image=foreground, FloorRGB=silt,
                  **({'Sediment': (silt, 'A')} if shore else {}),
                  **({'Relief': shore.relief, 'Box':box} if getattr(shore,'relief',None) else {}))
    output(colour, 'BASE_COLOR')
    output(code('Quiet edges', """
return .151+.05*(1.-smoothstep(0.,63.,D.x))+.15*max(D.z,D.w)+.036*smoothstep(1.,12.,Wave.w);
""", -443, 532, 1, Wave=wave, D=loc), 'ROUGHNESS')
    output(code('Sheltered highlights near the floating leaves', """
return .013+.061*smoothstep(-1.,13.,D.y);
""", -443, 904, 1, D=loc), 'SPECULAR')


if __name__ == '__main__':
    make_water('-jinciquantingapply' in u.SystemLibrary.get_command_line().lower())

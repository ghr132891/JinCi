"""Material for the nine pools. Reuse the Xili foreground, replace the old sky panorama."""
from pathlib import Path
import sys
import unreal as u
sys.path.insert(0,str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import xili_import as base
import surface_materials as g
from lanxiu_sky import PLANE, SHEAR, VEIL


def reflection(p,ray,wave,time,box):
    field=u.load_asset('/Game/Lanxiu/T_LanxiuField')
    assert field and not field.get_editor_property('srgb')
    # A half-float table is bound at runtime. Use the same linear sampler
    # type as other data textures and avoid streaming the old panorama.
    profile=g.node('TextureObjectParameter',-2670,-2210,parameter_name='RangeProfile',
                   texture=u.load_asset('/Game/Courtyard/Textures/T_Limestone_C'),
                   sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    weather=g.node('TextureObject',-3210,-2290,texture=field,
                   sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    plane=g.code('Intersect cloud deck at 460 metres',"""
return P.xyz+R.xyz*((46000.-P.z)/max(.058,R.z));
""",-4030,-1870,P=p,R=ray)
    uv=g.code('Shared high wind',PLANE,-3760,-1870,2,P=plane,Sec=time)
    shear=g.code('Shared shear',SHEAR,-3480,-2110,2,U=uv,Sec=time)
    # Filter the rapidly moving, grazing samples. Keep time and coordinates
    # identical to M_LanxiuVeil, including the cross-current transform.
    def sample(st,y):
        return g.code('Ripple footprint',"""
float px=max(length(ddx(ST.xy)),length(ddy(ST.xy)))*1024.;
float mip=clamp(log2(max(1.,px))+.18,1.25,5.1);
return Texture2DSampleLevel(Field,FieldSampler,ST.xy,mip).rgb;
""",-3010,y,ST=st,Field=weather)
    view=g.code('Looking from the sky down to the pool','return -R.xyz;',-2970,-1250,R=ray)
    veil=g.code('Reflected morning cloud',VEIL,-2660,-1550,4,
                Eye=view,Mass=sample(uv,-1860),Curls=sample(shear,-1570))
    back=g.code('Parallax of the three western ridges',"""
float3 d=normalize(R.xyz);
float3 clear=lerp(float3(.372,.454,.52),float3(.134,.248,.368),smoothstep(.045,.85,d.z));
float3 colour=lerp(clear,Cloud.rgb,Cloud.a);
float planar=max(.0001,length(d.xy));
float slope=d.z/planar;
[branch] if (slope<.43)
{
    float2 dir=d.xy/planar;
    float angle=atan2(dir.y,dir.x);
    float2 q=P.xy-float2(-11700.,0.);
    float lateral=dir.x*q.y-dir.y*q.x;
    float along=dot(dir,q);
    float blur=.0016+.0035*smoothstep(.8,10.,Wave.w);
    // One row per actual crest. First approximate the intersection on a
    // cylinder, then correct its azimuth using the local radius.
    [unroll] for(int layer=2;layer>=0;--layer)
    {
        float radius=41600.+23100.*layer;
        float row=(layer+.5)/3.;
        float az=angle+asin(clamp(lateral/radius,-.99,.99));
        float u=(1280.*saturate(.5+az/5.52)+.5)/1281.;
        float guess=Texture2DSampleLevel(Profile,ProfileSampler,float2(u,row),0.).r*radius;
        az=angle+asin(clamp(lateral/max(1.,guess),-.99,.99));
        u=(1280.*saturate(.5+az/5.52)+.5)/1281.;
        float3 samplePoint=Texture2DSampleLevel(Profile,ProfileSampler,float2(u,row),0.).rgb;
        float r=radius*samplePoint.r;
        float run=max(1.,sqrt(max(0.,r*r-lateral*lateral))-along);
        float horizon=(samplePoint.g*radius-P.z)/run;
        float mask=smoothstep(-blur,blur,horizon-slope);
        float height=saturate(slope/max(.001,horizon));
        float3 pine=lerp(float3(.086,.151,.126),float3(.221,.303,.368),.5*layer);
        pine+=float3(.064,.053,.029)*(samplePoint.b-.45);
        float3 ridge=lerp(pine,float3(.29,.367,.412),.46*(1.-height));
        colour=lerp(colour,ridge,mask);
    }
}
return colour;
""",-2230,-1590,P=p,R=ray,Wave=wave,Cloud=veil,Profile=profile)

    return g.code('Court end walls and openings in reflected space',"""
// The pools lie in one of three rectangles. The first boundary along the
// reflected ray determines which wall can hide the western hills.
float3 colour=Sky.rgb;
float2 signDir=step(0.,R.xy);
bool axis=abs(Box.y)<2000.;
float hand=Box.y>0.?1.:-1.;
float2 lo=axis?float2(-31600.,-2500.):float2(-17650.,hand>0.?2500.:-8450.);
float2 hi=axis?float2(-6310.,2500.):float2(-7650.,hand>0.?8450.:-2500.);
float2 exitAt=lerp(lo,hi,signDir);
float2 run=(abs(exitAt-P.xy)-39.)/max(abs(R.xy),.0001);
bool end=run.x<run.y;
float dist=min(run.x,run.y);
float x=P.x+R.x*dist;
float z=3.2+R.z*dist;
bool middle=!end && abs(exitAt.y)<3000.;
float lengthRun=end?(axis?5000.:5950.):10000.;
float first=end?lo.y:-17650.;
float cap=end?(axis?(R.x>0.?648.:565.):389.):420.;
float opening=0.;
if(middle)
{
    float gate=abs(abs(x+12650.)-3450.);
    opening=1.-smoothstep(682.,718.,gate);
    cap=x<-16800.?344.:(x<-9900.?278.:338.);
    first=x<-16800.?-31600.:(x<-9900.?-15400.:-8500.);
    lengthRun=x<-16800.?14800.:(x<-9900.?5500.:2190.);
}
float projected=end?P.y+R.y*dist:x;
float blur=clamp(.0021*dist+.43*Wave.w,3.,18.);
float pillarDist=abs(frac((projected-first)/lengthRun*floor(lengthRun/650.+.5))-.5);
float post=1.-smoothstep(.047,.059+.0012*blur,pillarDist);
float fade=1.-smoothstep(cap+39.-blur,cap+39.+blur,z);
float sunlight=end?signDir.x:signDir.y;
float3 lime=lerp(float3(.112,.121,.132),float3(.308,.274,.221),sunlight);
lime*=1.-.21*post;
float3 wetStone=float3(.067,.081,.077);
float3 plaster=lerp(wetStone,lime,smoothstep(76.-blur,76.+blur,z));
float3 cedar=lerp(float3(.092,.047,.034),float3(.055,.074,.07),smoothstep(cap-8.,cap+3.,z));
plaster=lerp(plaster,cedar,smoothstep(cap-21.-blur,cap-21.+blur,z));
return lerp(colour,plaster,.91*fade*(1.-opening));
""",-1610,-780,P=p,R=ray,Wave=wave,Box=box,Sky=back)

flags=u.SystemLibrary.get_command_line().lower().split()
path='/Game/Yunbo/M_YunboWater'
if not g.al.does_asset_exist(path) or '-jinciyunborebuild' in flags:
    assert '-jinciyunboapply' in flags
    g.M,g.folder='/Game/Yunbo','/Game/Courtyard'
    g.start('YunboWater')
    g.mat.set_editor_property('two_sided',False)
    base.water(sky_override=reflection)
    g.finish()
mat=u.load_asset(path)
assert not mat.get_editor_property('tangent_space_normal')
assert not mat.get_editor_property('two_sided')
nodes=g.mel.get_material_expressions(mat)
codes=[n.get_editor_property('code') for n in nodes if isinstance(n,u.MaterialExpressionCustom)]
for marker in [PLANE,SHEAR,VEIL,'46000.-P.z','ProfileSampler','root.x=-10080.', 'ReliefSampler',
               'refract(', 'toSeam','padNormal','nearTuft','pillarDist']:
    assert sum(marker in src for src in codes)==1,marker
assert not any('CourtSampler' in src for src in codes)
assert 'RangeProfile' in map(str,g.mel.get_texture_parameter_names(mat))
assert 'PoolBox' in map(str,g.mel.get_vector_parameter_names(mat))
assert 'Reeds' in map(str,g.mel.get_scalar_parameter_names(mat))
u.log(f'JC_YUNBO_ASSET mat={mat.get_name()} nodes={len(nodes)}')

"""Suhen. Opaque, shallow running water in the three channels at the mountain gate."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import surface_materials as g
import baiyin_water

# Channel = centre X, half-width, ink count, mineral load. All distances in cm.
_WAVE = """
float dx=P.x-Channel.x;
float edgeDist=max(0.,min(Channel.y-abs(dx),2465.-abs(P.y)));
float pixel=length(fwidth(P.xy));
float detail=1.-smoothstep(1.4,9.,pixel);
float2 slope=Broad.xy*.145+Fine.yx*(.055+.077*detail);
float returnWave=sin(edgeDist*.42+.053*P.y-3.25*Sec+1.6*Broad.y);
float bank=1.-smoothstep(1.,40.,edgeDist);
slope.x+=sign(dx)*bank*(.019*returnWave*detail+.061*exp(-.54*edgeDist));
slope.y+=.013*sin(.161*(P.y-21.*Sec)+.034*dx+1.7*Broad.x);
slope*=lerp(.28,1.,detail);
return float4(normalize(float3(slope,1.)),pixel);
"""

_INK = """
// Nearest of the 2, 5 and 9 original marks. Keep the envelope inside each
// 135 cm cell. The internal filaments move against the +Y surface current.
float j=clamp(floor((P.y+60.*Channel.z)/135.+.5),0.,Channel.z-1.);
float cy=135.*j-60.*Channel.z;
float phase=j*2.43+Channel.z;
float y=P.y-cy;
float seed=frac((j+Channel.z*.43)*.61803);
float lean=.32*sin(phase*2.1);
float spread=lerp(.79,1.52,seed);
float upstream=y+Sec*16.;
float wandering=spread*(7.*sin((.035+.024*seed)*y+phase)+4.5*sin(.117*upstream+phase))+lean*y;
float x=P.x-Channel.x-(23.+15.*Channel.w)*sin(cy)-wandering+15.*Wave.x;
float fade=1.-smoothstep(39.,66.,abs(y));
float advect=y+7.*sin(Sec*.88+phase);
float tip=saturate((advect+59.)/108.);
float width=(5.7+6.2*Channel.w+2.1*sin(phase))*(.43+sin(tip*3.14159));
float swirl=sin(.158*upstream+phase+.14*x);
float offset=x+swirl*3.6+11.5*Curl.x+4.*sin(.054*x+.11*upstream+phase);
float branch=1.-smoothstep(.0,3.,abs(offset+spread*7.3+6.*sin(.09*upstream+phase)));
float radius=abs(offset)/max(1.,width);
float filaments=.5+.5*sin(.95*offset+.081*upstream+2.9*Curl.y);
float body=(1.-smoothstep(.13,1.5,radius))*(.81+.19*swirl);
float wisp=1.-smoothstep(1.3,4.5,abs(offset-1.38*width-3.1*sin(.09*upstream)));
float veil=(1.-smoothstep(.02,2.7,radius))*.38;
float resolved=1.-smoothstep(.73,3.2,Wave.w);
float threads=lerp(.9,.56+.57*filaments,resolved);
return saturate((body*threads+veil+(.48*wisp+.34*branch)*resolved)*fade*smoothstep(-61.,-11.,advect)
                *(1.-smoothstep(20.,68.,advect)*.86));
"""

_BED = """
// Approximate the same 36 cm sloping trough used by the walkable ramp.
float dx=P.x-Channel.x;
float edgeDist=max(0.,min(Channel.y-abs(dx),2465.-abs(P.y)));
float depth=min(30.,.6*edgeDist);
float clear=1.-Channel.w;
float face=saturate(dot(Eye,Wave.xyz));
float mineral=saturate(.42+1.7*(FloorRGB.g-.38)+.37*(Sediment-.48));
float shallow=1.-smoothstep(1.,30.,depth);
float3 sand=lerp(float3(.072,.085,.059),float3(.224,.19,.112),mineral);
float3 deep=lerp(float3(.006,.021,.023),float3(.011,.067,.056),clear);
// Four nearest lattice centres. Vary axes, burial and silt cover by cell.
float2 q=BedUV*float2(7.15,8.67);
float2 cell=floor(q);
float gravel=0.;
[unroll] for (int k=0;k<4;++k)
{
    float2 id=cell+float2(k%2,k/2);
    float3 h=frac(id.xyx*float3(.1031,.1030,.0973));
    h+=dot(h,h.yzx+33.33);
    h=frac((h.xxy+h.yzz)*h.zyx);
    float2 v=q-id-(h.xy-.5)*.55;
    v.x+=v.y*(h.y-.5)*.83;
    v/=float2(.17+.19*h.z,.12+.21*h.x);
    float r2=dot(v,v);
    float grain=(1.-smoothstep(.51,1.46,r2))*(.38+.64*h.z);
    gravel+=grain*(.98*h.y-.49+.59*v.x+.42*v.y)-.23*(1.-smoothstep(.7,2.24,r2));
}
float sharp=1.-smoothstep(1.,5.,Wave.w);
sand*=1.+gravel*sharp*(.4+.78*clear);
float3 body=lerp(deep,sand,(.074+.53*shallow+.54*clear*clear)*(.39+.61*face));
float web=pow(saturate(1.-abs(17.*(Wave.x+.67*Wave.y))),4.);
body*=.82+.34*mineral+(.10+.4*clear)*web*smoothstep(.18,.85,face);
float contact=.44+.56*smoothstep(0.,28.,edgeDist);
return lerp(body,float3(.003,.008,.013),Ink*.94)*contact;
"""

_REFLECT = """
float2 uv=float2(.5+atan2(R.y,R.x+.00001)*.15915494,
                 1.-atan2(R.z,max(.001,length(R.xy)))*.63661977);
float3 env=Texture2DSampleLevel(Court,CourtSampler,uv,clamp(1.4+log2(max(1.,Wave.w)),1.4,5.)).rgb;
float3 sky=lerp(float3(.29,.392,.463),env*float3(.84,.94,1.09),.24);
float t=(2500.-sign(R.y)*P.y)/max(abs(R.y),.0001);
float h=R.z*t-6.;
float3 wall=lerp(float3(.055,.068,.067),float3(.237,.238,.19),smoothstep(68.,88.,h));
wall=lerp(wall,float3(.037,.055,.051),smoothstep(306.,340.,h));
return lerp(wall,sky,smoothstep(382.,399.,h));
"""

_LIGHT = """
float edgeDist=max(0.,min(Channel.y-abs(P.x-Channel.x),2465.-abs(P.y)));
float v=1.-saturate(dot(Eye,Wave.xyz));
float fres=.038+.093*v+.69*pow(v,4.);
float lip=(125.-sign(R.x)*(P.x-Channel.x))/max(.0001,abs(R.x));
float height=lip*R.z;
float blur=clamp(Wave.w*.76,.82,6.);
float3 slate=lerp(float3(.041,.05,.049),float3(.255,.16,.061),
    smoothstep(7.,9.,height)*(1.-smoothstep(9.,11.,height))*(1.-smoothstep(511.,521.,abs(P.y+lip*R.y))));
float3 reflected=lerp(slate,Sky,smoothstep(9.5-blur,9.5+blur,height));
float seal=1.-smoothstep(.18,1.68,abs(edgeDist-1.2+6.*Wave.x));
float glints=pow(saturate(.38+Wave.y*6.3-Wave.x*4.),5.);
float occlusion=.29+.71*smoothstep(.2,21.,edgeDist);
return reflected*fres*(1.-.22*Channel.w)*occlusion*(1.-Ink*.73)*(1.+Wave.y*1.3)
    +float3(.74,.9,.82)*(.013*seal+.028*glints)*(1.-.58*Ink);
"""


def build():
    g.M='/Game/Suhen'
    g.folder='/Game/Courtyard'
    g.start('SuhenWater')
    g.mat.set_editor_property('two_sided',False)
    g.mat.set_editor_property('tangent_space_normal',False)
    p=g.node('WorldPosition',-3700,-400)
    eye=g.node('CameraVectorWS',-3700,-680)
    sec=g.node('Time',-3700,380)
    bounds=g.node('VectorParameter',-3700,30,parameter_name='Channel',
                  default_value=u.LinearColor(-27900.,109.,2.,0.))
    channel=g.code('Trough centre, width, traces, load','return float4(Info,Load);',
                   -3350,-80,4,Info=bounds,Load=(bounds,'A'))
    def normal(label,expr,y):
        uv=g.code(label,'return '+expr+';',-3250,y,2,P=p,Sec=sec)
        return g.sample('Spring_N',-2910,y,uv)
    a=normal('Run downstream','float2(P.x/198.,(P.y-23.*Sec)/346.)',260)
    b=normal('Ripples across the run','float2(P.y-17.*Sec,P.x+4.*Sec)/83.',610)
    curl=normal('Ink moving upstream','float2(P.x,P.y+16.*Sec)/64.',960)
    wave=g.code('Reflected ripples at the lip',_WAVE,-2500,285,4,P=p,Sec=sec,Channel=channel,Broad=a,Fine=b)
    g.output(g.code('World normal','return Wave.xyz;',-510,1090,Wave=wave),'NORMAL')
    ink=g.code('Suspended ink against current',_INK,-1920,896,1,P=p,Wave=wave,Channel=channel,Sec=sec,Curl=curl)
    bottom=g.code('Snell offset to sloping bed',"""
float depth=clamp(.6*(Channel.y-abs(P.x-Channel.x)),0.,30.);
float3 d=refract(-Eye,Wave.xyz,.7502);
return (P.xy+depth*(d.xy/max(.55,-d.z)+1.62*Wave.xy))/113.;
""",-2040,330,2,Eye=eye,Wave=wave,Channel=channel,P=p)
    silt=g.sample('Silt_C',-1620,330,bottom)
    base=g.code('Stone bed and turbid water',_BED,-920,267,P=p,Wave=wave,Eye=eye,Ink=ink,Channel=channel,
                FloorRGB=silt,Sediment=(silt,'A'),BedUV=bottom)
    g.output(base,'BASE_COLOR')
    ray=g.code('Broken reflection','float3 r=reflect(-Eye,Wave.xyz); return float3(r.xy,max(.001,r.z));',
               -2400,-400,Eye=eye,Wave=wave)
    def texture(path,x,y):
        return g.node('TextureObject',x,y,texture=u.load_asset(path),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
    sky=g.code('Sky and flanking walls',_REFLECT,-1920,-580,P=p,R=ray,Wave=wave,
               Court=texture('/Game/Detail/Textures/T_Court',-2530,-880))
    # Reuse the existing eight-azimuth cypress projection, with the first three
    # trees on either side of the gate, water at -6 and roots at -2.
    _,marker,tail=baiyin_water._TREES.partition('    root=float2(root.x+hand*91.')
    assert marker and '(5.2+R.z*t)' in tail
    trees="""
float3 result=Sky.rgb;
float hand=R.y>0.?1.:-1.;
float base=Channel.x>-25500.?1.:0.;
[unroll] for(int i=0;i<2;++i)
{
    float nTree=base+float(i);
    float2 root=nTree==0.?float2(-28730.,1710.):nTree==1.?float2(-26124.,1855.):float2(-23530.,1587.);
"""+marker+tail.replace('(5.2+R.z*t)','(-4.+R.z*t)')
    canopy=g.code('Old cypresses at gate',trees,-1310,-740,P=p,R=ray,Wave=wave,Sky=sky,Channel=channel,
                  Eye=g.node('CameraPositionWS',-1970,-1030),Atlas=texture('/Game/Baiyin/T_BaiyinCypress',-1980,-1360))
    g.output(g.code('Edge glints and bronze trim',_LIGHT,-750,-410,Eye=eye,Wave=wave,R=ray,
                    P=p,Sky=canopy,Ink=ink,Channel=channel),'EMISSIVE_COLOR')
    g.output(g.code('Ripple roughness','return .164+.058*smoothstep(.75,6.,Wave.w);',-510,605,1,Wave=wave),'ROUGHNESS')
    g.scalar(.063,'SPECULAR',830)
    g.finish()


if __name__=='__main__':
    apply='-jincisuhenapply' in u.SystemLibrary.get_command_line().lower().split()
    path='/Game/Suhen/M_SuhenWater'
    if not g.al.does_asset_exist(path):
        assert apply,path
        build()
    mat=u.load_asset(path)
    assert mat and not mat.get_editor_property('two_sided') and not mat.get_editor_property('tangent_space_normal')
    assert 'Channel' in map(str,g.mel.get_vector_parameter_names(mat))
    nodes=g.mel.get_material_expressions(mat)
    texts={n.get_editor_property('code').strip() for n in nodes if isinstance(n,u.MaterialExpressionCustom)}
    for fragment in (_WAVE,_INK,_REFLECT,_BED,_LIGHT):
        assert fragment.strip() in texts
    assets={n.get_editor_property('texture').get_name() for n in nodes
            if isinstance(n,(u.MaterialExpressionTextureSample,u.MaterialExpressionTextureObject))}
    assert assets=={'T_Court','T_BaiyinCypress','T_Silt_C','T_Spring_N'}
    u.log('JC_SUHEN_WATER apply=%d expressions=%d textures=%d' % (apply,len(nodes),len(assets)))

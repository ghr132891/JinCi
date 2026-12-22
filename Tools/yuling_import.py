"""Local reflection and decaying capillary waves in the upper chime bowl."""
from pathlib import Path
import sys
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
import surface_materials as g

apply='-jinciyulingapply' in u.SystemLibrary.get_command_line().lower().split()
g.M='/Game/Yuling'
path=g.M+'/M_Yuling'
# UV0 is measured in centimetres from the basin centre. Trace a reflected
# sightline against the moving lip, body and clapper, without a scene capture.
surface="""
float2 q=LocalXY;
float r=length(q);
float2 radial=q/max(1.,r);
float age=max(0.,Beat.y);
float t=Beat.z;
float2 noise=Grain.gb-.45;
float d=r-68.*age+.35*sin(.23*q.y);
float pulse=exp(-.009*d*d-1.03*age)*smoothstep(.0,.06,age);
float outer=smoothstep(70.,76.,r);
float2 surfaceGrad=radial*(.047*pulse*sin(.82*d)+.0027*sin(.45*r+t)+.053*outer);
surfaceGrad+=.003*sin(q.yx*.32+float2(1.,-1.7)*t)+.002*cos(q.xy*.8-t*.65);
float3 normal=normalize(float3(surfaceGrad,1.));
float3 ray=reflect(-ViewDir,normal);
float fres=pow(1.-saturate(dot(normal,ViewDir)),4.);
float3 teal=float3(.003,.028,.026);
float3 bed=lerp(teal,float3(.062,.094,.052),saturate(.18+noise.x*2.+.18*sin(q.x*.106+q.y*.13)));
float2 env=ray.xy/max(.12,ray.z);
float canopy=saturate(.58+.33*sin(env.x*8.+env.y*2.)+.28*cos(env.y*14.)+.12*sin(40.*env.x+21.*env.y));
float3 sky=lerp(float3(.019,.048,.042),float3(.228,.376,.482),canopy);
float beam=1.-smoothstep(.025,.07,abs(ray.y-.31));
sky=lerp(sky,float3(.083,.035,.019),beam*.78);
float3 c=lerp(bed,sky,.18+.66*fres);
float3 sunlight=normalize(float3(-.6,.19,.8));
float glint=pow(saturate(dot(ray,sunlight)),135.);
c+=float3(1.,.9,.68)*glint*.27;
// Rotate the reflected ray back around the real suspension pin.
float sn=Beat.x,cs=sqrt(saturate(1.-sn*sn));
float3 o=float3(cs*q.x-164.*sn,q.y,-sn*q.x-164.*cs);
float3 v=float3(cs*ray.x+sn*ray.z,ray.y,-sn*ray.x+cs*ray.z);
float3 gold=float3(.569,.305,.068), verdigris=float3(.018,.086,.073);
float nearHit=10000.;
float3 metal=0.;
[unroll] for(int i=0;i<2;++i)
{
    float z0=i==0 ? -112. : -94.;
    float z1=i==0 ? -94. : -49.;
    float slope=i==0 ? -.44 : -.154;
    float R=(i==0 ? 36. : 28.)+slope*(o.z-z0);
    float a=dot(v.xy,v.xy)-slope*slope*v.z*v.z;
    float b=dot(o.xy,v.xy)-slope*R*v.z;
    float det=b*b-a*(dot(o.xy,o.xy)-R*R);
    float depth=(-b-sqrt(max(0.,det)))/(abs(a)<.00001 ? .00001 : a);
    float3 h=o+depth*v;
    if(det>0. && depth>.0 && depth<nearHit && h.z>=z0 && h.z<=z1)
    {
        nearHit=depth;
        float2 side=normalize(h.xy);
        float w=h.z+.8*cos(8.*atan2(side.y,side.x))*saturate((-h.z-90.)*.05);
        float ridges=min(min(abs(w+110.),abs(w+103.)),min(abs(w+83.),abs(w+61.)));
        float stud=length(float2(frac(atan2(side.y,side.x)*2.54648+.5)-.5,(w+73.)*.064));
        float trim=max(1.-smoothstep(1.,2.4,ridges),1.-smoothstep(.22,.36,stud));
        float light=.52+.41*side.x-.2*side.y+.08*sin(w);
        metal=lerp(verdigris,gold,trim)*light;
    }
}
// The aperture is visible from below. Leave it dark inside the brass rim.
float lip=(-112.-o.z)/max(.001,v.z);
float2 under=o.xy+lip*v.xy;
float mr=length(under);
if(lip>0. && lip<nearHit && mr<36.)
{
    nearHit=lip;
    metal=lerp(float3(.019,.012,.008),gold*.62,smoothstep(30.,34.,mr));
}
float3 ball=o+float3(0.,0.,129.);
float tc=-dot(ball,v);
float3 offset=ball+v*tc;
if(tc>0. && tc<nearHit && dot(offset,offset)<36.)
{
    nearHit=tc;
    metal=gold*(.26+.67*saturate(.5+.11*offset.x));
}
c=lerp(c,metal,nearHit<9999. ? .78 : 0.);
float crest=pow(saturate(.5+.5*cos(.82*d)),4.);
c+=float3(.17,.23,.20)*pulse*crest;
c*=1.-.64*smoothstep(65.,76.,r);
return c;
"""
if not g.al.does_asset_exist(path):
    assert apply,path
    g.start('Yuling')
    g.mat.set_editor_property('two_sided',False)
    uv=g.node('TextureCoordinate',-1330,-230)
    eye=g.node('CameraVectorWS',-1330,40)
    beat=g.node('VectorParameter',-1330,310,parameter_name='Echo',default_value=u.LinearColor(0.,4.,0.,0.))
    g.folder='/Game/Courtyard'
    tile=g.code('Basin stone scale','return P/112.;',-1630,-630,2,P=uv)
    grain=g.sample('Limestone_C',-1280,-620,tile)
    base=g.code('Delayed chime and wave front',surface,-740,-275,LocalXY=uv,ViewDir=eye,Beat=beat,Grain=grain)
    g.output(base,'BASE_COLOR')
    g.output(g.code('Sky through eaves','return Color*.38;',-378,90,Color=base),'EMISSIVE_COLOR')
    g.scalar(.16,'ROUGHNESS',330)
    g.scalar(.33,'SPECULAR',500)
    g.finish()
mat=u.load_asset(path)
nodes=g.mel.get_material_expressions(mat)
assert any(isinstance(n,u.MaterialExpressionCustom) and n.get_editor_property('code')==surface for n in nodes)
assert any(isinstance(n,u.MaterialExpressionVectorParameter) and str(n.get_editor_property('parameter_name'))=='Echo' for n in nodes)
for pin in ('BASE_COLOR','EMISSIVE_COLOR','ROUGHNESS','SPECULAR'):
    assert g.mel.get_material_property_input_node(mat,getattr(u.MaterialProperty,'MP_'+pin))
u.log(f'JC_YULING_OK apply={int(apply)} profiles=2 parameter=Echo')

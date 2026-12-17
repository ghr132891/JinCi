"""Yishi. Refracted limestone, shallow-water light and reflection of the actual brass trim."""
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0, str(Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'))
import wenjin_water as pool
from yingling_water import g, install

# A shallow lip keeps the lookup on the inside of the four banks.
RAY = """
float2 gap=Box.zw-abs(P.xy-Box.xy);
float shore=max(0.,min(gap.x,gap.y));
float h=.45+13.*smoothstep(0.,91.,shore);
float3 dir=refract(-Eye,normalize(float3(Wave.xy*2.45,Wave.z)),.7502);
float2 shift=dir.xy*(h/max(.50,-dir.z));
return Box.xy+clamp(P.xy-Box.xy+shift,-Box.zw,Box.zw);
"""

BED = """
float2 gap=Box.zw-abs(P.xy-Box.xy);
float edge=max(0.,min(gap.x,gap.y));
float facing=saturate(dot(Eye,Wave.xyz));
float sediment=saturate(.5+2.55*(Silt.g-.43)+.69*(Dust-.5));
float depth=smoothstep(0.,91.,edge+5.*(sediment-.5));
// Maintain the existing stagger and mineral scale. Filter each axis separately
// so a receding row of slabs does not wash out the lengthwise joints.
float2 cm=BedXY+.55*float2(sediment-.5,Dust-.5);
float2 halfPixel=max(.06,.48*fwidth(cm));
float2 tile=cm/float2(82.,56.);
tile.x+=frac(.5*floor(tile.y));
float tint=frac(52.982*frac(dot(floor(tile),float2(.06711,.005837))));
float2 joint=abs(frac(tile+.5)-.5)*float2(82.,56.);
float width=.32+.36*sediment;
float2 crack=(1.-smoothstep(.09,width+halfPixel,joint))*(1.-smoothstep(1.1,4.,halfPixel));
float seam=max(crack.x,crack.y);
float fringe=(1.-smoothstep(.45,3.9,min(joint.x,joint.y)))*(1.-smoothstep(2.,8.,Wave.w));
float3 stone=lerp(float3(.047,.069,.059),float3(.246,.214,.149),sediment);
stone*=(.81+.36*tint)*(1.-.64*seam);
float moss=(1.-smoothstep(2.,36.,edge))*(.22+.78*smoothstep(.31,.68,sediment));
stone=lerp(stone,float3(.036,.064,.022),saturate(.72*moss+.43*fringe*sediment));
// Interference patterns on the floor follow the wind and crossed swell.
// Keep the high frequency light out of glancing and undersampled views.
float2 q=BedXY-Box.xy+Wave.xy*14.;
float along=dot(q,float2(.839,.544));
float crossWind=dot(q,float2(.497,-.868));
float curve=sin(.033*crossWind-.94*Sec+1.6*Wave.x);
float a=.094*along-3.07*Sec+1.38*curve+.57*sin(.047*along+1.1*Sec);
float b=.145*crossWind-3.72*Sec+.8*sin(.038*along-1.51*Sec);
float c=.227*along+.058*crossWind-4.26*Sec+1.2*curve+.46*sin(b);
// A slower cross-current breaks up the repeating, nearly parallel arcs.
float2 eddy=sin(float2(.073*along+.162*crossWind,.19*along-.098*crossWind)
                 +float2(.84,-1.03)*Sec+float2(curve,.64*sin(a)));
float2 net=sin(float2(a+.77*sin(b),b+.82*sin(c))+.93*eddy)
           +.58*sin(c+float2(.2,1.6)+eddy.yx);
float2 bands=1.-smoothstep(.035,.28+min(.35,Wave.w*.08),abs(net));
float focus=max(bands.x,bands.y)+.74*bands.x*bands.y;
float visible=smoothstep(.08,.54,facing)*(1.-smoothstep(1.35,5.8,Wave.w));
float energy=visible*smoothstep(2.,36.,edge)*(.67+.33*cos(a-b));
stone*=1.+energy*(.92*focus-.17);
// Blue-green absorption increases with distance through the water.
float3 pass=exp2(-float3(1.65,.81,.61)*depth*(1.28-.52*facing));
float3 water=lerp(float3(.009,.078,.072),stone,pass);
float contact=smoothstep(0.,9.+4.*sediment,edge);
return water*(.34+.66*contact)*(.53+.52*facing);
"""

# Along Y the slate rises 1.1 cm above the surface. The inlay starts
# 4.5 cm behind the waterline and its upper edge is 2.3 cm above water.
RIM = """
float2 run=(Box.zw-sign(r.xy)*q)/max(.0001,abs(r.xy));
float heightAtStone=min(run.x,run.y)*r.z;
float atMetal=(run.y+4.5/max(.0001,abs(r.y)))*r.z;
float fade=1.-smoothstep(2.,8.,Wave.w);
float blur=.12+.10*min(5.,Wave.w);
float wall=1.-smoothstep(1.1-blur,1.1+blur,heightAtStone);
float gilt=(1.-smoothstep(2.3-blur,2.3+blur,atMetal))*step(run.y,run.x);
float grain=.5+.5*sin(.69*q.x+.37*q.y+17.*Wave.y);
env=lerp(env,float3(.47,.266,.088)*(.69+.31*grain),gilt*fade);
env=lerp(env,float3(.034,.045,.038),wall);
"""
DOME = pool.DOME[:pool.DOME.index("float dist=min(")] + RIM + pool.DOME[pool.DOME.index("float v=1.-"):]
DOME = DOME.replace("float shade=.38+.62*smoothstep(0.,12.,edge);",
                    "float shade=.31+.69*smoothstep(0.,9.+15.*abs(Wave.x),edge);")
assert pool.DOME.count("float dist=min(")==1 and "gilt*fade" in DOME and "float3 wr=" in DOME

if __name__=='__main__':
    apply='-jinciyishiapply' in u.SystemLibrary.get_command_line().lower().split()
    # Update only our own three custom expressions on an explicit reimport.
    path='/Game/Yishi/M_YishiWater'
    if apply and g.al.does_asset_exist(path):
        mat=u.load_asset(path)
        codes={'Ray to submerged stone': RAY, 'Submerged flagstones': BED, 'Theatre and courtyard': DOME}
        nodes=[n for n in g.mel.get_material_expressions(mat) if isinstance(n,u.MaterialExpressionCustom)
               and n.get_editor_property('description') in codes]
        assert len(nodes)==3 and {n.get_editor_property('description') for n in nodes}==set(codes)
        for node in nodes:
            node.set_editor_property('code',codes[node.get_editor_property('description')])
        assert g.al.save_loaded_asset(mat,False)
    install(apply,
            folder='/Game/Yishi',label='YishiWater',wave=pool.WAVE,bed=BED,dome=DOME,
            lesson=True,ray=RAY,animated_bed=True)

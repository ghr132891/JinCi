"""Worn leaf on Yi Jiang, burnished trims, and the mud under the throne.
Keep these five materials in Lotus and preserve the hall lights and ink pool.
"""
import unreal as u
import surface_materials as graph
from regalia_materials import METAL, FACINGS, gild


FACINGS_LOTUS={
    'Skin':('GoldLeaf',.475,.377,METAL+"""
// Stagger the leaf seams and let the darker clay show through worn islands.
float2 q=float2(p.y+.391*p.x,p.z-.019*p.y)*.112;
q+=.016*sin(.284*p.yz+islands)+.004*cos(1.76*p.zy);
q.x+=.32*cos(floor(q.y+.5)*17.7);
float2 seam=1.-smoothstep(.002,.019,abs(frac(q)-.5));
float ridge=max(seam.x,seam.y)*(1.-smoothstep(.36,2.43,length(fwidth(p))));
float shadow=1.-smoothstep(.038,.21,tone.r);
float scale=1.-smoothstep(368.,478.,p.z);
float exposed=smoothstep(.441,.72,islands+.274*spec)*(.31+.69*scale);
float3 gold=tone*float3(1.025,1.017,.932)*(1.06+.084*islands+.079*spec-.078*ridge);
gold=lerp(gold,tone*float3(.57,.322,.156),exposed);
return float4(gold,.391+.049*ridge+.163*exposed+.083*shadow+.043*spec);
"""),
    'Bronze':('Repousse',.714,.432,METAL+"""
float recess=1.-smoothstep(.054,.386,tone.g);
float worn=smoothstep(.259,.67,islands+.246*spec);
float3 brass=tone*(1.213+.173*islands+.221*spec-.283*worn);
float3 verdigris=brass.g*float3(.353,.697,.617);
brass=lerp(brass,verdigris,worn*(.137+.42*recess));
return float4(brass,.277+.091*recess+.136*worn-.064*spec);
"""),
    'Silk':('GildedSilk',.175,.329,METAL+"""
float2 q=float2(p.y+p.x*.754,p.z+.12*p.x);
float h=sin(.237*q.x+.073*q.y)+.39*cos(.53*q.y);
float twig=abs(sin(.32*q.y+.77*h)+.52*cos(.62*q.x+h*.93));
float stem=(1.-smoothstep(.01,.104,twig))*(1.-smoothstep(.339,1.85,length(fwidth(q))));
float thread=sin(q.y*6.21)*cos(q.x*4.37+.58*sin(q.y*3.17))*focus;
float3 silk=tone*(.861+.14*islands+.069*thread+.277*stem);
return float4(silk,.549-.14*stem+.068*spec);
"""),
    'Lacquer':FACINGS['Lacquer']
}


def mud():
    graph.start('RiverSilt')
    graph.mat.set_editor_property('two_sided',False)
    dye=graph.node('VertexColor',-1960,-560)
    p=graph.node('LocalPosition',-1960,-181)
    time=graph.node('Time',-1960,112)
    n=graph.node('PixelNormalWS',-1960,424)
    v=graph.node('CameraVectorWS',-1960,629)
    # Keep the flow attached to each strand through impact and purification.
    # Earth streaks are deliberately duller and warmer than their edges.
    wave=graph.code('Travelling rills',"""
float3 q=P*.09;
float t=T*1.63;
float h=q.z+sin(.85*q.x+.53*q.y+.55*t)+cos(.71*q.y+.9*t);
float a=cos(h+t);
float b=sin(q.y*1.53+.74*q.x-.41*t+.96*a);
float fine=1.-smoothstep(.35,1.6,length(fwidth(q)));
float froth=sin(h*3.63+q.x*3.93+1.79*b+3.12*t);
float seam=cos(2.3*froth+2.2*h+q.y*2.7+t*1.9);
return float3(a,b,lerp(a*.42,froth*.63+seam*.37,fine));
""",-1480,-174,P=p,T=time)
    clay=graph.code('Dry crust in the lee',"""
return smoothstep(.26,.84,.39*W.x-.27*W.y+.42*W.z+8.*(D.r-D.b));
""",-1056,-383,1,W=wave,D=dye)
    graph.output(graph.code('Black water with ochre',"""
float3 soil=float3(.058,.031,.018);
return lerp(D.rgb*(.87+.16*F.y+.24*F.x+.18*F.z),soil,.66*Dry);
""",-655,-598,D=dye,F=wave,Dry=clay),'BASE_COLOR')
    graph.output(graph.code('Rippled reflection below gold',"""
float3 r=reflect(-V,normalize(N+F*float3(.091,.061,.093)));
float edge=pow(1.-saturate(dot(V,N)),3.);
float row=pow(saturate(.5+.5*cos(12.*atan2(r.y,r.x)+.23*F.z)),14.);
float glint=row*exp(-14.*abs(r.z-.32-.064*F.y));
float door=pow(saturate(dot(r,float3(-.899,.143,.414))),28.);
float roof=pow(saturate(r.z),5.);
float crest=smoothstep(.33,.978,F.z);
float3 cool=float3(.465,.608,.663)*(.36*door+roof*(.056+.22*edge));
float3 gold=float3(.989,.562,.283)*(glint*(.35+.5*edge)+crest*(.026+.084*edge));
return (1.-.76*Dry)*(cool+gold+edge*float3(.064,.09,.11));
""",-670,112,F=wave,N=n,V=v,Dry=clay),'EMISSIVE_COLOR')
    graph.output(graph.code('Sediment gloss',"""
return .214+.047*F.x+.033*F.z+.229*Dry;
""",-610,523,1,F=wave,Dry=clay),'ROUGHNESS')
    graph.scalar(.094,'METALLIC',743)
    graph.scalar(.419,'SPECULAR',866)
    graph.finish()


def finishes(folder,apply):
    assert folder=='/Game/Lotus'
    graph.M=folder
    mats={}
    for channel,entry in {**FACINGS_LOTUS,'Torrent':('RiverSilt',)}.items():
        path=folder+'/M_'+entry[0]
        if not u.EditorAssetLibrary.does_asset_exist(path):
            assert apply,path
            if channel=='Torrent':
                mud()
            else:
                gild(channel,*entry)
        mat=u.load_asset(path)
        assert isinstance(mat,u.Material) and not mat.get_editor_property('used_with_skeletal_mesh')
        mats[channel]=mat
    return mats

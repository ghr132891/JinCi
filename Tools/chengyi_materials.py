"""澄漪 · matte gilded clay, shot silk and a polished black leading wave."""
import unreal as u
import surface_materials as graph
from regalia_materials import METAL, gild
from xuanbo_materials import FACINGS_XUANBO


FACINGS={
    **FACINGS_XUANBO,
    'Skin':('GoldLeaf',.504,.343,METAL+"""
// Keep the beating marks quiet around closed eyes and on finger pads.
// The shoulders, temples and wrists retain patches of dark bole.
float2 sheet=float2(p.y+.36*p.x,p.z-.032*p.y)*.099;
sheet+=.014*sin(.243*p.yz+islands)+.007*sin(1.37*p.zy);
sheet.x+=.41*sin(floor(sheet.y+.5)*15.2);
float2 seam=1.-smoothstep(.002,.021,abs(frac(sheet)-.5));
float fold=max(seam.x,seam.y)*(1.-smoothstep(.32,1.52,length(fwidth(p))));
float face=smoothstep(451.,487.,p.z);
float shadow=1.-smoothstep(.05,.23,tone.r);
float scuff=smoothstep(.356,.76,islands+.35*spec)*(.87-.69*face);
float3 flecked=tone*float3(1.03,1.016,.944)*(1.045+.088*islands+.104*spec-.097*fold);
float3 leaf=lerp(flecked,tone*float3(.47,.292,.134),scuff);
return float4(leaf,.399+.046*face+.044*fold+.18*scuff+.06*shadow+.054*spec);
"""),
    'Silk':('GildedSilk',.097,.305,METAL+"""
// Woven ribs rotate into the rolling fold beside the elbow.
float2 q=float2(p.y+.688*p.x,p.z+.14*p.x);
float h=sin(.237*q.x+.073*q.y)+.39*cos(.53*q.y);
float twig=abs(sin(.32*q.y+.77*h)+.52*cos(.62*q.x+h*.93));
float stem=(1.-smoothstep(.015,.119,twig))*(1.-smoothstep(.33,1.77,length(fwidth(q))));
float thread=sin(q.y*6.21+.78*h)*cos(q.x*4.37+.58*sin(q.y*3.17))*focus;
float damask=sin(.45*q.y+.64*h+.28*q.x);
float3 silk=tone*float3(.87,.907,1.03)*(.892+.115*islands+.126*thread+.061*damask);
silk+=tone*float3(.516,.437,.21)*stem;
return float4(silk,.624-.193*stem+.066*spec+.029*thread);
""")
}


def mud():
    graph.start('RiverSilt')
    graph.mat.set_editor_property('two_sided',False)
    dye=graph.node('VertexColor',-1930,-610)
    pos=graph.node('LocalPosition',-1930,-166)
    time=graph.node('Time',-1930,138)
    normal=graph.node('PixelNormalWS',-1930,410)
    view=graph.node('CameraVectorWS',-1930,623)
    wave=graph.code('Travelling rills',"""
float3 q=P*float3(.073,.083,.067);
float t=T*1.38;
float h=q.z+sin(.75*q.x+.53*q.y+.50*t)+cos(.71*q.y+.76*t);
float a=cos(h+t);
float b=sin(q.y*1.53+.74*q.x-.41*t+.96*a);
float fine=1.-smoothstep(.32,1.45,length(fwidth(q)));
float froth=sin(h*4.31+q.x*2.65+1.89*b+4.1*t);
float seam=cos(2.3*froth+2.2*h+q.y*2.7+t*1.9);
return float3(a,b,lerp(a*.42,froth*.63+seam*.37,fine));
""",-1480,-172,P=pos,T=time)
    clay=graph.code('Fine mud in the wake',"""
// The blue crest pigment marks the polished falls, even during sinking.
float flow=smoothstep(.014,.033,D.b-D.r);
float bank=1.-smoothstep(31.,248.,P.z+W.z*12.);
float layers=sin(.097*P.z+.062*P.y+.32*W.x+sin(P.x*.058));
float load=.29*layers+.26*W.x-.26*W.y+.17*W.z+6.*(D.r-D.b);
float earth=smoothstep(.08,.86,load+.58*bank)*(.49+.51*bank);
return float2(earth*(1.-.93*flow),flow);
""",-1080,-366,2,W=wave,D=dye,P=pos)
    graph.output(graph.code('Black water over clay',"""
float3 earth=float3(.092,.057,.038)*(.86+.21*F.y);
float3 water=D.rgb*(.82+.17*F.y+.18*F.x+.13*F.z);
return lerp(water,earth,.89*Dirt.x);
""",-650,-622,D=dye,F=wave,Dirt=clay),'BASE_COLOR')
    graph.output(graph.code('Window and broken gold reflections',"""
float3 r=reflect(-V,normalize(N+F*float3(.087,.070,.093)));
float edge=pow(1.-saturate(dot(V,N)),3.);
float row=pow(saturate(.5+.5*cos(12.*atan2(r.y,r.x)+.23*F.z)),17.);
float lamp=row*exp(-15.*abs(r.z-.32-.064*F.y));
float sky=pow(saturate(dot(r,float3(-.899,.143,.414))),24.);
float roof=pow(saturate(r.z),5.);
float door=pow(saturate(dot(r,float3(-.622,-.75,.220))),21.);
float crest=smoothstep(.45,.99,F.z);
float3 cool=float3(.498,.661,.775)*(.253*sky+.073*door+roof*(.042+.13*edge));
float3 gold=float3(.941,.742,.527)*(lamp*(.79+.6*edge)+crest*(.043+.119*edge));
float3 rim=edge*float3(.077,.107,.127);
float3 window=float3(.034,.052,.066)*smoothstep(.43,.92,r.z)*(.71+.29*F.x);
return (1.-.78*Dirt.x)*((cool+gold+rim)*(.79+.47*Dirt.y)+window*Dirt.y);
""",-681,116,F=wave,N=normal,V=view,Dirt=clay),'EMISSIVE_COLOR')
    graph.output(graph.code('Suspended sediment',"""
return .276+.023*F.x+.034*F.z+.324*Dirt.x-.081*Dirt.y;
""",-614,528,1,F=wave,Dirt=clay),'ROUGHNESS')
    graph.scalar(.075,'METALLIC',742)
    graph.scalar(.389,'SPECULAR',864)
    graph.finish()

def finishes(folder,apply):
    assert folder=='/Game/Chengyi'
    graph.M=folder
    mats={}
    for channel,entry in {**FACINGS,'Torrent':('RiverSilt',)}.items():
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

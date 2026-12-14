"""Local-space gold leaf, brocade, patinated filigree and wet silt, UE 5.9.

The metal and silk patterns stay on the moving parts. Only the silt flows.
The old Veil materials remain untouched, even in an incomplete checkout.
"""
import unreal as u
import surface_materials as graph

METAL = """
float3 p=P;
float3 vein=p*.167+sin(p.yzx*.195+cos(p.zxy*.102))*.57;
float islands=dot(cos(vein*.89),sin(vein.zxy*.68))*.333;
float3 fleck=p*4.71+.97*sin(p.zxy*.94)+islands;
float focus=1.-smoothstep(1.3,6.3,length(fwidth(fleck)));
float spec=dot(cos(fleck),sin(fleck.yzx*1.56))*.333*focus;
float bloom=smoothstep(.285,.76,islands+.38*spec);
float3 tone=Dye.rgb;
"""
FACINGS = {
    'Bronze':('Repousse',.679,.415,METAL+"""
float3 alloy=tone*(1.17+.129*islands+.24*spec-.265*bloom);
float heavy=1.-smoothstep(.045,.46,tone.g);
float copper=bloom*(.19+.43*heavy);
return float4(lerp(alloy,alloy.g*float3(.38,.784,.717),copper),.299+.137*bloom-.058*spec+.038*heavy);
"""),
    'Skin':('GoldLeaf',.408,.39,METAL+"""
// Small, slightly misregistered patches of overlapping leaf.
float2 uv=float2(p.y+.42*p.x,p.z+.018*p.y)/10.4;
uv+=.007*sin(p.yz*.46)+.0026*sin(p.zy*1.87);
float ridge=1.-smoothstep(0.,.014,abs(frac(uv.y)-.5));
uv.x+=sin(floor(uv.y+.5)*19.)*.23;
ridge=max(ridge,1.-smoothstep(0.,.019,abs(frac(uv.x)-.5)));
ridge*=1.-smoothstep(.44,2.95,length(fwidth(p)));
float body=smoothstep(365.,458.,p.z);
float amount=.049+.04*(1.-body);
float3 leaf=tone*(1.12+amount*islands-.063*ridge+.078*spec-.066*bloom);
return float4(leaf*float3(1.02,.981,.886),.398+.056*bloom+.071*spec+.058*ridge);
"""),
    'Silk':('GildedSilk',.227,.381,METAL+"""
float2 q=float2(p.y+p.x*.683,p.z-p.x*.18);
float h=sin(.52*q.y)+.51*cos(.77*q.x);
float jac=abs(sin(.73*q.x+.97*sin(.39*q.y))+.48*cos(.72*q.y-h*.85));
float weave=cos(q.x*5.2+.89*sin(4.12*q.y))*sin(q.y*6.6);
float stem=(1.-smoothstep(.023,.156,jac))*(1.-smoothstep(.29,1.3,length(fwidth(q))));
float3 silk=tone*(.954+.115*islands+.285*stem+.087*weave*focus);
return float4(silk,.528-.11*stem+.06*spec);
"""),
    'Lacquer':('Hairpin',.187,.413,METAL+"""
float comb=cos(p.x*1.47+p.y*3.27+sin(.17*p.z)+.12*vein.y)*focus;
float stone=smoothstep(.009,.083,tone.g-tone.r);
return float4(tone*(1.+.11*comb+.38*stone+.19*islands+.132*spec),.342+.046*spec-.134*stone);
""")
}


def gild(slot,label,metal,spec,program):
    graph.start(label)
    graph.mat.set_editor_property('two_sided',slot=='Silk')
    paint=graph.node('VertexColor',-1900,-245)
    position=graph.node('LocalPosition',-1900,67)
    finish=graph.code(label,program,-1500,-175,4,P=position,Dye=paint)
    color=graph.node('ComponentMask',-992,-311,r=True,g=True,b=True,a=False)
    gloss=graph.node('ComponentMask',-992,180,r=False,g=False,b=False,a=True)
    graph.wire(finish,color,'')
    graph.wire(finish,gloss,'')
    graph.output(color,'BASE_COLOR')
    graph.output(gloss,'ROUGHNESS')
    graph.scalar(metal,'METALLIC',410)
    graph.scalar(spec,'SPECULAR',534)
    # Soft reflected lamp stripe at a grazing angle. Faint on the face,
    # sharper in the raised metalwork. The room supplies the key light.
    rim={'Skin':.075,'Bronze':.17,'Silk':.088,'Lacquer':.104}[slot]
    edge=graph.code('Light from the altar',"""
float fresnel=pow(1.-saturate(abs(dot(N,V))),3.);
float3 R=reflect(-V,N);
float glow=pow(saturate(dot(R,float3(-.57,-.54,.619))),14.);
return C*(.056+F*(fresnel+.76*glow));
""",-581,-6,C=color,N=graph.node('PixelNormalWS',-946,579),
        V=graph.node('CameraVectorWS',-946,748),F=graph.node('Constant',-948,930,r=rim))
    graph.output(edge,'EMISSIVE_COLOR')
    graph.finish()


def spate():
    graph.start('RiverSilt')
    graph.mat.set_editor_property('two_sided',False)
    dye=graph.node('VertexColor',-1950,-530)
    n=graph.node('PixelNormalWS',-1950,339)
    v=graph.node('CameraVectorWS',-1950,550)
    stream=graph.code('Counterflow and silt ripples',"""
float3 q=P*.083;
float a=q.z+T*2.26+sin(.74*q.y-.46*T)+.5*cos(q.x*1.73);
float b=cos(q.x*.873+q.y*1.17+.41*T+.84*sin(a));
float foam=sin(q.y*3.721+q.x*.956+2.19*b+.93*a+.72*T);
float narrow=cos(foam*3.12+sin(q.z*.89+T)*.782+a*2.);
return float3(sin(a),b,.65*foam+.35*narrow*(1.-smoothstep(.22,1.83,length(fwidth(q)))));
""",-1468,-120,P=graph.node('LocalPosition',-1950,-208),T=graph.node('Time',-1950,39))
    graph.output(graph.code('Suspended earth',"""
float s=smoothstep(.013,.064,D.r-D.b);
return D.rgb*(.924+.19*F.x+.18*F.y+.175*F.z)+float3(.016,.009,.004)*s;
""",-838,-427,D=dye,F=stream),'BASE_COLOR')
    graph.output(graph.code('Broken lantern and skylight reflections',"""
float3 r=reflect(-V,normalize(N+F*float3(.097,.064,.062)));
float grazing=pow(1.-saturate(dot(V,N)),3.);
float lamps=pow(saturate(.5+.5*cos(12.*atan2(r.y,r.x)+.21*F.z)),13.);
float glint=lamps*exp(-16.*abs(r.z-.382-.037*F.y));
float fromDoor=pow(saturate(dot(r,float3(-.898,.157,.41))),28.);
float sky=pow(saturate(r.z),5.);
return float3(1.,.653,.32)*glint*(.26+.48*grazing)
    +float3(.446,.585,.618)*(.32*fromDoor+sky*(.068+.14*grazing))
    +float3(.041,.066,.084)*grazing;
""",-803,-39,N=n,V=v,F=stream),'EMISSIVE_COLOR')
    graph.output(graph.code('Wet channels and mud',"""
float mud=smoothstep(.007,.034,D.r-D.b);
return .209+.067*F.x+.044*F.z+.153*mud;
""",-810,484,1,D=dye,F=stream),'ROUGHNESS')
    graph.scalar(.143,'METALLIC',725)
    graph.scalar(.437,'SPECULAR',870)
    graph.finish()


def paper(folder,apply):
    # Hall and exterior use the same lantern mesh. Only the hall receives
    # this light source. The local origin of each shade lies at mid-height.
    path=folder+'/M_AltarSilk'
    if not u.EditorAssetLibrary.does_asset_exist(path):
        assert apply,path
        graph.M=folder
        graph.start('AltarSilk')
        graph.mat.set_editor_property('used_with_instanced_static_meshes',True)
        dye=graph.node('VertexColor',-1424,-337)
        p=graph.node('LocalPosition',-1424,98)
        graph.output(dye,'BASE_COLOR')
        light=graph.code('Lamp inside pleated silk',"""
float y0=abs(P.y);
float angle=atan2(y0-(y0<803.?564.:(y0<1281.?1042.:1520.)),P.x);
float core=exp(-.00166*(P.z+3.)*(P.z+3.));
float glow=.36+.64*core;
float pulse=.95+.032*sin(T*2.57+P.y*.0037)+.018*sin(4.9*T);
float w=abs(P.z);
float hem=1.-.26*exp(-.78*(w-24.)*(w-24.));
float ribs=1.-.125*pow(.5+.5*cos(20.*angle),4.);
return glow*hem*pulse*ribs*(D.rgb*.9+float3(.36,.104,.021)*core);
""",-805,-20,D=dye,P=p,T=graph.node('Time',-1424,340))
        graph.output(light,'EMISSIVE_COLOR')
        graph.scalar(.63,'ROUGHNESS',310)
        graph.finish()
    mat=u.load_asset(path)
    assert mat.get_editor_property('used_with_instanced_static_meshes')
    u.log('JC_REGALIA_PAPER '+mat.get_path_name())


def finishes(folder,apply):
    graph.M=folder
    paper(folder,apply)
    result={}
    for key,entry in {**FACINGS,'Torrent':('RiverSilt',)}.items():
        path=folder+'/M_'+entry[0]
        if not u.EditorAssetLibrary.does_asset_exist(path):
            assert apply,path
            if key=='Torrent':
                spate()
            else:
                gild(key,*entry)
        mat=u.load_asset(path)
        assert isinstance(mat,u.Material) and not mat.get_editor_property('used_with_skeletal_mesh')
        result[key]=mat
    return result
